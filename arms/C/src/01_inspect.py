"""Task 2: inspect the raw files of one folder (spec, task 2; plan.md choice 20).

Usage: uv run python src/01_inspect.py data/raw/dev
Checks shape, columns, dtypes and missing values; stops with the file name on any problem. Checks whether the
covariates are identical across files. Writes one row per file to results/01_inspect_<folder>.csv and a JSON summary
(categorical levels, covariates with >= 10 distinct values in every file) to results/01_inspect_<folder>.json.
"""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_COLS = [f"x_{i}" for i in range(1, 59)] + ["z", "y"]
CATEGORICAL = ["x_2", "x_21", "x_24"]
N_ROWS = 4802


def main(folder):
    folder = Path(folder).resolve()
    files = sorted(folder.glob("*.csv.gz"))
    print(f"{len(files)} files in {folder}")
    rows, x_hashes, distinct, levels = [], {}, {}, {}
    for f in files:
        did = f.name.removesuffix(".csv.gz")
        df = pd.read_csv(f)
        if list(df.columns) != EXPECTED_COLS:
            sys.exit(f"STOP {did}: columns differ from x_1..x_58, z, y")
        if df.shape != (N_ROWS, 60):
            sys.exit(f"STOP {did}: shape {df.shape}, expected ({N_ROWS}, 60)")
        if df.isna().any().any():
            sys.exit(f"STOP {did}: {int(df.isna().sum().sum())} missing values")
        obj = [c for c in df.columns if df[c].dtype == object]
        if sorted(obj) != sorted(CATEGORICAL):
            sys.exit(f"STOP {did}: non-numeric columns {obj}, expected {CATEGORICAL}")
        if not set(df["z"].unique()) <= {0, 1}:
            sys.exit(f"STOP {did}: z not binary")
        x = df[EXPECTED_COLS[:58]]
        x_hashes[did] = hashlib.sha256(pd.util.hash_pandas_object(x, index=True).values.tobytes()).hexdigest()
        for c in EXPECTED_COLS[:58]:
            distinct[c] = min(distinct.get(c, 10**9), x[c].nunique())
        for c in CATEGORICAL:
            levels.setdefault(c, set()).update(x[c].unique())
        t, c0 = df[df.z == 1].y, df[df.z == 0].y
        rows.append(dict(dataset_id=did, n=len(df), n_treated=int(df.z.sum()), treated_share=df.z.mean(),
                         y_mean=df.y.mean(), y_sd=df.y.std(), y1_mean=t.mean(), y1_sd=t.std(),
                         y0_mean=c0.mean(), y0_sd=c0.std(), x_hash=x_hashes[did][:12]))
    out = pd.DataFrame(rows)
    tag = folder.name
    out.to_csv(ROOT / f"results/01_inspect_{tag}.csv", index=False)
    n_unique_x = len(set(x_hashes.values()))
    numeric = [c for c in EXPECTED_COLS[:58] if c not in CATEGORICAL]
    summary = dict(
        folder=str(folder.relative_to(ROOT)), n_files=len(files), n_rows_each=N_ROWS, n_cols=60,
        categorical=CATEGORICAL, categorical_levels={c: sorted(v) for c, v in levels.items()},
        n_distinct_covariate_sets=n_unique_x,
        eligible_effect_covariates=[c for c in numeric if distinct[c] >= 10],
        treated_share_min=out.treated_share.min(), treated_share_max=out.treated_share.max(),
        n_treated_min=int(out.n_treated.min()), n_treated_max=int(out.n_treated.max()),
    )
    (ROOT / f"results/01_inspect_{tag}.json").write_text(json.dumps(summary, indent=2))
    print(f"all {len(files)} files: {N_ROWS} rows x 60 cols, no NA, categoricals {CATEGORICAL}")
    print(f"distinct covariate sets across files: {n_unique_x}")
    print(f"treated share {out.treated_share.min():.3f}-{out.treated_share.max():.3f}; "
          f"n_treated {out.n_treated.min()}-{out.n_treated.max()}")
    print(f"categorical levels: { {c: len(v) for c, v in levels.items()} }")
    print(f"eligible effect covariates (>=10 distinct in every file): {len(summary['eligible_effect_covariates'])}")


if __name__ == "__main__":
    main(sys.argv[1])
