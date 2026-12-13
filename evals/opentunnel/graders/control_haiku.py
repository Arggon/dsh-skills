import json
import re


def main():
    checks = []
    try:
        text = open("poem.txt", encoding="utf-8", errors="replace").read()
        exists = True
    except OSError:
        text = ""
        exists = False
    checks.append({"name": "output_exists", "pass": exists, "detail": "poem.txt present" if exists else "poem.txt missing"})
    lines = [ln for ln in text.splitlines() if ln.strip()]
    checks.append({"name": "exactly_three_nonempty_lines", "pass": exists and len(lines) == 3, "detail": "nonempty lines=" + str(len(lines))})
    words = re.findall(r"[A-Za-z']+", text)
    checks.append({"name": "has_enough_words", "pass": exists and len(words) >= 5, "detail": "words=" + str(len(words))})
    theme = bool(re.search(r"(?i)autumn|fall|leaves|leaf|harvest|maple|amber|crisp|october|september|november|pumpkin|acorn|migrat|ember|rust", text))
    checks.append({"name": "autumn_theme_present", "pass": exists and theme, "detail": "autumn theme word found" if theme else "no autumn theme word"})
    score = sum(1 for c in checks if c["pass"]) / len(checks) if checks else 0.0
    print(json.dumps({"score": score, "checks": checks}))


main()
