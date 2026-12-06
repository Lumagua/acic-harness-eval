#!/usr/bin/env python3
# Written by Codex (gpt-6.1-terra) at Ludovico's request on 30/11/2026, after the scores were opened.
# This checks the calculation from per-dataset values to the headline, not estimate-truth matching.
# (The first line said "written by Codex without an agent"; corrected by the control session the same day.)
import csv
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
ARMS = ("B", "A1", "A2", "A3")
TOLERANCE = 1e-9


def read_errors(arm):
    errors = {}
    with (ROOT / "scores" / arm / "datasets.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            dataset_id = row["dataset_id"]
            if not dataset_id or dataset_id in errors:
                raise ValueError(f"{arm}: empty or duplicate dataset_id {dataset_id!r}")
            error = (float(row["estimate"]) - float(row["satt"])) / float(row["sd_y"])
            if not math.isfinite(error):
                raise ValueError(f"{arm}: non-finite error for {dataset_id}")
            errors[dataset_id] = error
    if len(errors) != 231:
        raise ValueError(f"{arm}: expected 231 datasets, found {len(errors)}")
    return errors


def main():
    errors = {arm: read_errors(arm) for arm in ARMS}
    ids = set(errors["B"])
    for arm in ARMS[1:]:
        if set(errors[arm]) != ids:
            raise ValueError(f"{arm}: dataset IDs do not match B")
    ids = sorted(ids)
    rmse = {arm: math.sqrt(math.fsum(errors[arm][i] ** 2 for i in ids) / len(ids))
            for arm in ARMS}
    mean_diff = math.fsum(
        errors["B"][i] ** 2 - math.fsum(errors[arm][i] ** 2 for arm in ARMS[1:]) / 3
        for i in ids
    ) / len(ids)
    with (ROOT / "scores" / "compare_B_vs_A1+A2+A3.json").open() as file:
        comparison = json.load(file)
    with (ROOT / "scores" / "B" / "summary.json").open() as file:
        summary = json.load(file)
    expected_a = comparison["y_runs_rmse"]
    if len(expected_a) != 3:
        raise ValueError("Expected three y_runs_rmse values")
    checks = [("mean_diff_sq_error", mean_diff, comparison["mean_diff_sq_error"]),
              ("RMSE B", rmse["B"], summary["rmse_answered"])]
    checks.extend((f"RMSE {arm}", rmse[arm], expected)
                  for arm, expected in zip(ARMS[1:], expected_a))
    passed = True
    for name, actual, expected in checks:
        difference = abs(actual - expected)
        ok = math.isfinite(difference) and difference < TOLERANCE
        print(f"{name}: computed={actual:.17g} expected={expected:.17g} "
              f"difference={difference:.3g} {'OK' if ok else 'FAIL'}")
        passed &= ok
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
