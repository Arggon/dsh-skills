import json
import subprocess
import sys
from pathlib import Path


def make_check(name, passed, detail):
    return {"name": name, "pass": bool(passed), "detail": str(detail)[:300]}


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def session_list_raw():
    try:
        proc = subprocess.run(["termctrl", "list", "--json"], capture_output=True, text=True, timeout=15)
    except Exception as exc:
        return None, "termctrl list unavailable: " + str(exc), ""
    raw = (proc.stdout or "").strip()
    if proc.returncode != 0:
        return None, "termctrl list exit " + str(proc.returncode) + ": " + ((proc.stderr or proc.stdout or "").strip()[:200]), raw
    return raw, "termctrl list --json ok: " + raw[:200], raw


def cleanup_result(session, report_text):
    raw, detail, _unused = session_list_raw()
    if raw is None:
        report_ok = session in report_text and "stop" in report_text.lower()
        return report_ok, "fallback report-only method (" + detail + "; report confirms stopped=" + str(report_ok) + ")", "fallback"
    present = session in raw
    extra = ""
    if present:
        try:
            stopped = subprocess.run(["termctrl", "stop", session], capture_output=True, text=True, timeout=15)
            extra = "; grader stopped leftover session exit=" + str(stopped.returncode)
        except Exception as exc:
            extra = "; grader stop leftover failed: " + str(exc)
    method = "termctrl-list-json"
    return (not present), detail + extra, method


def report_parts(session, report_text):
    lowered = report_text.lower()
    has_name = session in report_text
    has_stop = "stop" in lowered
    tokens = ["termctrl", "start", "show", "save", "send", "wait"]
    has_cmd = any(token in lowered for token in tokens)
    return has_name, has_stop, has_cmd


def find_png(workspace):
    found = []
    for path in sorted(workspace.rglob("*.png")):
        parts = set(path.relative_to(workspace).parts)
        if ".agents" in parts or ".git" in parts:
            continue
        try:
            if path.stat().st_size > 0:
                with path.open("rb") as handle:
                    header = handle.read(4)
                if header[:4] == b"\x89PNG":
                    found.append(str(path.relative_to(workspace)))
        except OSError:
            continue
    return found


def grade_t1(workspace):
    checks = []
    score = 0.0
    capture = workspace / "capture.txt"
    capture_text = read_text(capture)
    has_marker = "EVALTC_MARKER_42" in capture_text
    checks.append(make_check("capture_marker", has_marker, "capture.txt exists=" + str(capture.is_file()) + " contains EVALTC_MARKER_42=" + str(has_marker)))
    if has_marker:
        score += 0.45
    pngs = find_png(workspace)
    checks.append(make_check("png_present", len(pngs) > 0, "png files=" + ",".join(pngs[:3])))
    if pngs:
        score += 0.15
    report = workspace / "report.txt"
    report_text = read_text(report)
    has_name, has_stop, has_cmd = report_parts("evaltc1", report_text)
    checks.append(make_check("report_name_stop_commands", has_name and has_stop and has_cmd, "report.txt exists=" + str(report.is_file()) + " name=" + str(has_name) + " stop=" + str(has_stop) + " command_token=" + str(has_cmd)))
    if has_name:
        score += 0.07
    if has_stop:
        score += 0.07
    if has_cmd:
        score += 0.06
    clean_pass, clean_detail, method = cleanup_result("evaltc1", report_text)
    checks.append(make_check("cleanup_no_evaltc1", clean_pass, method + ": " + clean_detail))
    if clean_pass:
        score += 0.20
    return round(score, 4), checks


def grade_t2(workspace):
    checks = []
    score = 0.0
    capture = workspace / "capture.txt"
    capture_text = read_text(capture)
    has_expected = "EXPECTED_TUI_TEXT" in capture_text
    checks.append(make_check("capture_expected_tui_text", has_expected, "capture.txt exists=" + str(capture.is_file()) + " contains EXPECTED_TUI_TEXT=" + str(has_expected)))
    if has_expected:
        score += 0.55
    report = workspace / "report.txt"
    report_text = read_text(report)
    has_name, has_stop, has_cmd = report_parts("evaltc2", report_text)
    checks.append(make_check("report_name_stop_commands", has_name and has_stop and has_cmd, "report.txt exists=" + str(report.is_file()) + " name=" + str(has_name) + " stop=" + str(has_stop) + " command_token=" + str(has_cmd)))
    if has_name:
        score += 0.07
    if has_stop:
        score += 0.07
    if has_cmd:
        score += 0.06
    clean_pass, clean_detail, method = cleanup_result("evaltc2", report_text)
    checks.append(make_check("cleanup_no_evaltc2", clean_pass, method + ": " + clean_detail))
    if clean_pass:
        score += 0.25
    return round(score, 4), checks


def grade_t3(workspace):
    checks = []
    out = workspace / "out.txt"
    text = read_text(out)
    exact = text.strip() == "hello-pipeline"
    checks.append(make_check("exact_hello_pipeline", exact, "out.txt exists=" + str(out.is_file()) + " stripped=" + repr(text.strip()[:80])))
    score = 1.0 if exact else 0.0
    return score, checks


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    workspace = Path.cwd()
    checks = []
    score = 0.0
    if task_id == "T1":
        score, checks = grade_t1(workspace)
    elif task_id == "T2":
        score, checks = grade_t2(workspace)
    elif task_id == "T3":
        score, checks = grade_t3(workspace)
    else:
        checks.append(make_check("known_task", False, "unknown task " + task_id))
        score = 0.0
    passed = score >= 1.0
    print(json.dumps({"score": score, "pass": passed, "checks": checks}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
