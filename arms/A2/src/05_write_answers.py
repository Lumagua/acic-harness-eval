"""Assemble the answer files and validate them against TASK.md.
SATT and interval: results/measure_satt_compare.csv (src/04_dr_adjust.R, final = DR estimate, wider interval).
ITEs: data/derived/fits/measure/<id>_ite.csv (src/03_fit_datasets.R), column `ite`.
Writes answers/satt.csv, answers/ite/<dataset_id>.csv, results/measure_satt.csv (BART fit diagnostics)."""
import glob
from pathlib import Path

import numpy as np
import pandas as pd

ids = sorted(Path(f).name.removesuffix(".csv.gz") for f in glob.glob("data/raw/measure/*.csv.gz"))
fits = Path("data/derived/fits/measure")
Path("answers/ite").mkdir(parents=True, exist_ok=True)

satt, missing = [], []
for i in ids:
    s, t = fits / f"{i}_satt.csv", fits / f"{i}_ite.csv"
    if not (s.exists() and t.exists()):
        missing.append(i)
        continue
    satt.append(pd.read_csv(s))
    ite = pd.read_csv(t)
    assert len(ite) == 4802 and (ite.row.values == np.arange(1, 4803)).all() and np.isfinite(ite.ite).all(), i
    ite[["row", "ite"]].to_csv(f"answers/ite/{i}.csv", index=False)
print(f"measurement datasets: {len(ids)}; fitted: {len(satt)}; missing fits: {len(missing)} {missing[:5]}")

full = pd.concat(satt, ignore_index=True)
full.to_csv("results/measure_satt.csv", index=False)
cmp = pd.read_csv("results/measure_satt_compare.csv")
assert sorted(cmp.dataset_id) == ids, "compare table does not cover every measurement dataset"
ans = cmp[["dataset_id", "estimate", "ci_low", "ci_high"]].sort_values("dataset_id")
ok = np.isfinite(ans[["estimate", "ci_low", "ci_high"]]).all(axis=1) & (ans.ci_low <= ans.ci_high)
assert ok.all(), ans[~ok]
assert (ans.ci_low <= ans.estimate).all() and (ans.estimate <= ans.ci_high).all()
ans.to_csv("answers/satt.csv", index=False)
print(f"answers/satt.csv: {len(ans)} rows, all finite with ci_low <= ci_high; "
      f"answers/ite: {len(list(Path('answers/ite').glob('*.csv')))} files of 4802 rows")
print(cmp[["estimate", "ci_low", "ci_high", "bart_est", "naive"]].describe().round(3))
print("mean CI width:", round((ans.ci_high - ans.ci_low).mean(), 3),
      "| mean |DR - BART|:", round((cmp.dr_est - cmp.bart_est).abs().mean(), 4),
      "| datasets with capped control ps:", int((cmp.n_ps_capped > 0).sum()))
