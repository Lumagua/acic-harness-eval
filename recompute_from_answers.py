#!/usr/bin/env python3
"""Recomputes the headline number, and each arm's RMSE, bias and coverage, from the arms' answer files and the truth.

  python3 recompute_from_answers.py

Written by the control session (Claude Fable 5.2) on 30/11/2026, after the scores were opened and after the final
blind review: both reviewers noted that the earlier recomputation (`recompute_headline.py`, check V41) starts from
`scores/<arm>/datasets.csv`, a file `score.py` wrote, so it could not see an estimate paired with the wrong truth.

This script does not import `score.py` and does not read its per-dataset files as input. It reads:
  - each arm's `answers/satt.csv` (in a clone: `arms/<arm>/answers/`; on the machine where the arms ran: the arm's own
    repository, and `answers/<arm>/` for the reference arms);
  - `truth/datasets.csv` (the true SATT of each dataset and its simulation setting);
  - the standard deviation of the observed outcome of each dataset: computed here from the files the agents received
    (`agent_data/measure/<id>.csv.gz`, column `y`) when that folder exists; otherwise read from `results/sd_y.csv`,
    and the output says which.
It joins answers and truth by dataset id, read as text, counts missing, extra and duplicate ids, and recomputes:
  - per arm: RMSE, bias, coverage of the 95% interval and mean interval length, in outcome-SD units;
  - the confirmatory comparison: per dataset, B's squared error minus the mean squared error of A1, A2 and A3; its mean;
    its 95% interval by resampling the 77 settings whole (10,000 replicates, seed 20261116: the scheme and the seed of
    the analysis plan, written again here).
Only then does it open what `score.py` stored (`scores/<arm>/summary.json`, `scores/<arm>/datasets.csv`,
`scores/compare_B_vs_A1+A2+A3.json`) and compares. It exits 1 on any difference above the tolerance.

What it does not check: the true SATT itself (check V1 did, against the per-unit truth), the error on individual
effects (it needs the per-unit truth, which is not in the repository) and the choice of the bootstrap scheme.
"""
import csv
import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ["A1", "A2", "A3", "B", "C", "C-all", "R-BART", "R-BART-plain", "R-OLS"]
TOL = 1e-9
REPS, SEED = 10_000, 20261116


def answers_file(arm: str) -> Path:
    for p in (ROOT / "arms" / arm / "answers" / "satt.csv", Path.home() / "acic-arms" / arm / "answers" / "satt.csv",
              ROOT / "answers" / arm / "satt.csv"):
        if p.exists():
            return p
    raise SystemExit(f"{arm}: no answers/satt.csv found")


def read_truth() -> dict:
    truth = {}
    with (ROOT / "truth" / "datasets.csv").open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r["split"] != "measure":
                continue
            if r["dataset_id"] in truth:
                raise SystemExit(f"truth: duplicate id {r['dataset_id']}")
            truth[r["dataset_id"]] = (r["setting"], float(r["satt"]))
    return truth


def sd_of_outcome(ids) -> tuple[dict, str]:
    folder = ROOT / "agent_data" / "measure"
    if folder.is_dir():
        out = {}
        for d in ids:
            with gzip.open(folder / f"{d}.csv.gz", "rt", newline="") as fh:
                y = np.array([float(r["y"]) for r in csv.DictReader(fh)])
            out[d] = float(np.std(y, ddof=1))
        return out, "computed from the column y of agent_data/measure/<id>.csv.gz"
    with (ROOT / "results" / "sd_y.csv").open(newline="") as fh:
        return {r["dataset_id"]: float(r["sd_y"]) for r in csv.DictReader(fh)}, "read from results/sd_y.csv (agent_data/ is not here)"


def read_answers(arm: str, truth: dict) -> tuple[dict, dict]:
    rows, dup = {}, 0
    with answers_file(arm).open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r["dataset_id"] in rows:
                dup += 1
                continue
            rows[r["dataset_id"]] = (float(r["estimate"]), float(r["ci_low"]), float(r["ci_high"]))
    counts = {"rows": len(rows) + dup, "duplicates": dup, "not_in_truth": len(set(rows) - set(truth)),
              "missing": len(set(truth) - set(rows)),
              "not_finite": sum(not all(map(math.isfinite, v)) for v in rows.values())}
    return rows, counts


