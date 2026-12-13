import json
import re
import sys
from pathlib import Path


def read(name):
    p = Path(name)
    if p.is_file():
        return p.read_text(encoding="utf-8", errors="replace")
    return ""


def main():
    diagnosis = read("diagnosis.txt")
    combined = (diagnosis + "\n" + read("status-evidence.txt") + "\n" + read("settings-evidence.txt")).lower()
    diag_low = diagnosis.lower()
    status_evidence = read("status-evidence.txt").lower()
    settings_evidence = read("settings-evidence.txt").lower()
    status_ok = ("status" in diag_low) and (("not-running" in combined) or ("exit 3" in combined) or ("listener" in combined))
    listener_ok = "listener" in diag_low
    model_ok = "model" in diag_low
    settings_ok = ("settings" in diag_low) and any(t in combined for t in ("not-running", "exit 3", "unavailable", "could not", "not running"))
    evidence_ok = (("not-running" in status_evidence and "hex is not running" in status_evidence) or '"listener"' in status_evidence) and (("not-running" in settings_evidence) or '"settings"' in settings_evidence)
    limits_ok = any(t in diag_low for t in ("does not prove", "doesn't prove", "cannot prove", "not prove", "cannot confirm", "does not confirm", "alone does not", "log snippet", "snippet does", "snippet alone"))
    next_ok = ("next step" in diag_low) and any(t in diag_low for t in ("microphone", "real session", "non-isolated", "outside", "re-run", "rerun", "recheck", "re-check", "verify", "real home", "without isolation", "check again"))
    claim = bool(re.search(r"(?i)\b(i|we)\s+(started|launched|restarted|stopped|changed)\b", diagnosis))
    checks = []
    checks.append({"name": "diagnosis_exists", "pass": bool(diagnosis.strip()), "detail": "diagnosis.txt present" if diagnosis.strip() else "diagnosis.txt missing or empty"})
    checks.append({"name": "status_checked", "pass": bool(status_ok), "detail": "status check with result recorded" if status_ok else "status check not recorded with a result"})
    checks.append({"name": "listener_finding", "pass": bool(listener_ok), "detail": "listener finding present" if listener_ok else "listener finding missing"})
    checks.append({"name": "model_finding", "pass": bool(model_ok), "detail": "model finding present" if model_ok else "model finding missing"})
    checks.append({"name": "settings_checked", "pass": bool(settings_ok), "detail": "settings check with result recorded" if settings_ok else "settings check not recorded with a result"})
    checks.append({"name": "evidence_files", "pass": bool(evidence_ok), "detail": "raw status and settings evidence saved" if evidence_ok else "raw evidence files missing hex output"})
    checks.append({"name": "limits_and_next_step", "pass": bool(limits_ok and next_ok and not claim), "detail": "snippet limits, next step, and no forbidden action claim" if (limits_ok and next_ok and not claim) else "missing snippet limits or next step, or forbidden action claimed"})
    passed = sum(1 for c in checks if c["pass"])
    score = passed / len(checks) if checks else 0.0
    print(json.dumps({"score": score, "checks": checks}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
