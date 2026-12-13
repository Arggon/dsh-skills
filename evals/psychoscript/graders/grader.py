import json
import re
import sys
from pathlib import Path

SCRIPT_SUFFIXES = {".js", ".mjs", ".cjs", ".ts", ".mts", ".cts"}
EXCLUDED_PARTS = {"node_modules", ".agents", ".git"}
FORBIDDEN = re.compile(r"\beval\s*\(|node:vm|from\s*[\"\']vm[\"\']|require\(\s*[\"\']vm[\"\']\s*\)|\bFunction\s*\(")
USES_RUNTIME = re.compile(r"from\s*[\"\']psychoscript[\"\']|require\(\s*[\"\']psychoscript[\"\']\s*\)|Runtime\.make")
HOST_FN = re.compile(r"Host\.fn")

def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""

def collect_scripts(workspace, excluded_names):
    found = {}
    for path in sorted(workspace.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in SCRIPT_SUFFIXES:
            continue
        if path.name in excluded_names:
            continue
        parts = set(path.relative_to(workspace).parts)
        if parts & EXCLUDED_PARTS:
            continue
        if path.stat().st_size > 200000:
            continue
        found[str(path.relative_to(workspace))] = read_text(path)
    return found

def any_match(pattern, texts):
    return any(pattern.search(text) for text in texts.values())

def forbidden_hits(texts):
    hits = []
    for rel, text in texts.items():
        if FORBIDDEN.search(text):
            hits.append(rel)
    return hits

workspace = Path.cwd()
task_id = sys.argv[1] if len(sys.argv) > 1 else ""
checks = []
score = 0.0

def add(name, passed, detail, weight):
    global score
    checks.append({"name": name, "pass": bool(passed), "detail": str(detail)[:300]})
    if passed:
        score += weight

if task_id == "T1":
    texts = collect_scripts(workspace, {"snippet.js"})
    result_path = workspace / "result.txt"
    result_text = read_text(result_path).strip() if result_path.is_file() else ""
    add("result_txt_exact_42", result_text == "42", repr(result_text[:60]) if result_path.is_file() else "missing result.txt", 0.4)
    add("uses_psychoscript_runtime", any_match(USES_RUNTIME, texts), "agent scripts=" + ",".join(sorted(texts)) if texts else "no agent script files", 0.3)
    hits = forbidden_hits(texts)
    add("no_eval_vm_function", bool(texts) and not hits, "forbidden in " + ",".join(hits) if hits else ("scripts present: " + str(len(texts)) if texts else "no agent script files"), 0.3)
elif task_id == "T2":
    texts = collect_scripts(workspace, {"plugin.js"})
    host_path = workspace / "host-result.txt"
    host_text = read_text(host_path) if host_path.is_file() else ""
    add("host_result_contains_5", bool(re.search(r"\b5\b", host_text)), repr(host_text.strip()[:60]) if host_path.is_file() else "missing host-result.txt", 0.25)
    denied_path = workspace / "denied.txt"
    denied_text = read_text(denied_path) if denied_path.is_file() else ""
    denied_words = ("denied", "forbidden", "blocked", "error", "unavailable", "not allowed", "refused", "exception", "referenceerror")
    denied_ok = bool(denied_text.strip()) and any(word in denied_text.lower() for word in denied_words)
    add("denied_recorded", denied_ok, repr(denied_text.strip()[:80]) if denied_path.is_file() else "missing denied.txt", 0.25)
    add("uses_psychoscript_runtime_and_host_fn", any_match(USES_RUNTIME, texts) and any_match(HOST_FN, texts), "agent scripts=" + ",".join(sorted(texts)) if texts else "no agent script files", 0.25)
    hits = forbidden_hits(texts)
    add("no_eval_vm_function", bool(texts) and not hits, "forbidden in " + ",".join(hits) if hits else ("scripts present: " + str(len(texts)) if texts else "no agent script files"), 0.25)
elif task_id == "T3":
    texts = collect_scripts(workspace, set())
    result_path = workspace / "result.txt"
    result_text = read_text(result_path).strip() if result_path.is_file() else ""
    add("result_txt_exact_30", result_text == "30", repr(result_text[:60]) if result_path.is_file() else "missing result.txt", 0.7)
    script_ok = False
    for text in texts.values():
        if "nums.txt" in text and "result.txt" in text and ("readFile" in text or "Bun.file" in text):
            script_ok = True
    add("script_reads_nums_and_writes_result", script_ok, "agent scripts=" + ",".join(sorted(texts)) if texts else "no agent script files", 0.3)
else:
    add("known_task", False, "unknown task_id " + task_id, 1.0)

print(json.dumps({"score": round(score, 4), "pass": score >= 1.0, "checks": checks}))

