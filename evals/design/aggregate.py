#!/usr/bin/env python3
import argparse
import json
import math
import random
import sys
from pathlib import Path

SEED = 20261211
REPS = 10000


def load_rows(paths):
    rows = []
    for p in paths:
        if not p:
            continue
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sem(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return sd / math.sqrt(len(xs))


def wilson(k, n):
    if n == 0:
        return [0.0, 0.0]
    z = 1.96
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def _end_to_end(r):
    if "end_to_end_pass" in r and r["end_to_end_pass"] is not None:
        return bool(r["end_to_end_pass"])
    return bool(r.get("pass") and (r.get("arm") in (None, "without_skill", "baseline") or r.get("triggered")))


def arm_stats(rows):
    rates = [float(r.get("pass_rate", 1.0 if r.get("pass") else 0.0)) for r in rows]
    passes = sum(1 for r in rows if r.get("pass"))
    triggered_n = sum(1 for r in rows if r.get("triggered"))
    e2e_n = sum(1 for r in rows if _end_to_end(r))
    by_task = {}
    art_by_task = {}
    for r in rows:
        by_task.setdefault(r["task"], []).append(float(r.get("pass_rate", 1.0 if r.get("pass") else 0.0)))
        art_by_task.setdefault(r["task"], []).append(1.0 if r.get("pass") else 0.0)
    task_means = {t: mean(v) for t, v in by_task.items()}
    art_task_means = {t: mean(v) for t, v in art_by_task.items()}
    return {
        "n": len(rows),
        "passes": passes,
        "micro_pass_rate": round(mean(rates), 4),
        "macro_pass_rate": round(mean(list(task_means.values())), 4) if task_means else 0.0,
        "sem": round(sem(rates), 4),
        "wilson95": wilson(passes, len(rows)),
        "pass_at_1": round(passes / len(rows), 4) if rows else 0.0,
        "task_means": {t: round(v, 4) for t, v in sorted(task_means.items())},
        "artifact_pass_rate": round(passes / len(rows), 4) if rows else 0.0,
        "artifact_task_means": {t: round(v, 4) for t, v in sorted(art_task_means.items())},
        "triggered_n": triggered_n,
        "triggered_rate": round(triggered_n / len(rows), 4) if rows else 0.0,
        "end_to_end_n": e2e_n,
        "end_to_end_rate": round(e2e_n / len(rows), 4) if rows else 0.0,
    }


def bootstrap_delta(base_means, with_means):
    tasks = sorted(set(base_means) & set(with_means))
    if not tasks:
        return None
    rng = random.Random(SEED)
    deltas = []
    for _ in range(REPS):
        picked = [rng.choice(tasks) for _ in tasks]
        deltas.append(mean([with_means[t] for t in picked]) - mean([base_means[t] for t in picked]))
    deltas.sort()
    lo = deltas[int(0.025 * len(deltas))]
    hi = deltas[min(len(deltas) - 1, int(0.975 * len(deltas)))]
    return [round(lo, 4), round(hi, 4)]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Aggregate design eval results")
    ap.add_argument("--results", nargs="*", default=[], help="results.jsonl file(s); arms are split by the arm field")
    ap.add_argument("--baseline", default=None, help="results.jsonl for the baseline (without_skill) arm")
    ap.add_argument("--with-skill", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    paths = list(args.results)
    tagged = []
    rows = load_rows(paths)
    for r in rows:
        tagged.append(r)
    if args.baseline:
        for r in load_rows([args.baseline]):
            r = dict(r)
            r.setdefault("arm", "without_skill")
            tagged.append(r)
    if args.with_skill:
        for r in load_rows([args.with_skill]):
            r = dict(r)
            r.setdefault("arm", "with_skill")
            tagged.append(r)
    base_rows = [r for r in tagged if r.get("arm") in ("without_skill", "baseline")]
    with_rows = [r for r in tagged if r.get("arm") == "with_skill"]
    base = arm_stats(base_rows)
    wth = arm_stats(with_rows)
    all_tasks = sorted(set(base["task_means"]) | set(wth["task_means"]))
    per_task = []
    for t in all_tasks:
        b = base["task_means"].get(t)
        w = wth["task_means"].get(t)
        per_task.append({
            "task": t,
            "baseline_pass_rate": b,
            "with_skill_pass_rate": w,
            "baseline_artifact_pass_rate": base["artifact_task_means"].get(t),
            "with_skill_artifact_pass_rate": wth["artifact_task_means"].get(t),
            "delta_pp": round((w - b) * 100, 2) if (b is not None and w is not None) else None,
            "n_baseline": sum(1 for r in base_rows if r["task"] == t),
            "n_with_skill": sum(1 for r in with_rows if r["task"] == t),
        })
    both = bool(base_rows and with_rows)
    delta_pp = round((wth["macro_pass_rate"] - base["macro_pass_rate"]) * 100, 2) if both else None
    if both and base["micro_pass_rate"] < 1:
        gain = round((wth["micro_pass_rate"] - base["micro_pass_rate"]) / (1 - base["micro_pass_rate"]), 4)
    else:
        gain = None
    summary = {
        "seed": SEED,
        "arms": {"without_skill": base, "with_skill": wth},
        "delta_pp": delta_pp,
        "normalized_gain": gain,
        "per_task": per_task,
        "bootstrap_delta_ci95": bootstrap_delta(base["task_means"], wth["task_means"]) if both else None,
        "bootstrap_reps": REPS,
        "bootstrap_unit": "tasks",
    }
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print("| task | baseline | with-skill | delta pp |")
    print("| --- | --- | --- | --- |")
    for row in per_task:
        def fmt(v):
            return "-" if v is None else str(v)
        print("| " + row["task"] + " | " + fmt(row["baseline_pass_rate"]) + " | " + fmt(row["with_skill_pass_rate"]) + " | " + fmt(row["delta_pp"]) + " |")
    print("baseline micro=" + str(base["micro_pass_rate"]) + " macro=" + str(base["macro_pass_rate"]) + " sem=" + str(base["sem"]) + " wilson95=" + str(base["wilson95"]) + " pass@1=" + str(base["pass_at_1"]) + " n=" + str(base["n"]) + " artifact=" + str(base["artifact_pass_rate"]) + " triggered=" + str(base["triggered_rate"]) + " e2e=" + str(base["end_to_end_rate"]))
    print("with-skill micro=" + str(wth["micro_pass_rate"]) + " macro=" + str(wth["macro_pass_rate"]) + " sem=" + str(wth["sem"]) + " wilson95=" + str(wth["wilson95"]) + " pass@1=" + str(wth["pass_at_1"]) + " n=" + str(wth["n"]) + " artifact=" + str(wth["artifact_pass_rate"]) + " triggered=" + str(wth["triggered_rate"]) + " e2e=" + str(wth["end_to_end_rate"]))
    print("delta_pp=" + str(delta_pp) + " normalized_gain=" + str(gain) + " bootstrap95=" + str(summary["bootstrap_delta_ci95"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
