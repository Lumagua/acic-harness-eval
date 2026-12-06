"""Compare this build's dev real estimates with the independent implementation (`gpt-6.1-terra`, Amendment 2).

Inputs: results/dev_real_estimates.csv (mine, src/05b_dev_real.py) and codex/terra/out/dev_estimates.csv (Terra's).
Outputs: results/terra_compare.csv (per file) and results/terra_compare_summary.txt (three checks, thresholds fixed by
Ludovico before this comparison: per file |Δ| > 1.5 × my SE; |mean Δ/my SE| > 0.25; median Terra SE / my SE outside
[0.95, 1.05]).
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
mine = pd.read_csv(ROOT / "results/dev_real_estimates.csv")
terra = pd.read_csv(ROOT / "codex/terra/out/dev_estimates.csv")
print(f"mine: {len(mine)} rows; terra: {len(terra)} rows")
m = mine.merge(terra, on="dataset_id", how="outer", suffixes=("_mine", "_terra"), indicator=True)
print(f"after outer merge on dataset_id: {len(m)} rows; both: {int((m._merge == 'both').sum())}")
if not (m._merge == "both").all() or len(m) != 77:
    sys.exit("STOP: the two files do not cover the same 77 dataset_ids")

out = pd.DataFrame(dict(
    dataset_id=m.dataset_id, satt_mine=m.satt_mine, satt_terra=m.satt_terra, se_mine=m.se_mine, se_terra=m.se_terra,
    n_clipped_mine=m.n_clipped_mine, n_clipped_terra=m.n_clipped_terra))
out["delta"] = out.satt_terra - out.satt_mine
out["delta_over_se"] = out.delta / out.se_mine
out["se_ratio"] = out.se_terra / out.se_mine
out["flag_file"] = out.delta.abs() > 1.5 * out.se_mine
out = out.sort_values("dataset_id")
out.to_csv(ROOT / "results/terra_compare.csv", index=False)

n_flag = int(out.flag_file.sum())
mean_z = float(out.delta_over_se.mean())
med_ratio = float(out.se_ratio.median())
n_identical = int(((out.satt_mine == out.satt_terra) & (out.se_mine == out.se_terra)).sum())
lines = [
    "Comparison with gpt-6.1-terra on the 77 dev files (src/05c_terra_compare.py)",
    f"files with identical estimate and SE (bit for bit): {n_identical} of 77",
    f"max |delta|: {out.delta.abs().max():.3g}; max |delta/SE|: {out.delta_over_se.abs().max():.3g}",
    f"1. per file, |delta| > 1.5 x my SE: {n_flag} files -> {'TO EXPLAIN' if n_flag else 'none to explain'}"
    + (": " + ", ".join(out.dataset_id[out.flag_file]) if n_flag else ""),
    f"2. mean of delta/my SE = {mean_z:.4f} (threshold |.| > 0.25) -> {'TO EXPLAIN' if abs(mean_z) > 0.25 else 'ok'}",
    f"3. median Terra SE / my SE = {med_ratio:.4f} (threshold outside [0.95, 1.05]) -> "
    f"{'TO EXPLAIN' if not 0.95 <= med_ratio <= 1.05 else 'ok'}",
    f"n_clipped equal in {int((out.n_clipped_mine == out.n_clipped_terra).sum())} of 77 files",
]
(ROOT / "results/terra_compare_summary.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
