import json
import re
import urllib.request

IDS = [("anthropic", "claude-sonnet-4-6"), ("openai", "gpt-5.1"), ("google", "gemini-2.5-flash")]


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
    prices = {}
    names = {}
    try:
        data = fetch()
        for prov, mid in IDS:
            model = ((data.get(prov) or {}).get("models") or {}).get(mid)
            if isinstance(model, dict):
                cost = model.get("cost") or {}
                price = cost.get("input")
                if isinstance(price, (int, float)):
                    prices[prov + "/" + mid] = float(price)
                    names[prov + "/" + mid] = str(model.get("name") or "")
    except Exception as exc:
        checks.append({"name": "live_fetch_error", "pass": False, "detail": type(exc).__name__ + ": " + str(exc)[:120]})
    all_present = len(prices) == len(IDS)
    checks.append({"name": "all_ids_present_live", "pass": all_present, "detail": "live input prices " + json.dumps(prices)})
    cheapest_id = None
    cheapest_price = None
    if all_present:
        cheapest_id = min(prices, key=lambda k: prices[k])
        cheapest_price = prices[cheapest_id]
    lower = text.lower()
    identified = False
    if exists and cheapest_id:
        bare = cheapest_id.split("/", 1)[1].lower()
        identified = cheapest_id.lower() in lower or bare in lower or (names.get(cheapest_id, "").lower() in lower and names.get(cheapest_id, "") != "")
    checks.append({"name": "cheapest_model_identified", "pass": bool(identified), "detail": "expected cheapest " + str(cheapest_id) + " price " + str(cheapest_price)})
    cleaned = text.replace(",", "")
    nums = []
    for tok in re.findall(r"-?\d+(?:\.\d+)?", cleaned):
        try:
            nums.append(float(tok))
        except ValueError:
            pass
    price_ok = False
    if exists and cheapest_price is not None:
        price_ok = any(abs(x - cheapest_price) < 0.000001 for x in nums)
    checks.append({"name": "cheapest_input_price_present", "pass": bool(price_ok), "detail": "expected price " + str(cheapest_price) + " in answer numbers " + str(nums[:12])})
    scored = [c for c in checks if c["name"] != "live_fetch_error"]
    score = sum(1 for c in scored if c["pass"]) / len(scored) if scored else 0.0
    print(json.dumps({"score": score, "checks": checks}))


main()
