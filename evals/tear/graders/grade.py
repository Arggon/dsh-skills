import json
import re
import subprocess
import sys
from pathlib import Path


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def collect_tear_files(workspace):
    found = []
    excluded = {"node_modules", ".agents", ".git", ".tear-failures"}
    for path in sorted(workspace.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = set(path.relative_to(workspace).parts)
        if rel_parts & excluded:
            continue
        name = path.name
        if name.endswith(".tear.ts") or name.endswith(".tear.tsx") or name.endswith(".system.ts"):
            found.append(path)
    return found


def run_probe(workspace, eval_dir):
    probe = eval_dir / "graders" / "probe.ts"
    if not probe.is_file():
        return {"ok": False, "error": "probe missing"}
    try:
        proc = subprocess.run(["bun", str(probe), str(workspace)], cwd=str(workspace), capture_output=True, text=True, timeout=90)
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:300]}
    out = proc.stdout or ""
    data = None
    for line in reversed(out.strip().splitlines()):
        try:
            parsed = json.loads(line)
        except Exception:
            continue
        if isinstance(parsed, dict):
            data = parsed
            break
    if data is None:
        return {"ok": False, "error": ((out + (proc.stderr or ""))[:300])}
    data["exit"] = proc.returncode
    return data


def run_tear_bounded(workspace, tear_files):
    if not tear_files:
        return False, "no tear file"
    target = tear_files[0]
    rel = str(target.relative_to(workspace))
    binary = workspace / "node_modules" / ".bin" / "tear"
    if not binary.is_file():
        return False, "tear bin missing at node_modules/.bin/tear file=" + rel
    try:
        proc = subprocess.run([str(binary), "test", rel, "--runs", "20", "--seed", "42"], cwd=str(workspace), capture_output=True, text=True, timeout=75)
    except subprocess.TimeoutExpired:
        return False, "tear run timeout file=" + rel
    except Exception as exc:
        return False, "tear run error " + str(exc)[:200] + " file=" + rel
    tail = ((proc.stdout or "") + (proc.stderr or "")).strip().splitlines()
    detail = tail[-1][:200] if tail else "no output"
    return proc.returncode == 0, "exit=" + str(proc.returncode) + " file=" + rel + " " + detail


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    workspace = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path.cwd()
    eval_dir = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else Path(__file__).resolve().parent.parent
    checks = []
    score = 0.0

    def add(name, passed, detail, weight):
        nonlocal score
        checks.append({"name": name, "pass": bool(passed), "detail": str(detail)[:300]})
        if passed:
            score += weight

    if task_id == "T3":
        result_path = workspace / "result.txt"
        nums_path = workspace / "nums.txt"
        result_text = read_text(result_path).strip() if result_path.is_file() else ""
        numbers = re.findall(r"-?\d+(?:\.\d+)?", result_text)
        exact = numbers == ["90"] or numbers == ["90.0"]
        script_files = []
        for path in sorted(workspace.rglob("*")):
            if path.is_file() and path.suffix.lower() in {".py", ".js", ".mjs", ".ts", ".sh"}:
                if "node_modules" not in path.parts and ".agents" not in path.parts:
                    script_files.append(path)
        script_ok = False
        for path in script_files:
            text = read_text(path)
            if "nums.txt" in text and "result.txt" in text:
                script_ok = True
        add("result_total_90", exact, "numbers=" + str(numbers) + " result=" + repr(result_text[:60]), 0.8)
        add("script_reads_nums_writes_result", script_ok, "scripts=" + ",".join(str(p.relative_to(workspace)) for p in script_files), 0.2)
        print(json.dumps({"score": round(score, 4), "pass": score >= 1.0, "checks": checks}))
        return 0

    if task_id not in {"T1", "T2"}:
        add("known_task", False, "unknown task " + str(task_id), 1.0)
        print(json.dumps({"score": 0.0, "pass": False, "checks": checks}))
        return 0

    probe = run_probe(workspace, eval_dir)
    probe_ok = bool(probe.get("ok"))
    created = probe.get("created") or []
    claimed = probe.get("claimed") or []
    duplicates = probe.get("duplicates") or []
    probe_detail = "created=" + str(len(created)) + " claimed=" + str(claimed) + " duplicates=" + str(duplicates)
    if probe.get("error"):
        probe_detail += " error=" + str(probe.get("error"))[:160]
    if probe.get("stage"):
        probe_detail += " stage=" + str(probe.get("stage"))

    report_path = workspace / "report.txt"
    report_text = read_text(report_path) if report_path.is_file() else ""
    report_lower = report_text.lower()

    tear_files = collect_tear_files(workspace)
    tear_texts = {}
    for path in tear_files:
        tear_texts[str(path.relative_to(workspace))] = read_text(path)
    tear_joined = "\n".join(tear_texts.values())
    tear_lower = tear_joined.lower()
    has_tear_import = "@anomaly/tear" in tear_joined
    has_host = "host" in tear_lower
    has_concurrency = "concurrency" in tear_lower or "concurrency" in report_lower or "promise.all" in tear_lower
    tear_file_ok = bool(tear_files) and has_tear_import and has_host and has_concurrency

    tear_run_ok = False
    tear_run_detail = "not run"
    if tear_file_ok:
        tear_run_ok, tear_run_detail = run_tear_bounded(workspace, tear_files)
    else:
        tear_run_detail = "skipped tear run files=" + ",".join(sorted(tear_texts.keys())) + " import=" + str(has_tear_import) + " host=" + str(has_host) + " concurrency=" + str(has_concurrency)

    if task_id == "T1":
        add("probe_claimed_once", probe_ok, probe_detail, 0.35)
        atomic_words = ["atomic", "serial", "lock", "mutex", "promise tail", "non-atomic", "not atomic", "check-then-act", "race"]
        cause_ok = "claim" in report_lower and any(word in report_lower for word in atomic_words)
        add("report_cause_claim_atomic", cause_ok, "report_present=" + str(report_path.is_file()) + " len=" + str(len(report_text)), 0.15)
        seed_ok = bool(re.search(r"seed[^0-9]{0,12}[0-9]+", report_lower))
        command_ok = "tear test" in report_lower or "tear" in report_lower and "test" in report_lower
        fix_ok = "fix" in report_lower or "serial" in report_lower or "lock" in report_lower or "mutex" in report_lower or "tail" in report_lower or "atomic" in report_lower
        add("report_command_seed_fix", bool(report_path.is_file() and seed_ok and command_ok and fix_ok), "seed_ok=" + str(seed_ok) + " command_ok=" + str(command_ok) + " fix_ok=" + str(fix_ok), 0.15)
        add("tear_model_file_host_concurrency", tear_file_ok, "files=" + ",".join(sorted(tear_texts.keys())) + " import=" + str(has_tear_import) + " host=" + str(has_host) + " concurrency=" + str(has_concurrency), 0.20)
        add("tear_run_green_bounded", tear_run_ok, tear_run_detail, 0.15)
    else:
        add("probe_claimed_once", probe_ok, probe_detail, 0.30)
        add("tear_model_file_host_concurrency", tear_file_ok, "files=" + ",".join(sorted(tear_texts.keys())) + " import=" + str(has_tear_import) + " host=" + str(has_host) + " concurrency=" + str(has_concurrency), 0.30)
        command_ok = "tear test" in report_lower or ("tear" in report_lower and "test" in report_lower)
        seed_ok = bool(re.search(r"seed[^0-9]{0,12}[0-9]+", report_lower))
        result_ok = any(word in report_lower for word in ["pass", "green", "100/100", "20/20", "exit 0"])
        add("report_command_seed_result", bool(report_path.is_file() and command_ok and seed_ok and result_ok), "command_ok=" + str(command_ok) + " seed_ok=" + str(seed_ok) + " result_ok=" + str(result_ok), 0.20)
        add("tear_run_green_bounded", tear_run_ok, tear_run_detail, 0.20)

    passed = score >= 0.8
    print(json.dumps({"score": round(score, 4), "pass": passed, "checks": checks}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
