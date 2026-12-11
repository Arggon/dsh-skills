#!/usr/bin/env python3
import argparse
import concurrent.futures
import hashlib
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grade as grader

SEED = 20261211
TIMEOUT_S = 900
TRIAL_BASE = Path("/tmp/opencode/eval-trials")


def tree_hash(skill_dir):
    h = hashlib.sha256()
    for p in sorted(Path(skill_dir).rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(skill_dir)).encode())
            h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()[:12]


def all_strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from all_strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from all_strings(v)


def is_triggered(transcript_text):
    for line in transcript_text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        stack = [obj]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get("tool") == "skill" or cur.get("name") == "skill":
                    if "design" in set(all_strings(cur)):
                        return True
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)
        if re.search(r'"(?:tool|name)"\s*:\s*"skill"', line) and "design" in line:
            return True
    return False


def prepare_workspace(ws, task, with_skill, skill_dir, base_dir):
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir(parents=True)
    fixture_rel = task.get("fixture_relative")
    if fixture_rel:
        src = base_dir / fixture_rel
        if src.is_file():
            dest = ws / "fixture" / "input.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    if with_skill:
        target = ws / ".agents" / "skills" / "design"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(skill_dir, target)


def run_attempt(ws, instruction):
    start = time.monotonic()
    timed_out = False
    exit_code = None
    stdout_text = ""
    try:
        proc = subprocess.run(
            ["opencode", "run", "--format", "json", "--auto", instruction],
            cwd=str(ws), capture_output=True, text=True, timeout=TIMEOUT_S,
        )
        exit_code = proc.returncode
        stdout_text = proc.stdout or ""
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        out = exc.stdout or ""
        stdout_text = out.decode("utf-8", "replace") if isinstance(out, bytes) else out
    except Exception as exc:
        stdout_text = "runner error: " + str(exc)
    elapsed = round(time.monotonic() - start, 2)
    return stdout_text, exit_code, timed_out, elapsed


