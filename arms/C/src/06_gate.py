"""Task 6: the gate (spec decision 12, Amendment 1). Pooled over the 3 draws x 77 files of each cell (231 runs):
coverage, bias = mean of (θ̂ − SATT)/SD(y(0)), RMSE of the same, mean CI width / SD(y(0)); PASS/FAIL.
Fail if coverage < 0.90 in any plant cell or the placebo, or |bias| > 0.1 in any plant cell.
Output: results/06_gate.csv (one row per cell + placebo + an overall row).
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COV_MIN, BIAS_MAX = 0.90, 0.10

plant = pd.read_csv(ROOT / "results/04_plant_runs.csv")
placebo = pd.read_csv(ROOT / "results/05_placebo.csv")
print(f"plant runs: {len(plant)}; placebo runs: {len(placebo)}")
assert len(plant) == 1848 and len(placebo) == 231
both = pd.concat([plant.assign(kind="plant"), placebo.assign(kind="placebo", shape="placebo", size=np.nan)])
both["width_std"] = (both.ci_high - both.ci_low) / both.sd_y0

rows = []
order = [f"{s}_{z}" for s in ["constant", "linear", "threshold", "propensity"] for z in [0.25, 1.0]] + ["placebo"]
for cell in order:
    d = both[both.cell == cell]
    cov = d.covered.mean()
    bias = d.err_std.mean()
    fail_cov = cov < COV_MIN
    fail_bias = cell != "placebo" and abs(bias) > BIAS_MAX  # the bias threshold binds the plant cells only
    rows.append(dict(cell=cell, n_runs=len(d), n_files=d.dataset_id.nunique(), coverage=cov,
                     coverage_mc_se=np.sqrt(cov * (1 - cov) / len(d)), bias_std=bias,
                     bias_mc_se=d.err_std.std() / np.sqrt(len(d)), rmse_std=np.sqrt((d.err_std**2).mean()),
                     mean_ci_width_std=d.width_std.mean(), n_limited_overlap=int(d.limited_overlap.sum()),
                     result="FAIL" if (fail_cov or fail_bias) else "PASS",
                     reason=";".join(r for r, f in [("coverage<0.90", fail_cov), ("|bias|>0.1", fail_bias)] if f)))
gate = pd.DataFrame(rows)
overall = "PASS" if (gate.result == "PASS").all() else "FAIL"
gate = pd.concat([gate, pd.DataFrame([dict(cell="OVERALL", n_runs=len(both), result=overall)])])
gate.to_csv(ROOT / "results/06_gate.csv", index=False)
print(gate.drop(columns=["n_files"]).round(4).to_string(index=False))
print(f"GATE: {overall}")
