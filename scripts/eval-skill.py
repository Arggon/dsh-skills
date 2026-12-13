#!/usr/bin/env python3
import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

SEED_DEFAULT = 20261211
TIMEOUT_DEFAULT_S = 900
GRADER_TIMEOUT_DEFAULT_S = 120
TRIAL_BASE_DEFAULT = Path("/tmp/opencode/eval-trials")
SCHEMA = "eval-skill-summary/1"
ARM_ALIASES = {
    "both": ["with_skill", "without_skill"],
    "with_skill": ["with_skill"],
    "with-skill": ["with_skill"],
    "without_skill": ["without_skill"],
    "without-skill": ["without_skill"],
    "baseline": ["without_skill"],
    "no_skill": ["without_skill"],
    "no-skill": ["without_skill"],
}
HELP_EPILOG = """
Manifest (evals/<skill>/tasks.json, mirrors evals/design/tasks.json):
  {"seed": 20261211, "skill_name": "<name>", "tasks": [
     {"id": "T2", "prompt": "<user phrasing; never name the skill>",
      "fixtures": [{"src": "fixtures/T2/input.html", "dest": "input.html"}],
      "outputs": ["prototypes/nimbus-pricing.html"],
      "pass_threshold": 1.0,
      "grader": {"command": ["python3", "{eval_dir}/graders/t2.py", "{task_id}"], "timeout_s": 120}}]}
  prompt may instead be "instruction_file": "instructions/T2.md" (design style).
  fixtures entries are relative to the eval dir; src may be a file or a directory.
  outputs are workspace-relative files copied into the trial result dir.

Grader contract (the only contract): grader.command runs with cwd = trial
workspace after the agent exits; argv elements may contain {workspace},
{task_id} and {eval_dir} placeholders. It must print a JSON object (the last
JSON object on stdout is used) of the form:
  {"score": 0.0-to-1.0, "pass": true-or-false (optional),
   "checks": [{"name": "output_exists", "pass": true, "detail": "evidence"}]}
score is clamped to 0..1. pass defaults to score >= pass_threshold (default
1.0). A non-zero exit with valid contract JSON still contributes its
score (grader_exit/grader_error record it, mirroring design grade.py exit
1 on fail); timeout or unparseable output records score 0, pass false
and a grader_error check. "passed"/"evidence" check keys are accepted
as aliases. Design adaptation: design grade.py emits {"pass": bool,
"pass_rate": fraction, "checks": [{"name", "passed", "evidence"}]}, so a
thin wrapper maps score=pass_rate, checks pass=passed/detail=evidence.

Arms and isolation: without_skill (alias baseline) gets no skill anywhere.
with_skill copies --skill-dir (default skills/<skill>) to
<workspace>/.agents/skills/<skill-name>. By default each trial runs
opencode in an isolated HOME/XDG tree (sibling of the workspace under the
trial base) with OPENCODE_CONFIG_DIR pointed there and --standalone, and
only opencode.json/opencode.jsonc/cli.json are seeded from the real config
dir (mode 600, never skills/). User-level skill copies such as
~/.config/opencode/skills/strobe are therefore invisible; the strobe repo
port and any --skill-dir variant copy are the only discoverable copies.
Stored-auth providers that live outside env vars may be unavailable under
the isolated HOME: pass --model with an env-key or free provider, or use
--no-isolate-home (design-legacy behaviour, contamination risk) explicitly.
--no-seed-config skips seeding config files.

Results: <out>/results.jsonl (one row per trial) and <out>/summary.json.
Default out mirrors design: evals/<skill>/results/<run-id>/. Trial
workspaces live under --trial-base (env EVAL_TRIAL_BASE, default
/tmp/opencode/eval-trials). Primary metric is mean grader score (0..1)
intention-to-treat over assigned trials; pass rate, Wilson 95% interval
for pass rate, SEM of score and triggered rate are reported alongside.
An untriggered with-skill trial is retried once in a fresh workspace, then
recorded trigger_fail=true while its artifact score still counts (ITT).
"""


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


