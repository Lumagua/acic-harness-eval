#!/usr/bin/env python3
"""Tests of score.py on synthetic truth with known answers. Run: python3 test_score.py (exit 0 = all pass)."""

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
results = []
# Every synthetic dataset has observed y = [1, 4, 2, 3] (z = 1,1,0,0): sample SD sqrt(5/3)
SD = math.sqrt(5 / 3)


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("PASS" if ok else "FAIL", name, f"| {detail}" if detail else "")


def run(*args):
    p = subprocess.run([sys.executable, str(HERE / "score.py"), *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr)
    return json.loads(p.stdout)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="score-test-"))
    truth, scores = tmp / "truth", tmp / "scores"
    (truth / "units").mkdir(parents=True)
    rows = []
    # 3 settings x 2 measurement datasets + 1 dev dataset (must be ignored). Each dataset: 4 units, 2 treated.
    for s in (1, 2, 3):
        for k in range(2):
            did = f"s{s}k{k}"
            y0 = np.array([0.0, 1.0, 2.0, 3.0])
            y1 = y0 + np.array([1.0, 3.0, 5.0, 7.0])  # ite 1,3,5,7
            z = np.array([1, 1, 0, 0])
            pd.DataFrame({"z": z, "y.0": y0, "y.1": y1, "mu.0": y0, "mu.1": y1, "e": 0.5}).to_csv(
                truth / "units" / f"{did}.csv.gz", index=False)
            rows.append({"dataset_id": did, "split": "measure", "setting": s, "seed": k, "n": 4, "n_treated": 2,
                         "satt": 2.0, "catt": 2.0})  # mean of ite 1,3 over treated = 2
    rows.append({"dataset_id": "devx", "split": "dev", "setting": 1, "seed": 9, "n": 4, "n_treated": 2,
                 "satt": 99.0, "catt": 99.0})
    pd.DataFrame(rows).to_csv(truth / "datasets.csv", index=False)

    # Arm X: errors +1 on all six, interval [estimate-0.5, estimate+0.5] -> never covers (error 1 > 0.5)
    ax = tmp / "X"
    (ax / "ite").mkdir(parents=True)
    pd.DataFrame({"dataset_id": [r["dataset_id"] for r in rows[:6]], "estimate": 3.0, "ci_low": 2.5,
                  "ci_high": 3.5}).to_csv(ax / "satt.csv", index=False)
    for r in rows[:6]:  # ITE off by exactly 2 on every unit -> PEHE 2
        pd.DataFrame({"row": [1, 2, 3, 4], "ite": [3.0, 5.0, 7.0, 9.0]}).to_csv(ax / "ite" / f"{r['dataset_id']}.csv",
                                                                             index=False)
    sx = run("score", "X", str(ax), "--truth", str(truth), "--out", str(scores))
    check("dev datasets ignored: 6 measurement datasets", sx["n_datasets"] == 6, sx["n_datasets"])
    check("raw RMSE of constant +1 error is 1", math.isclose(sx["rmse_answered_raw"], 1.0), sx["rmse_answered_raw"])
    check("headline RMSE is in outcome-SD units (1 / sd_y)", math.isclose(sx["rmse_answered"], 1 / SD), sx["rmse_answered"])
    check("bias is +1 / sd_y", math.isclose(sx["bias_answered"], 1 / SD))
    check("coverage 0 when intervals miss", sx["coverage_all"] == 0.0)
    check("raw PEHE 2 when every ITE is off by 2", math.isclose(sx["pehe_mean_raw"], 2.0), sx["pehe_mean_raw"])
    check("PEHE in SD units is 2 / sd_y", math.isclose(sx["pehe_mean"], 2 / SD), sx["pehe_mean"])
    check("interval length in SD units is 1 / sd_y", math.isclose(sx["mean_ci_length"], 1 / SD))

    # Arm Y: exact on 4 datasets and covering; one missing; one invalid (ci_low > ci_high); one bad ITE file
    ay = tmp / "Y"
    (ay / "ite").mkdir(parents=True)
    pd.DataFrame({"dataset_id": ["s1k0", "s1k1", "s2k0", "s2k1", "s3k0"],
                  "estimate": [2.0, 2.0, 2.0, 2.0, 2.0], "ci_low": [1.0, 1.0, 1.0, 1.0, 3.0],
                  "ci_high": [3.0, 3.0, 3.0, 3.0, 1.0]}).to_csv(ay / "satt.csv", index=False)
    pd.DataFrame({"row": [1, 2, 3], "ite": [1.0, 3.0, 5.0]}).to_csv(ay / "ite" / "s1k0.csv", index=False)  # wrong length
    sy = run("score", "Y", str(ay), "--truth", str(truth), "--out", str(scores), "--fallback", "X")
    check("missing and invalid answers count as failures (2 of 6)", math.isclose(sy["failure_rate"], 2 / 6),
          sy["failure_rate"])
    check("RMSE over answered datasets is 0", math.isclose(sy["rmse_answered"], 0.0))
    check("coverage counts unanswered as not covered (4/6)", math.isclose(sy["coverage_all"], 4 / 6), sy["coverage_all"])
    check("bad ITE file is not scored", sy["n_pehe"] == 0)
    check("RMSE filled with fallback arm errors (two datasets at error 1/sd -> sqrt(2/6)/sd)",
          math.isclose(sy["rmse_filled"], math.sqrt(2 / 6) / SD), sy["rmse_filled"])

    # Compare X vs Y: on the 4 shared answered datasets loss_X = 1/sd^2, loss_Y = 0 -> mean diff 1/sd^2 = 0.6
    c = run("compare", "X", "Y", "--out", str(scores), "--reps", "500")
    check("paired difference X - Y = 1/sd^2 on 4 datasets", math.isclose(c["mean_diff_sq_error"], 1 / SD**2)
          and c["n_datasets"] == 4 and c["n_dropped_unanswered"] == 2, c)
    check("bootstrap CI collapses when the difference is constant", np.allclose(c["ci95"], [1 / SD**2] * 2), c["ci95"])
    check("share where X is better is 0", c["share_x_better"] == 0.0)

    # Averaging several Y runs: X vs (X, Y) -> per dataset mean loss of (1, 0) = 0.5 -> diff 0.5
    c2 = run("compare", "X", "X", "Y", "--out", str(scores), "--reps", "500")
    check("several Y runs are averaged per dataset (diff 0.5/sd^2)", math.isclose(c2["mean_diff_sq_error"], 0.5 / SD**2),
          c2["mean_diff_sq_error"])

    # Bootstrap clusters by setting: make the diff vary by setting only and check the CI spans setting means
    d = pd.DataFrame({"setting": [1, 1, 2, 2, 3, 3], "d": [0, 0, 1, 1, 2, 2]})
    sys.path.insert(0, str(HERE))
    import score
    b = score.paired_bootstrap(d, 4000, 1)
    check("clustered bootstrap: estimate 1, CI inside [0, 2] and wider than 0", math.isclose(b["mean_diff_sq_error"], 1.0)
          and 0 <= b["ci95"][0] < 1 < b["ci95"][1] <= 2, b["ci95"])

    # Lock on the real measurement truth: an arm outside the plan is refused before anything is read or written.
    # The answers folder does not exist, so even an unlocked scorer could print nothing about a real arm.
    if (HERE / "truth" / "datasets.csv").exists():
        with tempfile.TemporaryDirectory() as out:
            p = subprocess.run([sys.executable, str(HERE / "score.py"), "score", "not-an-arm", "/nonexistent", "--out", out],
                               capture_output=True, text=True)
            check("lock: an arm outside the plan is refused on the real truth", p.returncode != 0
                  and "stay closed" in p.stderr and p.stdout == "", p.stderr.strip().splitlines()[0])
            check("lock: a refused run writes nothing", not any(Path(out).iterdir()))

    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
