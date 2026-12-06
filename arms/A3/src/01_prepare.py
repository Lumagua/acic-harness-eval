"""Check every raw file and write a per-dataset summary.

Reads data/raw/{dev,measure}/*.csv.gz (never modified). Verifies that all files share the same covariates,
have no missing values, and that z is binary. Writes:
  data/derived/X.csv.gz            the shared covariate matrix (one copy)
  results/dataset_summary.csv      per dataset: split, n, n_treated, share treated, mean/sd of y, naive diff
"""
import glob, os
import numpy as np, pandas as pd

rows = []
X_ref = None
for split in ["dev", "measure"]:
    files = sorted(glob.glob(f"data/raw/{split}/*.csv.gz"))
    print(f"{split}: {len(files)} files")
    for f in files:
        d = pd.read_csv(f)
        X = d.drop(columns=["z", "y"])
        if X_ref is None:
            X_ref = X
            print(f"reference covariates from {f}: {X.shape[0]} rows, {X.shape[1]} columns")
        assert X.equals(X_ref), f"covariates differ in {f}"
        assert d.isna().sum().sum() == 0, f"missing values in {f}"
        assert set(d.z.unique()) <= {0, 1}, f"non-binary z in {f}"
        assert np.isfinite(d.y).all()
        rows.append(dict(dataset_id=os.path.basename(f).replace(".csv.gz", ""), split=split, n=len(d),
                         n_treated=int(d.z.sum()), p_treated=d.z.mean(), y_mean=d.y.mean(), y_sd=d.y.std(),
                         naive_diff=d.y[d.z == 1].mean() - d.y[d.z == 0].mean()))
s = pd.DataFrame(rows)
s.to_csv("results/dataset_summary.csv", index=False)
X_ref.to_csv("data/derived/X.csv.gz", index=False)
print(f"all {len(s)} files share identical covariates ({X_ref.shape}); no missing values; z binary")
print("categorical columns:", list(X_ref.select_dtypes("object").columns))
print(s.groupby("split")[["n_treated", "p_treated", "y_sd", "naive_diff"]].describe().T.round(3))
