#!/usr/bin/env python3
"""Intervals for each arm's coverage and RMSE. ADDED AFTER THE SCORES WERE SEEN: not in the sealed analysis plan.

  python3 posthoc_intervals.py            writes results/posthoc_intervals.csv and prints it

Written by the control session (Claude Fable 5.2) on 30/11/2026, four days after the scores were opened, because both
readers of the final blind review noted that the documents interpret coverage with no measure of its uncertainty.
It is a declared deviation from the sealed plan (`report/error_analysis.md`, E48). It decides no prediction and
changes no verdict: the verdicts are those of `analysis.py`, by the rules sealed on 24/11.

Method: the scheme the sealed plan uses for the paired comparisons, applied to one arm at a time. The 77 simulation
settings are resampled whole, with 10,000 replicates and the seed 20261116; the interval is the 2.5th to the 97.5th
percentile. Coverage is the share of datasets whose 95% interval holds the true SATT; RMSE is the root of the mean
squared error in outcome-SD units. "A (mean of the three runs)" is, in every replicate, the mean of the three runs'
values, as in `results/arm_summary.csv`; the three runs share the resampled settings.

Input: `scores/<arm>/datasets.csv`, the per-dataset files written by `score.py` (their errors and coverage flags were
recomputed from the answers and the truth by `recompute_from_answers.py`).

What the intervals mean: the variation expected over other draws of settings and datasets for the same frozen
pipeline. They say nothing about how another run of the same arm would come out.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
A_RUNS = ["A1", "A2", "A3"]
ARMS = A_RUNS + ["B", "C", "C-all", "R-BART", "R-BART-plain", "R-OLS"]
REPS, SEED = 10_000, 20261116


def per_setting(settings, values) -> tuple[np.ndarray, np.ndarray]:
    """Sum and count of the values in each setting, the settings ordered as integers."""
    names = sorted(set(settings), key=int)
    pos = {s: i for i, s in enumerate(names)}
    sums, counts = np.zeros(len(names)), np.zeros(len(names))
    for s, v in zip(settings, values):
        sums[pos[s]] += v
        counts[pos[s]] += 1
    return sums, counts


def replicates(sums: np.ndarray, counts: np.ndarray, idx: np.ndarray) -> tuple[float, np.ndarray]:
    """The mean over all datasets, and the same mean in every bootstrap replicate."""
    return float(sums.sum() / counts.sum()), sums[idx].sum(axis=1) / counts[idx].sum(axis=1)


def interval(point: float, boot: np.ndarray) -> dict:
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return {"value": point, "ci_low": float(lo), "ci_high": float(hi)}


def read_arm(scores: Path, arm: str) -> tuple[list, list, list]:
    with (scores / arm / "datasets.csv").open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    if any(r["answered"] != "True" for r in rows):
        raise SystemExit(f"{arm}: a dataset has no valid answer; this script assumes every dataset is answered")
    return [r["setting"] for r in rows], [r["covered"] == "True" for r in rows], [float(r["error"]) ** 2 for r in rows]


def compute(scores: Path) -> list[dict]:
    out, runs = [], {}
    idx = None
    for arm in ARMS:
        settings, covered, sq = read_arm(scores, arm)
        cov_s, n = per_setting(settings, covered)
        sq_s, _ = per_setting(settings, sq)
        if idx is None:
            idx = np.random.default_rng(SEED).integers(0, len(n), size=(REPS, len(n)))
        c_point, c_boot = replicates(cov_s, n, idx)
        m_point, m_boot = replicates(sq_s, n, idx)
        runs[arm] = (c_point, c_boot, np.sqrt(m_point), np.sqrt(m_boot))
        row = {"arm": arm, "n_datasets": int(n.sum()), "n_settings": len(n)}
        out.append((arm, row, interval(c_point, c_boot), interval(float(np.sqrt(m_point)), np.sqrt(m_boot))))
    a = [runs[r] for r in A_RUNS]
    a_row = ("A (mean of the three runs)", {"arm": "A (mean of the three runs)", "n_datasets": out[0][1]["n_datasets"],
                                             "n_settings": out[0][1]["n_settings"]},
             interval(float(np.mean([r[0] for r in a])), np.mean([r[1] for r in a], axis=0)),
             interval(float(np.mean([r[2] for r in a])), np.mean([r[3] for r in a], axis=0)))
    out.insert(len(A_RUNS), a_row)
    return [{**row, "coverage": c["value"], "coverage_ci_low": c["ci_low"], "coverage_ci_high": c["ci_high"],
             "rmse": m["value"], "rmse_ci_low": m["ci_low"], "rmse_ci_high": m["ci_high"]} for _, row, c, m in out]


def main():
    rows = compute(HERE / "scores")
    target = HERE / "results" / "posthoc_intervals.csv"
    with target.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{'arm':27s} {'coverage':>8s} {'95% interval':>17s}   {'RMSE':>6s} {'95% interval':>17s}")
    for r in rows:
        print(f"{r['arm']:27s} {r['coverage']:8.1%} {r['coverage_ci_low']:7.1%} to {r['coverage_ci_high']:6.1%}   "
              f"{r['rmse']:6.4f} {r['rmse_ci_low']:7.4f} to {r['rmse_ci_high']:6.4f}")
    print(f"written {target.relative_to(HERE)} ({len(rows)} rows; {REPS} replicates over {rows[0]['n_settings']} settings)")


if __name__ == "__main__":
    sys.exit(main())
