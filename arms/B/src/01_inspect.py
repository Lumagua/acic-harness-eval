"""Task 2: read all 308 raw files, check shape, columns, dtypes, missing values and whether the covariates are identical
across files; write per-file summaries to results/01_inspect.csv. Stops with the file name on any problem."""

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results" / "01_inspect.csv"
COLS = [f"x_{i}" for i in range(1, 59)] + ["z", "y"]
CATS = ["x_2", "x_21", "x_24"]
N_ROWS = 4802


def fail(msg):
    print("STOP:", msg)
    sys.exit(1)


def main():
    files = [("dev", p) for p in sorted((RAW / "dev").glob("*.csv.gz"))] + [
        ("measure", p) for p in sorted((RAW / "measure").glob("*.csv.gz"))
    ]
    print(f"files found: {len(files)} (dev {sum(s == 'dev' for s, _ in files)}, "
          f"measure {sum(s == 'measure' for s, _ in files)})")
    rows, x_hashes, ref_dtypes = [], [], None
    for split, p in files:
        did = p.name.removesuffix(".csv.gz")
        df = pd.read_csv(p)
        if df.shape != (N_ROWS, 60):
            fail(f"{p}: shape {df.shape}")
        if list(df.columns) != COLS:
            fail(f"{p}: columns differ")
        if df.isna().any().any():
            fail(f"{p}: {int(df.isna().sum().sum())} missing values")
        obj = sorted(c for c in df.columns if df[c].dtype == object)
        if obj != CATS:
            fail(f"{p}: non-numeric columns {obj}")
        dt = tuple(str(t) for t in df.dtypes)
        ref_dtypes = ref_dtypes or dt
        if dt != ref_dtypes:
            fail(f"{p}: dtypes differ from the first file")
        if not set(df["z"].unique()) <= {0, 1}:
            fail(f"{p}: z not binary")
        if not np.isfinite(df["y"]).all():
            fail(f"{p}: non-finite y")
        X = df[COLS[:58]]
        h = hashlib.sha256(pd.util.hash_pandas_object(X, index=False).values.tobytes()).hexdigest()[:16]
        x_hashes.append(h)
        z, y = df["z"], df["y"]
        rows.append(dict(
            dataset_id=did, split=split, n=len(df), n_treated=int(z.sum()), treated_share=z.mean(),
            y_mean=y.mean(), y_sd=y.std(), y1_mean=y[z == 1].mean(), y1_sd=y[z == 1].std(),
            y0_mean=y[z == 0].mean(), y0_sd=y[z == 0].std(), x_hash=h,
            n_levels_x_2=df["x_2"].nunique(), n_levels_x_21=df["x_21"].nunique(),
            n_levels_x_24=df["x_24"].nunique(),
        ))
    res = pd.DataFrame(rows)
    OUT.parent.mkdir(exist_ok=True)
    res.to_csv(OUT, index=False)
    print(f"rows written: {len(res)} (one per file) -> {OUT.relative_to(ROOT)}")
    print(f"distinct covariate matrices: {res['x_hash'].nunique()}")
    print(f"rows per file: {N_ROWS}; columns: 60; categoricals: {CATS}; missing values: 0 in every file")
    for split, g in res.groupby("split"):
        print(f"{split}: treated share min {g.treated_share.min():.4f} max {g.treated_share.max():.4f}; "
              f"n_treated min {g.n_treated.min()} max {g.n_treated.max()}")


if __name__ == "__main__":
    main()
