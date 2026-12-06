"""Task 6 (spec decision 12): coverage, bias, RMSE and CI width per plant cell and for the placebo; PASS/FAIL.

Fail if coverage < 0.90 in any row, or bias = |mean over files of (estimate - truth) / SD| > 0.10 in any row.
SD = SD(y(0)) for the plant, SD(y) of the controls for the placebo.
Output: results/06_gate.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COV_MIN, BIAS_MAX = 0.90, 0.10

plant = pd.read_csv(ROOT / "results/04_plant_runs.csv")
placebo = pd.read_csv(ROOT / "results/05_placebo.csv")
print(f"plant rows read: {len(plant)}; placebo rows read: {len(placebo)}")


def summarise(df, sd_col):
    err = (df.estimate - df.truth) / df[sd_col]
    covered = (df.ci_low <= df.truth) & (df.truth <= df.ci_high)
    return pd.Series(dict(
        n_files=len(df), coverage=covered.mean(), coverage_se=np.sqrt(covered.mean() * (1 - covered.mean()) / len(df)),
        bias_sd=abs(err.mean()), rmse_sd=np.sqrt((err**2).mean()), mean_ci_width_sd=((df.ci_high - df.ci_low) / df[sd_col]).mean(),
        mean_se_over_sd_err=(df.se.mean() / (df.estimate - df.truth).std()),
        mean_ite_t_minus_est_sd=((df.mean_ite_treated - df.estimate) / df[sd_col]).mean(),
        files_with_clip=int((df.n_clip > 0).sum()),
    ))


rows = [dict(check="plant", shape=sh, size=s, **summarise(g, "sd_y0")) for (sh, s), g in plant.groupby(["shape", "size"], sort=False)]
rows.append(dict(check="placebo", shape="none", size=0.0, **summarise(placebo, "sd_y")))
gate = pd.DataFrame(rows)
gate["pass"] = (gate.coverage >= COV_MIN) & (gate.bias_sd <= BIAS_MAX)
gate.to_csv(ROOT / "results/06_gate.csv", index=False)
pd.set_option("display.width", 200)
print(gate.round(3).to_string(index=False))
print("GATE:", "PASS" if gate["pass"].all() else "FAIL")
