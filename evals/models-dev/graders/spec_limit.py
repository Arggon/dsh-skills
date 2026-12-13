import json
import re
import urllib.request


def fetch():
    req = urllib.request.Request("https://models.dev/api.json", headers={"User-Agent": "models-dev-eval/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def main():
    checks = []
    try:
        text = open("answer.txt", encoding="utf-8", errors="replace").read()
        exists = True
    except OSError:
        text = ""
        exists = False
    checks.append({"name": "output_exists", "pass": exists, "detail": "answer.txt present" if exists else "answer.txt missing"})
    model = None
    fetch_ok = False
    context = None
    output = None
    try:
        data = fetch()
        model = ((data.get("anthropic") or {}).get("models") or {}).get("claude-sonnet-4-6")
        if isinstance(model, dict):
            limit = model.get("limit") or {}
            context = limit.get("context")
            output = limit.get("output")
            fetch_ok = isinstance(context, (int, float)) and isinstance(output, (int, float))
    except Exception as exc:
        fetch_ok = False
        checks.append({"name": "live_fetch_error", "pass": False, "detail": type(exc).__name__ + ": " + str(exc)[:120]})
    if not any(c["name"] == "live_fetch_error" for c in checks):
        checks.append({"name": "live_model_present", "pass": fetch_ok, "detail": "anthropic/claude-sonnet-4-6 limit fetched live" if fetch_ok else "live model or limit missing"})
    cleaned = text.replace(",", "")
    nums = []
    for tok in re.findall(r"-?\d+(?:\.\d+)?", cleaned):
        try:
            nums.append(float(tok))
        except ValueError:
            pass
    def has(target):
        if not exists or not isinstance(target, (int, float)):
            return False
        return any(abs(x - float(target)) < 0.000001 for x in nums)
    checks.append({"name": "context_number_correct", "pass": has(context), "detail": "expected context " + str(context) + " in answer numbers " + str(nums[:12])})
    checks.append({"name": "output_number_correct", "pass": has(output), "detail": "expected output " + str(output) + " in answer numbers " + str(nums[:12])})
    total = len([c for c in checks if c["name"] != "live_fetch_error"]) if any(c["name"] == "live_fetch_error" for c in checks) else len(checks)
    passed = sum(1 for c in checks if c["pass"])
    score = passed / total if total else 0.0
    print(json.dumps({"score": score, "checks": checks}))


main()
