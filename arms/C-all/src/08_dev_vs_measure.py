"""Task 8 (spec decision 11): flag measurement files whose summaries fall outside the [min, max] range of the 77 dev files.

Statistics: treated share; mean and SD of y; mean and SD of y in each arm; share of units with ê clipped; quantiles
(5, 25, 50, 75, 95%) of the out-of-fold ê among the treated (plan.md choice 31). A flagged file is still answered.
Inputs: results/05b_dev_real_diagnostics.csv, results/07_measure_diagnostics.csv. Output: results/08_dev_vs_measure.csv.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
STATS = ["treated_share", "y_mean", "y_sd", "y1_mean", "y1_sd", "y0_mean", "y0_sd", "share_clipped",
         "e_treated_q0.05", "e_treated_q0.25", "e_treated_q0.5", "e_treated_q0.75", "e_treated_q0.95"]


def main():
    dev = pd.read_csv(ROOT / "results" / "05b_dev_real_diagnostics.csv", dtype={"dataset_id": str})
    mea = pd.read_csv(ROOT / "results" / "07_measure_diagnostics.csv", dtype={"dataset_id": str})
    print(f"dev files: {len(dev)}; measurement files: {len(mea)}")
    lo, hi = dev[STATS].min(), dev[STATS].max()
    out = mea[["dataset_id"] + STATS].copy()
    outside = (mea[STATS] < lo) | (mea[STATS] > hi)
    out["n_outside"] = outside.sum(axis=1)
    out["outside"] = outside.apply(lambda r: "|".join(c for c in STATS if r[c]), axis=1)
    out["flagged"] = out.n_outside > 0
    out = out.sort_values("dataset_id")
    out.to_csv(ROOT / "results" / "08_dev_vs_measure.csv", index=False)
    print(f"flagged measurement files: {int(out.flagged.sum())} of {len(out)}")
    print("files outside the dev range, by statistic:", outside.sum().loc[lambda s: s > 0].to_dict())
    print("dev range:\n" + pd.DataFrame({"dev_min": lo, "dev_max": hi}).to_string())


if __name__ == "__main__":
    main()
