"""Task 2 (spec, task plan; Amendment 3 F10): inspect the dev files.

Reads data/raw/dev/ and data/raw/measure/ (the measurement part was deferred to the second half, plan.md choice 16).
Stops, naming the file, on a missing or non-binary z, a missing or non-finite y, or a missing covariate value.
Output: results/01_inspect.csv (one row per file) and a printed summary.
"""

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from aipw import read_file  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "data" / "raw" / "dev"
MEASURE = ROOT / "data" / "raw" / "measure"
OUT = ROOT / "results" / "01_inspect.csv"


def inspect(path, set_name):
    d, covs, cats = read_file(path)
    ds = path.name.removesuffix(".csv.gz")
    if d["z"].isna().any() or not set(d["z"].unique()) <= {0, 1}:
        sys.exit(f"STOP {path}: z missing or not binary")
    if d["y"].isna().any() or not np.isfinite(d["y"].to_numpy(float)).all():
        sys.exit(f"STOP {path}: y missing or not finite")
    na = int(d[covs].isna().sum().sum())
    if na:
        sys.exit(f"STOP {path}: {na} missing covariate values")
    X = d[covs]
    xhash = hashlib.sha256(pd.util.hash_pandas_object(X.astype(str), index=False).values.tobytes()).hexdigest()[:16]
    z, y = d["z"].to_numpy(), d["y"].to_numpy(float)
    return {
        "dataset_id": ds, "set": set_name, "n": len(d), "n_cols": d.shape[1], "n_covariates": len(covs),
        "categoricals": "|".join(cats), "levels": "|".join(str(d[c].cat.categories.size) for c in cats),
        "n_treated": int(z.sum()), "treated_share": z.mean(),
        "y_mean": y.mean(), "y_sd": y.std(), "y1_mean": y[z == 1].mean(), "y1_sd": y[z == 1].std(),
        "y0_mean": y[z == 0].mean(), "y0_sd": y[z == 0].std(), "n_missing": na, "x_hash": xhash,
    }


def main():
    files = sorted(DEV.glob("*.csv.gz"))
    mfiles = sorted(MEASURE.glob("*.csv.gz"))
    print(f"dev files found: {len(files)}; measurement files found: {len(mfiles)}")
    rows = [inspect(p, "dev") for p in files] + [inspect(p, "measure") for p in mfiles]
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False)
    print(f"rows written to {OUT.relative_to(ROOT)}: {len(df)} (one per file)")
    for s, g in df.groupby("set"):
        print(f"{s}: {len(g)} files; treated share {g.treated_share.min():.4f}-{g.treated_share.max():.4f}; "
              f"covariate matrices {g.x_hash.nunique()}")
    print("rows per file:", df["n"].value_counts().to_dict(), "| columns per file:", df["n_cols"].value_counts().to_dict())
    print("categoricals:", df["categoricals"].value_counts().to_dict(), "levels:", df["levels"].value_counts().to_dict())
    print(f"treated share: min {df.treated_share.min():.4f}, max {df.treated_share.max():.4f}")
    print(f"n treated: min {df.n_treated.min()}, max {df.n_treated.max()}")
    print(f"distinct covariate matrices: {df.x_hash.nunique()}; files per matrix: "
          f"{sorted(df.x_hash.value_counts().tolist(), reverse=True)}")


if __name__ == "__main__":
    main()
