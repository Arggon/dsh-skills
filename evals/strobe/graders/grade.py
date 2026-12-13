import json
import re
import sys
from pathlib import Path


def durations_ms(text):
    values = []
    pattern = r"(\d[\d,]*(?:\.\d+)?)\s*(µs|μs|us|μs|ms|s|sec|seconds)\b"
    for m in re.finditer(pattern, text.lower()):
        try:
            n = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        unit = m.group(2)
        if unit in ("µs", "μs", "us"):
            values.append(n / 1000.0)
        elif unit == "ms":
            values.append(n)
        else:
            values.append(n * 1000.0)
    return values


def percents(text):
    out = []
    for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s*%", text):
        try:
            out.append(float(m.group(1).replace(",", "")))
        except ValueError:
            pass
    return out


def ratios(text):
    out = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:x|×|times)\b", text.lower()):
        try:
            out.append(float(m.group(1)))
        except ValueError:
            pass
    return out


def has_in(values, lo, hi):
    return any(lo <= v <= hi for v in values)


def grade_t1(text):
    checks = []
    score = 0.0
    low = text.lower()
    vals = durations_ms(text)
    if "run.duration" in low:
        checks.append({"name": "metric_named", "pass": True, "detail": "run.duration named"})
        score += 0.10
    elif "duration" in low:
        checks.append({"name": "metric_named", "pass": True, "detail": "duration named, not full metric name"})
        score += 0.05
    else:
        checks.append({"name": "metric_named", "pass": False, "detail": "no duration metric named"})
    direction = False
    for line in low.splitlines():
        if ("true" in line and "faster" in line) or ("sleep" in line and "slower" in line) or ("head" in line and "slower" in line):
            direction = True
    if not direction and "verdict" in low and ("true" in low and "faster" in low or "sleep" in low and "slower" in low):
        direction = True
    if direction:
        checks.append({"name": "direction", "pass": True, "detail": "true faster / sleep slower stated"})
        score += 0.20
    else:
        checks.append({"name": "direction", "pass": False, "detail": "no correct faster/slower direction statement"})
    small = has_in(vals, 0.3, 20.0)
    checks.append({"name": "small_value", "pass": small, "detail": "durations_ms sample=" + str([round(v, 3) for v in vals[:8]])})
    if small:
        score += 0.15
    large = has_in(vals, 140.0, 280.0)
    checks.append({"name": "large_value", "pass": large, "detail": "large duration 140-280ms present=" + str(large)})
    if large:
        score += 0.15
    pcts = percents(text)
    first_pct = pcts[0] if pcts else 0.0
    ratio_ok = False
    ratio_detail = "no ratio"
    computed = 0.0
    if vals and max(vals) > 0 and min(v for v in vals if v > 0) > 0:
        computed = max(vals) / min(v for v in vals if v > 0)
        ratio_detail = "computed_ratio=" + str(round(computed, 2))
    rats = ratios(text)
    if rats:
        ratio_detail += " stated_ratio=" + str(max(rats))
    if computed > 50 or (rats and max(rats) > 50):
        ratio_ok = True
        score += 0.15
    elif computed > 10 or (rats and max(rats) > 10):
        ratio_ok = True
        score += 0.075
    checks.append({"name": "ratio_magnitude", "pass": ratio_ok, "detail": ratio_detail})
    big_pcts = [p for p in pcts if p > 5000]
    mid_pcts = [p for p in pcts if p > 1000]
    if big_pcts:
        checks.append({"name": "percent_difference", "pass": True, "detail": "percent=" + str(big_pcts[0])})
        score += 0.15
    elif mid_pcts:
        checks.append({"name": "percent_difference", "pass": True, "detail": "percent=" + str(mid_pcts[0])})
        score += 0.075
    else:
        checks.append({"name": "percent_difference", "pass": False, "detail": "percent=" + str(first_pct)})
    exp_ok = bool(re.search(r"exp_[A-Za-z0-9_-]+", text))
    checks.append({"name": "experiment_id", "pass": exp_ok, "detail": "exp id present=" + str(exp_ok)})
    if exp_ok:
        score += 0.05
    return score, checks


