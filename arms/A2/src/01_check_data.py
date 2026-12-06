"""Check every raw file: hash, shape, missing values, z coding, and whether covariates are shared across files.
Writes results/data_check.csv (one row per file)."""
import glob, hashlib
from pathlib import Path
import pandas as pd

sums = dict(reversed(l.split()) for l in Path("data/raw/SHA256SUMS").read_text().splitlines() if l.strip())
rows, X0 = [], None
for split in ("dev", "measure"):
    for f in sorted(glob.glob(f"data/raw/{split}/*.csv.gz")):
        h = hashlib.sha256(Path(f).read_bytes()).hexdigest()
        key = next((k for k in sums if k.endswith(Path(f).name)), None)
        d = pd.read_csv(f)
        X = d.drop(columns=["z", "y"])
        if X0 is None:
            X0 = X
        rows.append(dict(split=split, dataset_id=Path(f).name.removesuffix(".csv.gz"), rows=len(d), cols=d.shape[1],
                         hash_ok=(key is not None and sums[key] == h), n_missing=int(d.isna().sum().sum()),
                         z_binary=set(d.z.unique()) <= {0, 1}, n_treated=int(d.z.sum()), p_treated=d.z.mean(),
                         y_mean=d.y.mean(), y_sd=d.y.std(), same_X_as_first=X.equals(X0)))
r = pd.DataFrame(rows)
r.to_csv("results/data_check.csv", index=False)
print(f"files read: {len(r)} (dev {sum(r.split=='dev')}, measure {sum(r.split=='measure')}); no rows dropped")
print(r[["rows", "cols", "n_missing"]].describe().loc[["min", "max"]])
print("hash ok:", r.hash_ok.all(), "| z binary:", r.z_binary.all(), "| all same X:", r.same_X_as_first.all())
print(r.groupby("split")[["p_treated", "y_sd"]].describe().T)