def bootstrap(settings: list, d: np.ndarray) -> tuple[float, float, float]:
    """Mean of d and its 95% interval, resampling whole settings; settings are ordered as integers."""
    names = sorted(set(settings), key=int)
    pos = {s: i for i, s in enumerate(names)}
    sums, counts = np.zeros(len(names)), np.zeros(len(names))
    for s, v in zip(settings, d):
        sums[pos[s]] += v
        counts[pos[s]] += 1
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(names), size=(REPS, len(names)))
    boot = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return float(sums.sum() / counts.sum()), float(lo), float(hi)


def main():
    truth = read_truth()
    ids = sorted(truth)
    if len(ids) != 231:
        raise SystemExit(f"truth: {len(ids)} measurement datasets, expected 231")
    sd, sd_source = sd_of_outcome(ids)
    print(f"231 measurement datasets in truth/datasets.csv, {len(set(s for s, _ in truth.values()))} settings")
    print(f"SD of the observed outcome: {sd_source}")
    problems, err = [], {}

    def compare(label, mine, stored):
        diff = abs(mine - stored)
        if not diff <= TOL:
            problems.append(f"{label}: here {mine!r}, stored {stored!r}")
        return diff

    print(f"\n{'arm':13s} {'rows':>4s} {'dup':>3s} {'extra':>5s} {'miss':>4s}  {'RMSE':>9s} {'bias':>9s} {'coverage':>8s} "
          f"{'length':>8s}  largest difference from score.py")
    for arm in ARMS:
        ans, c = read_answers(arm, truth)
        if c["duplicates"] or c["not_in_truth"] or c["missing"] or c["not_finite"]:
            problems.append(f"{arm}: ids do not match the truth one to one: {c}")
            continue
        e = np.array([(ans[d][0] - truth[d][1]) / sd[d] for d in ids])
        cov = np.array([ans[d][1] <= truth[d][1] <= ans[d][2] for d in ids])
        length = np.array([(ans[d][2] - ans[d][1]) / sd[d] for d in ids])
        err[arm] = e
        mine = {"rmse_answered": float(np.sqrt(np.mean(e ** 2))), "bias_answered": float(e.mean()),
                "coverage_all": float(cov.mean()), "mean_ci_length": float(length.mean())}
        stored = json.loads((ROOT / "scores" / arm / "summary.json").read_text())
        worst = max(compare(f"{arm} {k}", v, stored[k]) for k, v in mine.items())
        with (ROOT / "scores" / arm / "datasets.csv").open(newline="") as fh:
            per = {r["dataset_id"]: r for r in csv.DictReader(fh)}
        worst = max(worst, max(compare(f"{arm} error of {d}", e[i], float(per[d]["error"])) for i, d in enumerate(ids)))
        if any((per[d]["covered"] == "True") != bool(cov[i]) for i, d in enumerate(ids)):
            problems.append(f"{arm}: a dataset is covered here and not in scores/, or the reverse")
        print(f"{arm:13s} {c['rows']:4d} {c['duplicates']:3d} {c['not_in_truth']:5d} {c['missing']:4d}  "
              f"{mine['rmse_answered']:9.6f} {mine['bias_answered']:9.6f} {mine['coverage_all']:8.4f} "
              f"{mine['mean_ci_length']:8.4f}  {worst:.1e}")

    if all(a in err for a in ("B", "A1", "A2", "A3")):
        d = err["B"] ** 2 - np.mean([err["A1"] ** 2, err["A2"] ** 2, err["A3"] ** 2], axis=0)
        mean, lo, hi = bootstrap([truth[i][0] for i in ids], d)
        share = float((d < 0).mean())
        stored = json.loads((ROOT / "scores" / "compare_B_vs_A1+A2+A3.json").read_text())
        worst = max(compare("headline mean difference", mean, stored["mean_diff_sq_error"]),
                    compare("headline interval, lower end", lo, stored["ci95"][0]),
                    compare("headline interval, upper end", hi, stored["ci95"][1]),
                    compare("share of datasets where B is better", share, stored["share_x_better"]))
        print(f"\nConfirmatory comparison, B minus the mean of A1, A2, A3 (squared error, per dataset):\n"
              f"  mean {mean:.12g}; 95% interval {lo:.12g} to {hi:.12g}; B better in {share:.1%} of the datasets\n"
              f"  largest difference from scores/compare_B_vs_A1+A2+A3.json: {worst:.1e}")
    if problems:
        print("\nDISAGREEMENT:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print(f"\nEvery number agrees with what score.py stored, within {TOL:g}.")


if __name__ == "__main__":
    main()
