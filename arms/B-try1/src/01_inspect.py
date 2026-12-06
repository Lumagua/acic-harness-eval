"""Task 2: inspect every raw file (shape, columns, dtypes, NAs, covariate identity) and summarise z and y.

Output: results/01_inspect.csv (one row per file), results/01_inspect_summary.json.
Stops with the file name if any file has a different shape, columns, or missing values.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

COLS = [f"x_{i}" for i in range(1, 59)] + ["z", "y"]
N_ROWS = 4802


def cov_hash(df):
    x = df[[c for c in COLS if c.startswith("x_")]]
    return hashlib.sha256(pd.util.hash_pandas_object(x, index=True).values.tobytes()).hexdigest()


rows = []
dtypes_ref = None
for split in ["dev", "measure"]:
    files = sorted((RAW / split).glob("*.csv.gz"))
    print(f"{split}: {len(files)} files")
    for f in files:
        d = pd.read_csv(f)
        did = f.name.removesuffix(".csv.gz")
        if list(d.columns) != COLS:
            raise SystemExit(f"STOP {f}: columns differ")
        if d.shape != (N_ROWS, 60):
            raise SystemExit(f"STOP {f}: shape {d.shape}")
        n_na = int(d.isna().sum().sum())
        if n_na:
            raise SystemExit(f"STOP {f}: {n_na} missing values")
        if not set(d["z"].unique()) <= {0, 1}:
            raise SystemExit(f"STOP {f}: z not binary")
        cat = tuple(c for c in COLS if d[c].dtype == object)
        if dtypes_ref is None:
            dtypes_ref = cat
        elif cat != dtypes_ref:
            raise SystemExit(f"STOP {f}: categorical columns {cat} differ from {dtypes_ref}")
        rows.append(dict(
            split=split, dataset_id=did, n=len(d), n_treated=int(d.z.sum()), treated_share=d.z.mean(),
            y_mean=d.y.mean(), y_sd=d.y.std(), y_mean_t=d.y[d.z == 1].mean(), y_mean_c=d.y[d.z == 0].mean(),
            y_sd_t=d.y[d.z == 1].std(), y_sd_c=d.y[d.z == 0].std(), cov_hash=cov_hash(d),
        ))

res = pd.DataFrame(rows)
res.to_csv(OUT / "01_inspect.csv", index=False)
n_hash = res.cov_hash.nunique()
summary = dict(
    n_files_dev=int((res.split == "dev").sum()), n_files_measure=int((res.split == "measure").sum()),
    rows_per_file=N_ROWS, categorical_columns=list(dtypes_ref), n_distinct_covariate_matrices=n_hash,
    treated_share_min=float(res.treated_share.min()), treated_share_max=float(res.treated_share.max()),
    n_treated_min=int(res.n_treated.min()),
    by_split={s: dict(treated_share_min=float(g.treated_share.min()), treated_share_max=float(g.treated_share.max()),
                      y_sd_min=float(g.y_sd.min()), y_sd_max=float(g.y_sd.max()))
              for s, g in res.groupby("split")},
)
(OUT / "01_inspect_summary.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
