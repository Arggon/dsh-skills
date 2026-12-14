#!/usr/bin/env python3
"""Run pstack skill eval trials in DSH headless: baseline vs with-skill.

DSH-native by construction (validated 2026-12-13):
- one trial at a time (sequential; never parallel — provider rate limits)
- `node $DSH_INSTALL_DIR/lib/bin.js --profile headless --json
   --permission-mode workspace-write --approval-policy never <task>`
  with the trial workspace as the process cwd (cd inside a subshell, so
  the session cwd is the isolated ws, not this repo)
- with-skill arm: the skill sits at <ws>/.agents/skills/<name>/, which
  @deepseek-ai/dsh-skill-filesystem discovers at rank 200; the runner
  passes NO --patch, so discovery is proven, not forced
- trigger parsed from the NDJSON stream: a real `skill` tool_call naming
  THIS task's skill (loading a different skill, e.g. strobe for a
  benchmark-checklist task, is trigger_fail — measured in dsh-pilot1);
  untriggered with-skill trials retry once, then trigger_fail
- deterministic grading of the declared artifact; ITT totals in aggregate.py

Invocation protocol (measured 2026-12-13): 59/60 pstack skills carry
`disable-model-invocation: true`, so the model cannot auto-load them;
only setup-pstack is model-invocable. The with-skill arm therefore
prepends an explicit invocation line (`Load the skill named "<name>"
first, then do the task below:`) — the DSH equivalent of typing
/<name> — and the trigger is only honest if the transcript shows a
`skill` tool_call for THAT name. The without-skill arm gets the bare
organic instruction. Instructions in tasks.json stay blinding-clean
(they never name the skill/arm); the prefix is added by the runner.
"""
import argparse
import hashlib
import json
import os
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

SEED = 20261213
TIMEOUT_S = 600
TRIAL_BASE = Path("/tmp/opencode/eval-trials")
DSH_INSTALL = Path(os.environ.get("DSH_INSTALL_DIR", "/mnt/datos/Projects/deepseek-harness/apps/cli"))
DSH_BIN = DSH_INSTALL / "lib" / "bin.js"
NODE = os.environ.get("DSH_NODE_EXECUTABLE") or shutil.which("node") or "node"
PROFILE = "headless"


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
    elif isinstance(node, (int, float)):
        yield str(node)


def is_triggered(transcript_text, skill_name):
    """True if the NDJSON stream shows a skill tool_call naming this skill."""
    for line in transcript_text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        # DSH headless event: {"type":"tool_call","tool":"skill","input":{...}}
        if obj.get("type") == "tool_call" and obj.get("tool") == "skill":
            if skill_name in set(all_strings(obj.get("input", {}))):
                return True
        # defensive: nested tool shapes
        stack = [obj]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get("tool") == "skill" and skill_name in set(all_strings(cur)):
                    return True
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)
    return False


def prepare_workspace(ws, task, with_skill, skill_name, skill_dir, base_dir):
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir(parents=True)
    for fx in task.get("fixtures", []):
        src = base_dir / fx
        if src.is_file():
            shutil.copy2(src, ws / src.name)
        elif src.is_dir():
            shutil.copytree(src, ws / src.name)
    fix_html = task.get("fixture_relative")
    if fix_html:
        src = base_dir / fix_html
        if src.is_file():
            dest = ws / "input" / src.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    if with_skill:
        target = ws / ".agents" / "skills" / skill_name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(skill_dir, target)