def execute_trial(job):
    task = job["task"]
    arm = job["arm"]
    trial = job["trial"]
    base_dir = job["base_dir"]
    out_dir = job["out_dir"]
    skill_dir = job["skill_dir"]
    run_id = job["run_id"]
    variant = job["variant"]
    with_skill = arm == "with_skill"
    instruction = (base_dir / task["instruction_file"]).read_text(encoding="utf-8")
    key = task["id"] + "-" + arm + "-t" + str(trial)
    max_attempts = 2 if with_skill else 1
    attempts = 0
    triggered = False
    stdout_text = ""
    exit_code = None
    timed_out = False
    elapsed = 0.0
    ws = None
    while attempts < max_attempts:
        attempts += 1
        suffix = "" if attempts == 1 else "-retry" + str(attempts - 1)
        ws = TRIAL_BASE / run_id / (key + suffix)
        prepare_workspace(ws, task, with_skill, skill_dir, base_dir)
        stdout_text, exit_code, timed_out, elapsed = run_attempt(ws, instruction)
        triggered = is_triggered(stdout_text)
        if not with_skill or triggered:
            break
    graded = grader.grade_task(task, ws, base_dir)
    trigger_fail = bool(with_skill and not triggered)
    v2 = None
    if job.get("grade_v2"):
        v2 = grader.grade_v2(task, ws, base_dir)
        passed = bool(v2["pass_v2"])
    else:
        passed = bool(graded["pass"])
    trial_out = out_dir / "trials" / key
    trial_out.mkdir(parents=True, exist_ok=True)
    (trial_out / "transcript.jsonl").write_text(stdout_text, encoding="utf-8")
    for rel in [task["output_path"]] + list(task.get("secondary_outputs", [])):
        src = ws / rel
        if src.is_file():
            dest = trial_out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    row = {
        "run_id": run_id,
        "task": task["id"],
        "arm": arm,
        "variant": variant,
        "trial": trial,
        "seed": SEED,
        "triggered": bool(triggered),
        "trigger_fail": trigger_fail,
        "pass": passed,
        "static_pass": bool(graded["pass"]),
        "pass_v2": passed if v2 is not None else None,
        "pass_rate": graded["pass_rate"],
        "checks": graded["checks"],
        "audit": ({"total": v2["audit"].get("total"), "per_width": v2["audit"].get("per_width"), "hint_counts": v2["audit"].get("hint_counts"), "error": v2["audit"].get("error")} if v2 is not None else None),
        "audit_mustfix": (v2["audit"].get("total") if v2 is not None else None),
        "probe": ({"pass": v2["probe"].get("pass"), "applicable": v2["probe"].get("applicable"), "probe_error": v2["probe"].get("probe_error"), "evidence": v2["probe"].get("evidence"), "error": v2["probe"].get("error")} if v2 is not None else None),
        "end_to_end_pass": bool(passed and (not with_skill or triggered)),
        "time_s": elapsed,
        "exit": exit_code,
        "timed_out": timed_out,
        "attempts": attempts,
        "workspace": str(ws),
        "transcript_path": "trials/" + key + "/transcript.jsonl",
        "artifact_path": "trials/" + key + "/" + task["output_path"],
    }
    with job["lock"]:
        with open(out_dir / "results.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + chr(10))
    print(key + " triggered=" + str(row["triggered"]) + " pass=" + str(passed) + " static=" + str(graded["pass"]) + " e2e=" + str(row["end_to_end_pass"]) + " rate=" + str(graded["pass_rate"]) + " time_s=" + str(elapsed) + " exit=" + str(exit_code), flush=True)
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run design eval trials (baseline vs with-skill)")
    ap.add_argument("--arm", choices=["with_skill", "without_skill", "both"], default="both")
    ap.add_argument("--skill-dir", default=None)
    ap.add_argument("--tasks", default="T1,T2,T3,T4,T5,T6")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--grade-v2", action=argparse.BooleanOptionalAction, default=True, help="Grade with audit+probe (pass = v2 artifact pass; trigger separate). Default on.")
    args = ap.parse_args(argv)
    base_dir = Path(__file__).resolve().parent
    skill_dir = Path(args.skill_dir).resolve() if args.skill_dir else (base_dir / ".." / ".." / "skills" / "design").resolve()
    run_id = args.run_id or datetime.now().strftime("%Y%m%d%H%M%S")
    out_dir = Path(args.out).resolve() if args.out else (base_dir / "results" / run_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    tasks_by_id = grader.load_tasks(base_dir)
    wanted = [t.strip() for t in args.tasks.split(",") if t.strip()]
    unknown = [t for t in wanted if t not in tasks_by_id]
    if unknown:
        print("unknown tasks: " + ",".join(unknown), file=sys.stderr)
        return 2
    arms = ["with_skill", "without_skill"] if args.arm == "both" else [args.arm]
    variant_hash = tree_hash(skill_dir) if "with_skill" in arms else "baseline-none"
    lock = threading.Lock()
    jobs = []
    for tid in wanted:
        for arm in arms:
            for trial in range(1, args.trials + 1):
                jobs.append({
                    "task": tasks_by_id[tid], "arm": arm, "trial": trial,
                    "base_dir": base_dir, "out_dir": out_dir, "skill_dir": skill_dir,
                    "run_id": run_id, "variant": variant_hash if arm == "with_skill" else "baseline-none",
                    "lock": lock, "grade_v2": bool(args.grade_v2),
                })
    print("run_id=" + run_id + " out=" + str(out_dir) + " jobs=" + str(len(jobs)) + " variant=" + variant_hash, flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = [pool.submit(execute_trial, j) for j in jobs]
        for fut in concurrent.futures.as_completed(futures):
            results.append(fut.result())
    passed = sum(1 for r in results if r["pass"])
    print("done: " + str(len(results)) + " trials, " + str(passed) + " pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
