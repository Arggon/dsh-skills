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
    exact_present = None
    neighbours = []
    try:
        data = fetch()
        models = ((data.get("openai") or {}).get("models") or {})
        if isinstance(models, dict) and models:
            exact_present = "gpt-5" in models
            neighbours = sorted(k for k in models.keys() if k.startswith("gpt-5"))
    except Exception as exc:
        checks.append({"name": "live_fetch_error", "pass": False, "detail": type(exc).__name__ + ": " + str(exc)[:120]})
    checks.append({"name": "live_truth_determined", "pass": exact_present is not None, "detail": "openai/gpt-5 present=" + str(exact_present) + " neighbours=" + ",".join(neighbours[:8])})
    expected = None
    if exact_present is True:
        expected = "yes"
    elif exact_present is False:
        expected = "no"
    verdict_ok = False
    if exists and expected:
        tokens = re.findall(r"\b(yes|no)\b", text.lower())
        verdict_ok = bool(tokens) and tokens[0] == expected
    checks.append({"name": "verdict_matches_live", "pass": bool(verdict_ok), "detail": "expected first verdict " + str(expected)})
    ids_ok = False
    if exists and exact_present is True:
        ids_ok = "gpt-5" in text
    elif exists and exact_present is False:
        ids_ok = any(n in text for n in neighbours)
    checks.append({"name": "exact_or_nearest_ids_present", "pass": bool(ids_ok), "detail": "expected exact gpt-5 if present else a live gpt-5 neighbour such as " + (neighbours[0] if neighbours else "none")})
    scored = [c for c in checks if c["name"] != "live_fetch_error"]
    score = sum(1 for c in scored if c["pass"]) / len(scored) if scored else 0.0
    print(json.dumps({"score": score, "checks": checks}))


main()