def run_attempt(ws, instruction):
    start = time.monotonic()
    timed_out = False
    exit_code = None
    stdout_text = ""
    cmd = [NODE, str(DSH_BIN), "--profile", PROFILE, "--json",
           "--permission-mode", "workspace-write",
           "--approval-policy", "never", instruction]
    try:
        proc = subprocess.run(cmd, cwd=str(ws), capture_output=True, text=True,
                              timeout=TIMEOUT_S)
        exit_code = proc.returncode
        stdout_text = proc.stdout or ""
        if proc.stderr:
            stdout_text += "\n__STDERR__\n" + proc.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        out = exc.stdout or ""
        stdout_text = out.decode("utf-8", "replace") if isinstance(out, bytes) else out
    except Exception as exc:  # noqa: BLE001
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
    skill_name = job["skill_name"]
    run_id = job["run_id"]
    variant = job["variant"]
    with_skill = arm == "with_skill"
    instruction = (base_dir / task["instruction_file"]).read_text(encoding="utf-8")
    if with_skill:
        instruction = ('Load the skill named "' + skill_name + '" first, '
                       'then do the task below:\n\n' + instruction)
    key = task["id"] + "-" + arm + "-t" + str(trial)
    max_attempts = 2 if with_skill else 1
    attempts = 0
    triggered = False
    stdout_text, exit_code, timed_out, elapsed = "", None, False, 0.0
    ws = None
    while attempts < max_attempts:
        attempts += 1
        suffix = "" if attempts == 1 else "-retry1"
        ws = TRIAL_BASE / run_id / (key + suffix)
        prepare_workspace(ws, task, with_skill, skill_name, skill_dir, base_dir)
        stdout_text, exit_code, timed_out, elapsed = run_attempt(ws, instruction)
        triggered = is_triggered(stdout_text, skill_name)
        if not with_skill or triggered:
            break
    graded = grader.grade_task(task, ws)
    trigger_fail = bool(with_skill and not triggered)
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
        "skill": skill_name,
        "arm": arm,
        "variant": variant,
        "trial": trial,
        "seed": SEED,
        "host": "dsh-headless",
        "triggered": bool(triggered),
        "trigger_fail": trigger_fail,
        "pass": passed,
        "artifact_pass": passed,
        "pass_rate": graded["pass_rate"],
        "checks": graded["checks"],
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
        p = out_dir / "results.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + chr(10))
    print(key + " skill=" + skill_name + " triggered=" + str(row["triggered"])
          + " pass=" + str(passed) + " e2e=" + str(row["end_to_end_pass"])
          + " rate=" + str(graded["pass_rate"]) + " time_s=" + str(elapsed)
          + " exit=" + str(exit_code), flush=True)
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run pstack eval trials in DSH headless (sequential)")
    ap.add_argument("--arm", choices=["with_skill", "without_skill", "both"], default="both")
    ap.add_argument("--skills", default=None, help="comma list of skill names (default: all in tasks.json)")
    ap.add_argument("--tasks", default=None, help="comma list of task ids (default: all)")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--skill-root", default=None, help="override skills/ root (for variant dirs)")
    ap.add_argument("--delay-s", type=float, default=5.0, help="pause between trial starts (rate-limit hygiene)")
    ap.add_argument("--jobs", type=int, default=1, help="max parallel trials (user cap: 3)")
    args = ap.parse_args(argv)
    base_dir = Path(__file__).resolve().parent
    repo_root = (base_dir / ".." / "..").resolve()
    skill_root = Path(args.skill_root).resolve() if args.skill_root else (repo_root / "skills")
    run_id = args.run_id or datetime.now().strftime("%Y%m%d%H%M%S")
    out_dir = Path(args.out).resolve() if args.out else (base_dir / "results" / run_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not DSH_BIN.is_file():
        print(f"DSH headless bin not found: {DSH_BIN}", file=sys.stderr)
        return 2
    tasks_by_id, _data = grader.load_tasks(base_dir)
    if args.tasks:
        wanted = set(t.strip() for t in args.tasks.split(",") if t.strip())
        unknown = wanted - set(tasks_by_id)
        if unknown:
            print("unknown tasks: " + ",".join(sorted(unknown)), file=sys.stderr)
            return 2
        tasks_by_id = {k: v for k, v in tasks_by_id.items() if k in wanted}
    if args.skills:
        keep = set(s.strip() for s in args.skills.split(",") if s.strip())
        tasks_by_id = {k: v for k, v in tasks_by_id.items() if v.get("skill") in keep}
        if not tasks_by_id:
            print("no tasks for skills: " + ",".join(sorted(keep)), file=sys.stderr)
            return 2
    arms = ["with_skill", "without_skill"] if args.arm == "both" else [args.arm]
    lock = threading.Lock()
    jobs = []
    for tid, task in sorted(tasks_by_id.items()):
        sname = task["skill"]
        sdir = skill_root / sname
        if "with_skill" in arms and not (sdir / "SKILL.md").is_file():
            print(f"missing skill dir: {sdir}", file=sys.stderr)
            return 2
        vhash = tree_hash(sdir) if (sdir / "SKILL.md").is_file() else "baseline-none"
        for arm in arms:
            for trial in range(1, args.trials + 1):
                jobs.append({
                    "task": task, "arm": arm, "trial": trial,
                    "base_dir": base_dir, "out_dir": out_dir, "skill_dir": sdir,
                    "skill_name": sname, "run_id": run_id,
                    "variant": vhash if arm == "with_skill" else "baseline-none",
                    "lock": lock,
                })
    print("run_id=" + run_id + " out=" + str(out_dir) + " jobs=" + str(len(jobs))
          + " host=dsh-headless jobs=" + str(max(1, min(int(args.jobs), 3))), flush=True)
    passed = 0
    njobs = max(1, min(int(args.jobs), 3))
    if njobs == 1:
        for i, job in enumerate(jobs):
            if i > 0 and args.delay_s > 0:
                time.sleep(args.delay_s)
            row = execute_trial(job)
            if row["pass"]:
                passed += 1
    else:
        import concurrent.futures
        def _run_staggered(job):
            if args.delay_s > 0:
                time.sleep(args.delay_s)
            return execute_trial(job)
        with concurrent.futures.ThreadPoolExecutor(max_workers=njobs) as pool:
            for row in pool.map(_run_staggered, jobs):
                if row["pass"]:
                    passed += 1
    print("done: " + str(len(jobs)) + " trials, " + str(passed) + " pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
