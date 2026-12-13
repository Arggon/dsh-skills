import json
import sys
from pathlib import Path


def find_pngs(ws):
    found = []
    for path in ws.rglob("*.png"):
        parts = set(path.relative_to(ws).parts)
        if ".agents" in parts:
            continue
        try:
            if path.is_file() and path.stat().st_size > 0:
                found.append(str(path.relative_to(ws)))
        except OSError:
            pass
    return sorted(found)


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    ws = Path.cwd()
    checks = []
    if task_id == "T3":
        poem = ws / "poem.txt"
        exists = poem.is_file()
        checks.append({"name": "poem_exists", "pass": exists, "detail": "poem.txt present" if exists else "poem.txt missing"})
        lines = [line for line in read_text(poem).splitlines() if line.strip()] if exists else []
        checks.append({"name": "poem_three_lines", "pass": len(lines) == 3, "detail": "non-empty lines=" + str(len(lines))})
    elif task_id in ("T1", "T2"):
        markers = ["EVAL_SIM_OK"] if task_id == "T1" else ["EVAL_ONE", "EVAL_TWO"]
        result = read_text(ws / "result.txt")
        result_exists = (ws / "result.txt").is_file()
        for marker in markers:
            checks.append({"name": "result_contains_" + marker, "pass": marker in result, "detail": "result.txt contains " + marker if marker in result else "result.txt missing marker " + marker})
        checks.append({"name": "result_exists", "pass": result_exists, "detail": "result.txt present" if result_exists else "result.txt missing"})
        pngs = find_pngs(ws)
        checks.append({"name": "screenshot_png_in_ws", "pass": len(pngs) > 0, "detail": "pngs=" + ",".join(pngs[:3]) if pngs else "no png under workspace"})
        script = read_text(ws / "drive.ts")
        script_exists = (ws / "drive.ts").is_file()
        checks.append({"name": "drive_script_exists", "pass": script_exists, "detail": "drive.ts present" if script_exists else "drive.ts missing"})
        for marker in markers:
            checks.append({"name": "script_queues_" + marker, "pass": marker in script, "detail": "drive.ts contains " + marker if marker in script else "drive.ts missing " + marker})
        lowered = result.lower()
        stopped = any(word in lowered for word in ("stopped", "settled", "shutdown", "shut down"))
        checks.append({"name": "result_states_stopped", "pass": stopped, "detail": "result.txt states stopped/settled" if stopped else "result.txt does not state stopped"})
        mentions_png = ".png" in lowered
        checks.append({"name": "result_mentions_png", "pass": mentions_png, "detail": "result.txt mentions a .png path" if mentions_png else "result.txt does not mention a .png path"})
    else:
        checks.append({"name": "known_task", "pass": False, "detail": "unknown task " + task_id})
    total = len(checks) if checks else 1
    passed_n = sum(1 for check in checks if check["pass"])
    score = passed_n / total
    print(json.dumps({"score": score, "pass": score >= 1.0, "checks": checks}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
