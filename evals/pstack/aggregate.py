#!/usr/bin/env python3
"""Aggregate pstack eval results: artifact / triggered / e2e rates with CI.

Primary metric: artifact pass rate (deterministic grader), intention-to-
treat over assigned trials. Triggered rate and end-to-end rate reported
alongside. Convergence rule (repo README): stop when iteration-to-
iteration change is < 1 percentage point after at least 2 iterations.
"""
import argparse
import json
import math
import sys
from pathlib import Path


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


def _bin(row, field):
    v = row.get(field)
    return None if v is None else bool(v)


def summarize(rows):
    def rate(field, arm_rows):
        vals = [_bin(r, field) for r in arm_rows]
        vals = [v for v in vals if v is not None]
        k = sum(1 for v in vals if v)
        return k, len(vals), (k / len(vals) if vals else 0.0)

    out = {}
    by_skill = {}
    for r in rows:
        by_skill.setdefault(r.get("skill", "?"), []).append(r)

    for arm in ("with_skill", "without_skill"):
        arows = [r for r in rows if r.get("arm") == arm]
        ak, an, arate = rate("artifact_pass", arows)
        tk, tn, trate = rate("triggered", arows)
        ek, en, erate = rate("end_to_end_pass", arows)
        out[arm] = {
            "n": an,
            "artifact": {"k": ak, "n": an, "rate": round(arate, 4), "wilson95": wilson(ak, an)},
            "triggered": {"k": tk, "n": tn, "rate": round(trate, 4), "wilson95": wilson(tk, tn)},
            "end_to_end": {"k": ek, "n": en, "rate": round(erate, 4), "wilson95": wilson(ek, en)},
            "mean_pass_rate_checks": round(mean([float(r.get("pass_rate", 0.0)) for r in arows]), 4),
            "sem_checks": round(sem([float(r.get("pass_rate", 0.0)) for r in arows]), 4),
            "mean_time_s": round(mean([float(r.get("time_s", 0.0)) for r in arows]), 2),
            "trigger_fails": sum(1 for r in arows if r.get("trigger_fail")),
        }
    w = out.get("with_skill", {})
    b = out.get("without_skill", {})
    out["delta_pp"] = {
        "artifact": round(100.0 * (w.get("artifact", {}).get("rate", 0.0) - b.get("artifact", {}).get("rate", 0.0)), 2),
        "end_to_end": round(100.0 * (w.get("end_to_end", {}).get("rate", 0.0) - b.get("end_to_end", {}).get("rate", 0.0)), 2),
    }
    out["per_skill"] = {}
    for sname, srows in sorted(by_skill.items()):
        entry = {}
        for arm in ("with_skill", "without_skill"):
            arows = [r for r in srows if r.get("arm") == arm]
            ak, an, arate = rate("artifact_pass", arows)
            entry[arm] = {"n": an, "artifact_k": ak, "artifact_rate": round(arate, 4),
                          "trigger_k": sum(1 for r in arows if r.get("triggered")),
                          "trigger_fails": sum(1 for r in arows if r.get("trigger_fail"))}
        out["per_skill"][sname] = entry
    out["total_rows"] = len(rows)
    return out


def convergence(prev_summary, cur_summary):
    """Repo rule: <1pp change between consecutive iterations, x2 in a row."""
    if not prev_summary or not cur_summary:
        return {"delta_pp": None, "converged": False, "reason": "need >= 2 iterations"}
    pa = prev_summary.get("with_skill", {}).get("artifact", {}).get("rate", 0.0)
    ca = cur_summary.get("with_skill", {}).get("artifact", {}).get("rate", 0.0)
    d = abs(round(100.0 * (ca - pa), 2))
    return {"delta_pp": d, "converged": d < 1.0, "reason": f"|with_skill artifact {ca} - {pa}| = {d}pp"}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Aggregate pstack eval results")
    ap.add_argument("--results", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prev", default=None, help="previous summary.json for convergence check")
    args = ap.parse_args(argv)
    rows = load_rows(args.results)
    summary = summarize(rows)
    if args.prev:
        summary["convergence_vs_prev"] = convergence(
            json.loads(Path(args.prev).read_text(encoding="utf-8")), summary)
    Path(args.out).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    w = summary["with_skill"]["artifact"]
    b = summary["without_skill"]["artifact"]
    print(f"with_skill artifact {w['k']}/{w['n']} = {w['rate']:.1%} | "
          f"baseline {b['k']}/{b['n']} = {b['rate']:.1%} | delta {summary['delta_pp']['artifact']:+.2f}pp")
    if "convergence_vs_prev" in summary:
        c = summary["convergence_vs_prev"]
        print(f"convergence vs prev: delta={c['delta_pp']}pp converged={c['converged']} ({c['reason']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