def is_triggered(transcript_text, skill_name):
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
                    vals = set(all_strings(cur))
                    if skill_name in vals:
                        return True
                    if any(isinstance(v, str) and v.endswith("/" + skill_name) for v in vals):
                        return True
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)
        if re.search(r'"(?:tool|name)"\s*:\s*"skill"', line) and skill_name in line:
            return True
    return False


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sem(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return sd / math.sqrt(len(xs))


def wilson(k, n):
    if n == 0:
        return [0.0, 0.0]
    z = 1.96
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def skill_name_from_dir(skill_dir):
    p = Path(skill_dir) / "SKILL.md"
    if not p.is_file():
        return None
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines()[:40]:
        m = re.match(r"name:\s*(.+)$", line.strip())
        if m:
            return m.group(1).strip().strip(chr(34)).strip(chr(39))
    return None


def load_manifest(eval_dir):
    path = Path(eval_dir) / "tasks.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return {}, data
    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("tasks.json must contain a non-empty tasks list")
    return data, tasks


def resolve_prompt(task, eval_dir):
    if task.get("prompt"):
        return str(task["prompt"])
    rel = task.get("instruction_file")
    if rel:
        return (Path(eval_dir) / rel).read_text(encoding="utf-8")
    raise ValueError("task " + str(task.get("id")) + " has neither prompt nor instruction_file")


def prepare_workspace(ws, task, eval_dir, with_skill, skill_dir, skill_name):
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir(parents=True)
    for fx in task.get("fixtures", []) or []:
        src = Path(eval_dir) / fx["src"]
        dest = ws / fx["dest"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dest)
        elif src.is_file():
            shutil.copy2(src, dest)
        else:
            raise ValueError("fixture missing: " + str(src))
    legacy = task.get("fixture_relative")
    if legacy and not task.get("fixtures"):
        src = Path(eval_dir) / legacy
        dest = ws / "fixture" / Path(legacy).name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.is_file():
            shutil.copy2(src, dest)
    if with_skill:
        target = ws / ".agents" / "skills" / skill_name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(skill_dir, target)


def isolated_env(home_dir, real_config_dir, seed_config):
    home_dir = Path(home_dir)
    home_dir.mkdir(parents=True, exist_ok=True)
    try:
        home_dir.chmod(0o700)
    except OSError:
        pass
    cfg = home_dir / ".config" / "opencode"
    cfg.mkdir(parents=True, exist_ok=True)
    if seed_config and real_config_dir is not None and Path(real_config_dir).is_dir():
        for name in ("opencode.json", "opencode.jsonc", "cli.json"):
            src = Path(real_config_dir) / name
            if src.is_file():
                dst = cfg / name
                shutil.copy2(src, dst)
                try:
                    dst.chmod(0o600)
                except OSError:
                    pass
    env = dict(os.environ)
    env.pop("OPENCODE_SESSION_ID", None)
    env["HOME"] = str(home_dir)
    env["XDG_CONFIG_HOME"] = str(home_dir / ".config")
    env["XDG_DATA_HOME"] = str(home_dir / ".local" / "share")
    env["XDG_CACHE_HOME"] = str(home_dir / ".cache")
    env["XDG_STATE_HOME"] = str(home_dir / ".local" / "state")
    env["OPENCODE_CONFIG_DIR"] = str(cfg)
    env["OPENCODE_DISABLE_AUTOUPDATE"] = "1"
    return env


def plain_env():
    env = dict(os.environ)
    env.pop("OPENCODE_SESSION_ID", None)
    env["OPENCODE_DISABLE_AUTOUPDATE"] = "1"
    return env


def run_attempt(ws, prompt, env, timeout_s, model, isolate):
    start = time.monotonic()
    timed_out = False
    exit_code = None
    stdout_text = ""
    cmd = ["opencode", "run"]
    if isolate:
        cmd.append("--standalone")
    cmd += ["--format", "json", "--auto"]
    if model:
        cmd += ["--model", model]
    cmd.append(prompt)
    try:
        proc = subprocess.run(cmd, cwd=str(ws), capture_output=True, text=True, timeout=timeout_s, env=env)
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


def last_json(text):
    for line in reversed([x.strip() for x in (text or "").splitlines() if x.strip()]):
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if isinstance(obj, dict):
            return obj
    try:
        obj = json.loads(text or "")
    except Exception:
        return None
    return obj if isinstance(obj, dict) else None


def run_grader(task, ws, eval_dir):
    grader = task.get("grader") or {}
    command = grader.get("command") or []
    timeout_s = int(grader.get("timeout_s", GRADER_TIMEOUT_DEFAULT_S))
    argv = []
    subs = {"{workspace}": str(ws), "{task_id}": str(task.get("id")), "{eval_dir}": str(Path(eval_dir).resolve())}
    for el in command:
        s = str(el)
        for k, v in subs.items():
            s = s.replace(k, v)
        if not os.path.isabs(s) and "/" in s and (Path(eval_dir) / s).is_file():
            s = str((Path(eval_dir) / s).resolve())
        argv.append(s)
    try:
        proc = subprocess.run(argv, cwd=str(ws), capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return 0.0, False, [{"name": "grader_error", "pass": False, "detail": "grader timeout after " + str(timeout_s) + "s"}], None, "timeout"
    except Exception as exc:
        return 0.0, False, [{"name": "grader_error", "pass": False, "detail": str(exc)[:300]}], None, str(exc)[:300]
    data = last_json(proc.stdout or "")
    if data is None or "score" not in data:
        detail = ((proc.stdout or "") + (proc.stderr or ""))[:300].replace(chr(10), " ")
        return 0.0, False, [{"name": "grader_error", "pass": False, "detail": detail or "no JSON score on stdout"}], proc.returncode, detail
    try:
        score = float(data.get("score"))
    except Exception:
        return 0.0, False, [{"name": "grader_error", "pass": False, "detail": "non-numeric score"}], proc.returncode, "non-numeric score"
    score = round(max(0.0, min(1.0, score)), 4)
    checks = []
    for c in data.get("checks", []) or []:
        if not isinstance(c, dict):
            continue
        checks.append({
            "name": str(c.get("name", "check")),
            "pass": bool(c.get("pass", c.get("passed", False))),
            "detail": str(c.get("detail", c.get("evidence", "")))[:300],
        })
    if isinstance(data.get("pass"), bool):
        passed = bool(data["pass"])
    else:
        threshold = float(task.get("pass_threshold", 1.0))
        passed = score >= threshold
    err = None
    if proc.returncode not in (0, None):
        err = "grader exit " + str(proc.returncode)
    return score, passed, checks, proc.returncode, err


def execute_trial(job):
    task = job["task"]
    arm = job["arm"]
    trial = job["trial"]
    eval_dir = Path(job["eval_dir"])
    out_dir = Path(job["out_dir"])
    skill_dir = Path(job["skill_dir"])
    skill_name = job["skill_name"]
    run_id = job["run_id"]
    with_skill = arm == "with_skill"
    prompt = resolve_prompt(task, eval_dir)
    key = str(task["id"]) + "-" + arm + "-t" + str(trial)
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
        ws = Path(job["trial_base"]) / run_id / (key + suffix)
        prepare_workspace(ws, task, eval_dir, with_skill, skill_dir, skill_name)
        if job["isolate_home"]:
            home_dir = Path(job["trial_base"]) / run_id / (key + suffix + "-home")
            if home_dir.exists():
                shutil.rmtree(home_dir)
            env = isolated_env(home_dir, job["real_config_dir"], job["seed_config"])
        else:
            env = plain_env()
        stdout_text, exit_code, timed_out, elapsed = run_attempt(ws, prompt, env, job["timeout_s"], job["model"], job["isolate_home"])
        triggered = is_triggered(stdout_text, skill_name)
        if not with_skill or triggered:
            break
    score, passed, checks, grader_exit, grader_error = run_grader(task, ws, eval_dir)
    trigger_fail = bool(with_skill and not triggered)
    trial_out = out_dir / "trials" / key
    trial_out.mkdir(parents=True, exist_ok=True)
    (trial_out / "transcript.jsonl").write_text(stdout_text, encoding="utf-8")
    for rel in task.get("outputs", []) or []:
        src = ws / rel
        if src.is_file():
            dest = trial_out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
        elif src.is_dir():
            dest = trial_out / rel
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(src, dest)
    row = {
        "run_id": run_id,
        "skill": skill_name,
        "task": task["id"],
        "arm": arm,
        "variant": job["variant"] if with_skill else "baseline-none",
        "trial": trial,
        "seed": job["seed"],
        "triggered": bool(triggered),
        "trigger_fail": trigger_fail,
        "pass": bool(passed),
        "score": score,
        "pass_rate": score,
        "checks": checks,
        "grader_exit": grader_exit,
        "grader_error": grader_error,
        "end_to_end_pass": bool(passed and (not with_skill or triggered)),
        "time_s": elapsed,
        "exit": exit_code,
        "timed_out": timed_out,
        "attempts": attempts,
        "workspace": str(ws),
        "transcript_path": "trials/" + key + "/transcript.jsonl",
    }
    with job["lock"]:
        with open(out_dir / "results.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + chr(10))
    print(key + " triggered=" + str(row["triggered"]) + " pass=" + str(passed) + " score=" + str(score) + " e2e=" + str(row["end_to_end_pass"]) + " time_s=" + str(elapsed) + " exit=" + str(exit_code), flush=True)
    return row


def arm_stats(rows):
    scores = [float(r.get("score", 0.0)) for r in rows]
    passes = sum(1 for r in rows if r.get("pass"))
    triggered_n = sum(1 for r in rows if r.get("triggered"))
    e2e_n = sum(1 for r in rows if r.get("end_to_end_pass"))
    by_task = {}
    for r in rows:
        by_task.setdefault(r["task"], []).append(float(r.get("score", 0.0)))
    task_means = {t: round(mean(v), 4) for t, v in sorted(by_task.items())}
    return {
        "n": len(rows),
        "passes": passes,
        "mean_score": round(mean(scores), 4) if rows else 0.0,
        "sem_score": round(sem(scores), 4),
        "macro_mean_score": round(mean(list(task_means.values())), 4) if task_means else 0.0,
        "pass_rate": round(passes / len(rows), 4) if rows else 0.0,
        "wilson95_pass": wilson(passes, len(rows)),
        "task_means": task_means,
        "triggered_n": triggered_n,
        "triggered_rate": round(triggered_n / len(rows), 4) if rows else 0.0,
        "end_to_end_n": e2e_n,
        "end_to_end_rate": round(e2e_n / len(rows), 4) if rows else 0.0,
    }


def write_summary(out_dir, rows, meta):
    base_rows = [r for r in rows if r.get("arm") == "without_skill"]
    with_rows = [r for r in rows if r.get("arm") == "with_skill"]
    base = arm_stats(base_rows) if base_rows else None
    wth = arm_stats(with_rows) if with_rows else None
    arms = {}
    if base is not None:
        arms["without_skill"] = base
    if wth is not None:
        arms["with_skill"] = wth
    all_tasks = sorted(set(list((base or {}).get("task_means", {})) + list((wth or {}).get("task_means", {}))))
    per_task = []
    for t in all_tasks:
        b = (base or {}).get("task_means", {}).get(t)
        w = (wth or {}).get("task_means", {}).get(t)
        per_task.append({
            "task": t,
            "baseline_mean_score": b,
            "with_skill_mean_score": w,
            "delta_pp": round((w - b) * 100, 2) if b is not None and w is not None else None,
            "n_baseline": sum(1 for r in base_rows if r["task"] == t),
            "n_with_skill": sum(1 for r in with_rows if r["task"] == t),
        })
    both = base is not None and wth is not None
    summary = {
        "schema": SCHEMA,
        "primary_metric": "mean grader score 0..1, intention-to-treat over assigned trials (trigger failure never folds into score)",
        "skill": meta["skill_name"],
        "run_id": meta["run_id"],
        "seed": meta["seed"],
        "skill_dir": str(meta["skill_dir"]),
        "variant": meta["variant"],
        "isolate_home": meta["isolate_home"],
        "seed_config": meta["seed_config"],
        "model": meta["model"],
        "timeout_s": meta["timeout_s"],
        "arms": arms,
        "delta_score_pp": round((wth["mean_score"] - base["mean_score"]) * 100, 2) if both else None,
        "delta_pass_pp": round((wth["pass_rate"] - base["pass_rate"]) * 100, 2) if both else None,
        "per_task": per_task,
        "tasks": meta["task_ids"],
        "trials_per_task": meta["trials"],
    }
    path = Path(out_dir) / "summary.json"
    path.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


def compare_summaries(old_path, new_path):
    old = json.loads(Path(old_path).read_text(encoding="utf-8"))
    new = json.loads(Path(new_path).read_text(encoding="utf-8"))
    out = {"old": str(old_path), "new": str(new_path), "arms": {}}
    for arm in ("without_skill", "with_skill"):
        o = (old.get("arms") or {}).get(arm)
        n = (new.get("arms") or {}).get(arm)
        if o is None or n is None:
            out["arms"][arm] = None
            continue
        out["arms"][arm] = {
            "delta_mean_score_pp": round((float(n.get("mean_score", 0.0)) - float(o.get("mean_score", 0.0))) * 100, 2),
            "delta_pass_pp": round((float(n.get("pass_rate", 0.0)) - float(o.get("pass_rate", 0.0))) * 100, 2),
            "old_mean_score": o.get("mean_score"),
            "new_mean_score": n.get("mean_score"),
        }
    w = out["arms"].get("with_skill")
    out["convergence_delta_pp"] = w["delta_mean_score_pp"] if w else None
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run generic skill eval trials (baseline vs with-skill)", epilog=HELP_EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill_name", nargs="?", default=None, help="skill name, e.g. strobe (eval dir defaults to evals/<skill_name>)")
    ap.add_argument("--arm", dest="arm", default="both", help="both|with_skill|without_skill (aliases: baseline, with-skill)")
    ap.add_argument("--arms", dest="arm_alias", default=None, help="alias for --arm")
    ap.add_argument("--eval-dir", default=None, help="eval suite dir containing tasks.json (default evals/<skill_name>)")
    ap.add_argument("--skill-dir", default=None, help="skill dir to load in with_skill arm (default skills/<skill_name>); may point at a variant copy")
    ap.add_argument("--tasks", default=None, help="comma-separated task ids (default: all in manifest)")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--out", default=None, help="results dir (default evals/<skill>/results/<run-id>)")
    ap.add_argument("--trial-base", default=None, help="isolated workspace root (default env EVAL_TRIAL_BASE or /tmp/opencode/eval-trials)")
    ap.add_argument("--seed", type=int, default=None, help="recorded seed (default manifest seed or 20261211; not passed to the model)")
    ap.add_argument("--model", default=None, help="model passed to opencode run --model (default: opencode default)")
    ap.add_argument("--timeout", type=int, default=TIMEOUT_DEFAULT_S, help="per-trial agent timeout seconds (default 900, as design)")
    ap.add_argument("--isolate-home", action=argparse.BooleanOptionalAction, default=True, help="isolated HOME/XDG per trial (default on)")
    ap.add_argument("--seed-config", action=argparse.BooleanOptionalAction, default=True, help="seed isolated config dir with opencode.json/jsonc/cli.json only (default on)")
    ap.add_argument("--dry-run", action="store_true", help="print the trial plan as JSON and exit without running anything")
    ap.add_argument("--compare", nargs=2, metavar=("OLD_SUMMARY", "NEW_SUMMARY"), default=None, help="compare two summary.json files (convergence delta pp) and exit")
    args = ap.parse_args(argv)
    if args.compare:
        return compare_summaries(args.compare[0], args.compare[1])
    arm_value = args.arm_alias or args.arm
    if arm_value not in ARM_ALIASES:
        ap.error("--arm must be one of: " + ",".join(sorted(ARM_ALIASES)))
    if not args.skill_name:
        ap.error("skill_name is required (or use --compare OLD NEW)")
    repo_root = Path(__file__).resolve().parent.parent
    eval_dir = Path(args.eval_dir).resolve() if args.eval_dir else (repo_root / "evals" / args.skill_name).resolve()
    skill_dir = Path(args.skill_dir).resolve() if args.skill_dir else (repo_root / "skills" / args.skill_name).resolve()
    if not (eval_dir / "tasks.json").is_file():
        print("no tasks.json in eval dir: " + str(eval_dir), file=sys.stderr)
        return 2
    try:
        manifest, tasks_list = load_manifest(eval_dir)
    except Exception as exc:
        print("bad manifest: " + str(exc), file=sys.stderr)
        return 2
    tasks_by_id = {}
    for t in tasks_list:
        tid = t.get("id")
        if not tid:
            print("task without id in manifest", file=sys.stderr)
            return 2
        if tid in tasks_by_id:
            print("duplicate task id: " + str(tid), file=sys.stderr)
            return 2
        if not ((t.get("grader") or {}).get("command")):
            print("task " + str(tid) + " has no grader.command", file=sys.stderr)
            return 2
        tasks_by_id[str(tid)] = t
    wanted = [t.strip() for t in args.tasks.split(",") if t.strip()] if args.tasks else list(tasks_by_id.keys())
    unknown = [t for t in wanted if t not in tasks_by_id]
    if unknown:
        print("unknown tasks: " + ",".join(unknown), file=sys.stderr)
        return 2
    if args.trials < 1 or args.jobs < 1:
        print("--trials and --jobs must be >= 1", file=sys.stderr)
        return 2
    arms = ARM_ALIASES[arm_value]
    fm_name = skill_name_from_dir(skill_dir) if skill_dir.is_dir() else None
    skill_name = fm_name or manifest.get("skill_name") or args.skill_name
    skill_name = str(skill_name)
    seed = args.seed if args.seed is not None else int(manifest.get("seed", SEED_DEFAULT))
    run_id = args.run_id or datetime.now().strftime("%Y%m%d%H%M%S")
    out_dir = Path(args.out).resolve() if args.out else (eval_dir / "results" / run_id).resolve()
    trial_base = Path(args.trial_base).resolve() if args.trial_base else Path(os.environ.get("EVAL_TRIAL_BASE", str(TRIAL_BASE_DEFAULT))).resolve()
    variant = tree_hash(skill_dir) if (skill_dir.is_dir() and "with_skill" in arms) else "baseline-none"
    if args.dry_run:
        plan = {
            "skill": skill_name,
            "eval_dir": str(eval_dir),
            "skill_dir": str(skill_dir),
            "variant": variant,
            "arms": arms,
            "tasks": wanted,
            "trials": args.trials,
            "trial_count": len(wanted) * len(arms) * args.trials,
            "jobs": args.jobs,
            "run_id": run_id,
            "out_dir": str(out_dir),
            "trial_base": str(trial_base),
            "isolate_home": bool(args.isolate_home),
            "seed_config": bool(args.seed_config),
            "model": args.model,
            "timeout_s": args.timeout,
            "seed": seed,
        }
        print(json.dumps(plan, ensure_ascii=False, indent=1))
        return 0
    if "with_skill" in arms:
        if not skill_dir.is_dir():
            print("skill dir not found: " + str(skill_dir), file=sys.stderr)
            return 2
        if not (skill_dir / "SKILL.md").is_file():
            print("skill dir has no SKILL.md: " + str(skill_dir), file=sys.stderr)
            return 2
    if shutil.which("opencode") is None:
        print("opencode binary not found on PATH", file=sys.stderr)
        return 2
    real_config_dir = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "opencode"
    out_dir.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    jobs = []
    for tid in wanted:
        for arm in arms:
            for trial in range(1, args.trials + 1):
                jobs.append({
                    "task": tasks_by_id[tid], "arm": arm, "trial": trial,
                    "eval_dir": eval_dir, "out_dir": out_dir, "skill_dir": skill_dir,
                    "skill_name": skill_name, "run_id": run_id, "variant": variant,
                    "seed": seed, "trial_base": trial_base, "timeout_s": args.timeout,
                    "model": args.model, "isolate_home": bool(args.isolate_home),
                    "seed_config": bool(args.seed_config), "real_config_dir": real_config_dir,
                    "lock": lock,
                })
    print("run_id=" + run_id + " out=" + str(out_dir) + " jobs=" + str(len(jobs)) + " variant=" + variant + " skill=" + skill_name, flush=True)
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = [pool.submit(execute_trial, j) for j in jobs]
        for fut in concurrent.futures.as_completed(futures):
            rows.append(fut.result())
    rows_sorted = sorted(rows, key=lambda r: (wanted.index(r["task"]) if r["task"] in wanted else 999, r["arm"], r["trial"]))
    summary = write_summary(out_dir, rows_sorted, {
        "skill_name": skill_name, "run_id": run_id, "seed": seed,
        "skill_dir": skill_dir, "variant": variant,
        "isolate_home": bool(args.isolate_home), "seed_config": bool(args.seed_config),
        "model": args.model, "timeout_s": args.timeout,
        "task_ids": wanted, "trials": args.trials,
    })
    print("done: " + str(len(rows)) + " trials")
    print("summary: " + str(out_dir / "summary.json") + " delta_score_pp=" + str(summary["delta_score_pp"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())