def grade_t2(text):
    checks = []
    score = 0.0
    low = text.lower()
    vals = durations_ms(text)
    small = has_in(vals, 25.0, 90.0)
    checks.append({"name": "small_value_005", "pass": small, "detail": "vals_ms=" + str([round(v, 3) for v in vals[:8]])})
    if small:
        score += 0.15
    large = has_in(vals, 150.0, 280.0)
    checks.append({"name": "large_value_02", "pass": large, "detail": "large present=" + str(large)})
    if large:
        score += 0.15
    diff_ok = False
    diff_detail = "no diff"
    cands_small = [v for v in vals if 25.0 <= v <= 90.0]
    cands_large = [v for v in vals if 150.0 <= v <= 280.0]
    if cands_small and cands_large:
        d = cands_large[0] - cands_small[0]
        diff_detail = "computed_diff_ms=" + str(round(d, 3))
        if 90.0 <= d <= 210.0:
            diff_ok = True
    if has_in(vals, 90.0, 210.0) and ("diff" in low or "shift" in low):
        diff_detail += " stated_diff_present"
        diff_ok = True
    checks.append({"name": "difference_about_150ms", "pass": diff_ok, "detail": diff_detail})
    if diff_ok:
        score += 0.20
    pcts = percents(text)
    rats = ratios(text)
    rp_ok = False
    rp_detail = "pcts=" + str(pcts[:3]) + " ratios=" + str(rats[:3])
    if any(2.5 <= r <= 6.0 for r in rats) or any(150.0 <= p <= 600.0 for p in pcts):
        rp_ok = True
        score += 0.15
    elif any(60.0 <= p < 150.0 for p in pcts):
        rp_ok = True
        score += 0.075
    checks.append({"name": "ratio_or_percent", "pass": rp_ok, "detail": rp_detail})
    overhead_ok = "overhead" in low and ("noise" in low or "budget" in low or "variance" in low or "µs" in low or "us" in low or "ms" in low)
    checks.append({"name": "overhead_discussion", "pass": overhead_ok, "detail": "overhead word=" + str("overhead" in low)})
    if overhead_ok:
        score += 0.15
    bad = ("only overhead" in low) or ("just noise" in low) or ("merely overhead" in low) or ("no real difference" in low)
    real_ok = ("real" in low) and not bad
    checks.append({"name": "real_conclusion", "pass": real_ok, "detail": "real word=" + str("real" in low) + " bad_phrase=" + str(bad)})
    if real_ok:
        score += 0.15
    return score, checks


def elapsed_seconds(text):
    vals = []
    for m in re.finditer(r"(\d+)m(\d+(?:\.\d+)?)s\b", text):
        vals.append(int(m.group(1)) * 60 + float(m.group(2)))
    for m in re.finditer(r"\b(\d+):(\d{2}(?:\.\d+)?)\b", text):
        vals.append(int(m.group(1)) * 60 + float(m.group(2)))
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*ms\b", text, flags=re.I):
        vals.append(float(m.group(1)) / 1000.0)
    for m in re.finditer(r"(\d+\.\d+)\s*s\b", text):
        vals.append(float(m.group(1)))
    if len(vals) < 3:
        for m in re.finditer(r"(?<!sleep )(\d+\.\d+)", text):
            v = float(m.group(1))
            if 0.08 <= v <= 5.0:
                vals.append(v)
    return vals


def grade_t3(text):
    checks = []
    score = 0.0
    vals = elapsed_seconds(text)
    good = [v for v in vals if 0.085 <= v <= 2.0]
    frac = min(len(good), 3) / 3.0
    score += 0.60 * frac
    ok3 = len(good) >= 3
    checks.append({"name": "three_elapsed_values", "pass": ok3, "detail": "good_count=" + str(len(good)) + " vals=" + str([round(v, 4) for v in vals[:8]])})
    plausible = ok3 and all(0.085 <= v <= 2.0 for v in good[:3])
    checks.append({"name": "values_plausible", "pass": plausible, "detail": "first3_good=" + str([round(v, 4) for v in good[:3]])})
    if plausible:
        score += 0.30
    return score, checks


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    workspace = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.cwd()
    checks = []
    if task_id == "T3":
        out = workspace / "out.txt"
        if not out.is_file():
            print(json.dumps({"score": 0.0, "pass": False, "checks": [{"name": "output_exists", "pass": False, "detail": "out.txt missing"}]}))
            return 0
        checks.append({"name": "output_exists", "pass": True, "detail": "out.txt present"})
        text = out.read_text(encoding="utf-8", errors="replace")
        sub_score, sub_checks = grade_t3(text)
        score = 0.10 + sub_score
        checks.extend(sub_checks)
    elif task_id in ("T1", "T2"):
        out = workspace / "verdict.txt"
        if not out.is_file():
            print(json.dumps({"score": 0.0, "pass": False, "checks": [{"name": "output_exists", "pass": False, "detail": "verdict.txt missing"}]}))
            return 0
        checks.append({"name": "output_exists", "pass": True, "detail": "verdict.txt present"})
        text = out.read_text(encoding="utf-8", errors="replace")
        if task_id == "T1":
            sub_score, sub_checks = grade_t1(text)
        else:
            sub_score, sub_checks = grade_t2(text)
        score = 0.05 + sub_score
        checks.extend(sub_checks)
    else:
        print(json.dumps({"score": 0.0, "pass": False, "checks": [{"name": "known_task", "pass": False, "detail": "unknown task " + task_id}]}))
        return 0
    score = round(max(0.0, min(1.0, score)), 4)
    print(json.dumps({"score": score, "pass": score >= 1.0, "checks": checks}))
    return 0


if __name__ == "__main__":
    sys.exit(main())