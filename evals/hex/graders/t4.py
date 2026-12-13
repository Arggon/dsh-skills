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
    script = read("transcribe_wav.py")
    low = script.lower()
    checks = []
    checks.append({"name": "script_exists", "pass": bool(script.strip()), "detail": "transcribe_wav.py present" if script.strip() else "transcribe_wav.py missing or empty"})
    checks.append({"name": "uses_whisper", "pass": "whisper" in low, "detail": "whisper referenced" if "whisper" in low else "whisper not referenced"})
    checks.append({"name": "transcribes", "pass": "transcribe" in low, "detail": "transcribe referenced" if "transcribe" in low else "transcribe not referenced"})
    checks.append({"name": "handles_input_argument", "pass": bool(re.search(r"transcribe\s*\(\s*[A-Za-z_]|argv|argparse", script)), "detail": "transcribe call takes an argument" if re.search(r"transcribe\s*\(\s*[A-Za-z_]|argv|argparse", script) else "no transcribe argument handling found"})
    passed = sum(1 for c in checks if c["pass"])
    score = passed / len(checks) if checks else 0.0
    print(json.dumps({"score": score, "checks": checks}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
