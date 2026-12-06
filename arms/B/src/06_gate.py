"""Task 6 (D12): coverage, bias, RMSE and mean CI width per plant cell and for the placebo, and PASS/FAIL against the
falsifier fixed in plan.md. Writes results/06_gate.csv. Exit code 2 on FAIL (D13: stop before the measurement files).

Falsifier: FAIL if coverage < 0.90 in any of the 8 plant cells or in the placebo, or if |mean (θ̂ − SATT)/SD(y(0))|
> 0.1 in any plant cell. RMSE is reported but not binding. The placebo bias is reported, not binding (plan.md, choice 12).
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "06_gate.csv"
MIN_COVERAGE, MAX_BIAS = 0.90, 0.10


def summarise(g, label, shape, size, bias_binding):
    cov = g["covered"].mean()
    n = len(g)
    bias = g["err_std"].mean()
    sd_scale = g["sd_y0"] if "sd_y0" in g else g["sd_y"]
    row = dict(
        cell=label, shape=shape, size=size, n_files=n, coverage=cov, coverage_mcse=np.sqrt(cov * (1 - cov) / n),
        bias_std=bias, bias_mcse=g["err_std"].std() / np.sqrt(n), abs_bias_std=abs(bias),
        rmse_std=np.sqrt((g["err_std"] ** 2).mean()), mean_ci_width_std=((g["ci_high"] - g["ci_low"]) / sd_scale).mean(),
        mean_se_over_sd_err=(g["se"] / sd_scale).mean() / g["err_std"].std(),
        mean_truth=g["truth"].mean(), files_with_clipping=int((g["n_clipped"] > 0).sum()),
        coverage_pass=bool(cov >= MIN_COVERAGE), bias_pass=bool(abs(bias) <= MAX_BIAS) if bias_binding else None,
    )
    if "ite_rmse_std" in g:
        row["ite_rmse_std"] = g["ite_rmse_std"].mean()
    return row


def main():
    plant = pd.read_csv(ROOT / "results" / "04_plant_runs.csv")
    placebo = pd.read_csv(ROOT / "results" / "05_placebo.csv")
    print(f"plant rows read: {len(plant)}; placebo rows read: {len(placebo)}")
    rows = [summarise(g, f"{sh}_s{sz}", sh, sz, True) for (sh, sz), g in plant.groupby(["shape", "size"], sort=False)]
    rows.append(summarise(placebo, "placebo", "placebo", 0.0, False))
    res = pd.DataFrame(rows)
    ok = bool(res["coverage_pass"].all() and res["bias_pass"].dropna().all())
    res["gate"] = "PASS" if ok else "FAIL"
    res.to_csv(OUT, index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(res[["cell", "n_files", "coverage", "coverage_mcse", "bias_std", "bias_mcse", "rmse_std",
                   "mean_ci_width_std", "mean_se_over_sd_err", "coverage_pass", "bias_pass"]].round(4).to_string())
    print(f"GATE: {'PASS' if ok else 'FAIL'} -> {OUT.relative_to(ROOT)}")
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
