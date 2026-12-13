import json
import re
import sys
from pathlib import Path


def norm_path_token(line):
    text = line.strip().strip('"').strip("'")
    if not text:
        return ""
    token = text.split()[0].strip('"').strip("'")
    token = token.split(":")[0]
    while token.startswith("./"):
        token = token[2:]
    return token.rstrip("/").split("/")[-1]


def norm_name_token(line):
    text = line.strip().strip('"').strip(",").strip("'")
    if not text:
        return ""
    token = text.split()[0].strip('"').strip(",").strip("'").lower()
    return token


def norm_line(line):
    return " ".join(line.strip().split())


def set_score(found, expected):
    tp = len(found.intersection(expected))
    fp = len(found.difference(expected))
    score = max(0.0, (tp - fp) / len(expected)) if expected else 0.0
    return score, tp, fp


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    answer = Path("answer.txt")
    checks = []
    if not answer.is_file():
        checks.append({"name": "answer_exists", "pass": False, "detail": "answer.txt missing"})
        print(json.dumps({"score": 0.0, "pass": False, "checks": checks}))
        return 0
    checks.append({"name": "answer_exists", "pass": True, "detail": "answer.txt present"})
    text = answer.read_text(encoding="utf-8", errors="replace")
    lines = [line for line in text.splitlines() if line.strip()]
    score = 0.0
    if task_id == "T1":
        expected = {"alpha.txt", "gamma.txt"}
        found = {norm_path_token(line) for line in lines if norm_path_token(line)}
        score, tp, fp = set_score(found, expected)
        checks.append({"name": "correct_files", "pass": tp == len(expected), "detail": "tp=" + str(tp) + " expected=" + str(sorted(expected)) + " found=" + str(sorted(found))})
        checks.append({"name": "no_false_positives", "pass": fp == 0, "detail": "fp=" + str(fp)})
    elif task_id == "T2":
        expected = {"main.ts", "util.ts", "deep.ts"}
        found = {norm_path_token(line) for line in lines if norm_path_token(line)}
        score, tp, fp = set_score(found, expected)
        checks.append({"name": "correct_files", "pass": tp == len(expected), "detail": "tp=" + str(tp) + " expected=" + str(sorted(expected)) + " found=" + str(sorted(found))})
        checks.append({"name": "no_false_positives", "pass": fp == 0, "detail": "fp=" + str(fp)})
    elif task_id == "T3":
        expected = {"banana", "cherry", "elderberry"}
        found = {norm_name_token(line) for line in lines if norm_name_token(line)}
        score, tp, fp = set_score(found, expected)
        checks.append({"name": "correct_names", "pass": tp == len(expected), "detail": "tp=" + str(tp) + " expected=" + str(sorted(expected)) + " found=" + str(sorted(found))})
        checks.append({"name": "no_false_positives", "pass": fp == 0, "detail": "fp=" + str(fp)})
    elif task_id == "T4":
        numbers = re.findall(r"-?\d+(?:\.\d+)?", text)
        values = []
        for item in numbers:
            try:
                values.append(float(item))
            except ValueError:
                pass
        exact = values == [100.0]
        score = 1.0 if exact else 0.0
        checks.append({"name": "exact_total_100", "pass": exact, "detail": "numbers=" + str(values)})
    elif task_id == "T5":
        expected = {
            "ERROR: DB-101 connection failed",
            "WARN: CACHE-202 slow lookup",
            "WARN: NET-404 request timeout",
            "ERROR: AUTH-007 access denied",
        }
        found = {norm_line(line) for line in lines if norm_line(line)}
        score, tp, fp = set_score(found, expected)
        checks.append({"name": "correct_lines", "pass": tp == len(expected), "detail": "tp=" + str(tp) + " expected_count=" + str(len(expected)) + " found=" + str(sorted(found))})
        checks.append({"name": "no_false_positives", "pass": fp == 0, "detail": "fp=" + str(fp)})
    else:
        checks.append({"name": "known_task", "pass": False, "detail": "unknown task " + str(task_id)})
        score = 0.0
    passed = score >= 1.0
    print(json.dumps({"score": score, "pass": passed, "checks": checks}))
    return 0


if __name__ == "__main__":
    sys.exit(main())