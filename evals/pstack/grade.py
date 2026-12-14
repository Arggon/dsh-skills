#!/usr/bin/env python3
"""Deterministic grader for pstack skill evals.

Each task declares one primary artifact (relative path inside the trial
workspace) plus checks over it: required/forbidden substrings, required
regexes, and cross-file invariants. pass = every check passes.
Intention-to-treat lives in aggregate.py, not here.
"""
import argparse
import json
import re
import sys
from pathlib import Path


def load_tasks(base_dir):
    data = json.loads((Path(base_dir) / "tasks.json").read_text(encoding="utf-8"))
    return {t["id"]: t for t in data["tasks"]}, data


def grade_task(task, workspace):
    workspace = Path(workspace)
    out_rel = task["output_path"]
    out_path = workspace / out_rel
    checks = []

    def add(name, passed, evidence=""):
        checks.append({"name": name, "passed": bool(passed), "evidence": str(evidence)[:400]})

    exists = out_path.is_file()
    add("output_exists", exists, out_rel if exists else "missing " + out_rel)
    text = out_path.read_text(encoding="utf-8", errors="replace") if exists else ""

    for s in task.get("required_strings", []):
        add("required_string:" + s, s in text, "found" if s in text else "absent")
    for s in task.get("forbidden_substrings", []):
        add("forbidden_substring:" + s, s not in text, "present" if s in text else "absent")
    for rx in task.get("required_regex", []):
        pat = rx["pattern"]
        ok = bool(re.search(pat, text, re.I | re.S))
        add("regex:" + rx["name"], ok, "matched" if ok else "no match for " + pat[:80])
    for rx in task.get("forbidden_regex", []):
        pat = rx["pattern"]
        ok = not re.search(pat, text, re.I | re.S)
        add("forbidden_regex:" + rx["name"], ok, "absent" if ok else "matched " + pat[:80])

    min_lines = int(task.get("min_lines", 0))
    if min_lines:
        nlines = text.count("\n") + (1 if text.strip() else 0)
        add(f"min_lines:{min_lines}", nlines >= min_lines, f"lines={nlines}")
    max_lines = int(task.get("max_lines", 0))
    if max_lines:
        nlines = text.count("\n") + (1 if text.strip() else 0)
        add(f"max_lines:{max_lines}", nlines <= max_lines, f"lines={nlines}")

    # Secondary artifacts: existence + their own required strings.
    for sec in task.get("secondary_outputs", []):
        sp = workspace / sec
        add("secondary_exists:" + sec, sp.is_file(), sec if sp.is_file() else "missing " + sec)

    inv = task.get("invariants", {})
    if inv.get("all_required_strings_in_artifact"):
        add("invariant:all_required_present", exists and all(s in text for s in task.get("required_strings", [])))

    passed = all(c["passed"] for c in checks) if checks else False
    rate = (sum(1 for c in checks if c["passed"]) / len(checks)) if checks else 0.0
    return {"pass": passed, "pass_rate": rate, "checks": checks}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Grade one pstack eval workspace")
    ap.add_argument("--task", required=True)
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--tasks-file", default=None)
    args = ap.parse_args(argv)
    base = Path(args.tasks_file).resolve().parent if args.tasks_file else Path(__file__).resolve().parent
    tasks, _ = load_tasks(base)
    if args.task not in tasks:
        print("unknown task: " + args.task, file=sys.stderr)
        return 2
    result = grade_task(tasks[args.task], args.workspace)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
