"""Check the raw data: shape, columns, types, missing values, category levels, identical covariates across files.
Writes results/data_checks.csv (one row per file). Never modifies data/raw/."""
import glob
import hashlib
import pandas as pd

rows = []
ref_X = None
sums = dict(l.split()[::-1] for l in open("data/raw/SHA256SUMS") if l.strip())
for split in ["dev", "measure"]:
    for f in sorted(glob.glob(f"data/raw/{split}/*.csv.gz")):
        d = pd.read_csv(f)
        X = d.drop(columns=["z", "y"])
        if ref_X is None:
            ref_X = X
        key = [k for k in sums if k.endswith(f.split("/")[-1])]
        sha_ok = (hashlib.sha256(open(f, "rb").read()).hexdigest() == sums[key[0]]) if key else None
        rows.append(dict(split=split, dataset_id=f.split("/")[-1].replace(".csv.gz", ""), n=len(d), ncol=d.shape[1],
                         n_missing=int(d.isna().sum().sum()), share_treated=d.z.mean(), n_treated=int(d.z.sum()),
                         z_binary=set(d.z.unique()) <= {0, 1}, y_mean=d.y.mean(), y_sd=d.y.std(),
                         same_covariates_as_first=X.equals(ref_X), sha_ok=sha_ok))
r = pd.DataFrame(rows)
r.to_csv("results/data_checks.csv", index=False)
print(r.groupby("split").agg(files=("n", "size"), n_min=("n", "min"), n_max=("n", "max"), missing=("n_missing", "sum"),
                             treated_min=("share_treated", "min"), treated_max=("share_treated", "max"),
                             same_X=("same_covariates_as_first", "all"), z_ok=("z_binary", "all"),
                             sha_ok=("sha_ok", lambda s: s.dropna().all()), sha_checked=("sha_ok", lambda s: s.notna().sum())))
print("categorical columns:", list(ref_X.select_dtypes("object").columns))
