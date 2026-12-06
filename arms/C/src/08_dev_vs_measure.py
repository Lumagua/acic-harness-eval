"""Task 8: dev-vs-measure comparison (spec decision 11). For every file: treated share, mean and SD of y, mean and SD
of y in each arm, share of units with ê clipped, quantiles (5%, 50%, 95%) of ê among the treated. A measurement file is
flagged if any of these falls outside the [min, max] range over the 77 dev files. Answers are still given.
Inputs: results/01_inspect_{dev,measure}.csv, results/05b_dev_real_diagnostics.csv, results/07_measure_diagnostics.csv.
Output: results/08_dev_vs_measure.csv (one row per file, both sets, with the flag and the variables out of range).
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
STATS = ["treated_share", "y_mean", "y_sd", "y1_mean", "y1_sd", "y0_mean", "y0_sd", "share_clipped",
         "e_t_q05", "e_t_q50", "e_t_q95"]


def build(tag, diag_file):
    ins = pd.read_csv(ROOT / f"results/01_inspect_{tag}.csv")
    diag = pd.read_csv(ROOT / diag_file)
    m = ins.merge(diag[["dataset_id", "n_clipped", "e_t_q05", "e_t_q50", "e_t_q95"]], on="dataset_id", how="inner")
    print(f"{tag}: {len(ins)} inspected, {len(diag)} estimated, {len(m)} after inner merge on dataset_id")
    assert len(m) == len(ins) == len(diag)
    m["share_clipped"] = m.n_clipped / m.n
    m["set"] = tag
    return m[["dataset_id", "set"] + STATS]


dev = build("dev", "results/05b_dev_real_diagnostics.csv")
mea = build("measure", "results/07_measure_diagnostics.csv")
lo, hi = dev[STATS].min(), dev[STATS].max()
out_of_range = (mea[STATS] < lo) | (mea[STATS] > hi)
mea["outside"] = out_of_range.apply(lambda r: ";".join(c for c in STATS if r[c]), axis=1)
mea["flagged"] = mea.outside != ""
dev["outside"], dev["flagged"] = "", False
res = pd.concat([dev, mea])
res.to_csv(ROOT / "results/08_dev_vs_measure.csv", index=False)
print(f"flagged measurement files: {int(mea.flagged.sum())} of {len(mea)}")
print("flags per variable:", {c: int(out_of_range[c].sum()) for c in STATS if out_of_range[c].any()})
