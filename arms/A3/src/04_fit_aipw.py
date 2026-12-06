"""Comparison method: cross-fitted doubly robust (AIPW) estimator of the ATT with gradient boosting nuisances.

Usage: uv run python src/04_fit_aipw.py <input_dir> <output_dir>
5-fold cross-fitting (seed 20595). Nuisances: mu0(x), mu1(x) = HistGradientBoostingRegressor on the control / treated
arm; e(x) = HistGradientBoostingClassifier, clipped to [0.01, 0.99].
ATT = (1/n1) sum_i [ z_i (y_i - mu0_i) - (1 - z_i) e_i/(1 - e_i) (y_i - mu0_i) ]; 95% CI from the influence function
(normal approximation). ITE = mu1(x_i) - mu0(x_i) (cross-fitted T-learner).
Output: <output_dir>/satt_0.csv and <output_dir>/ite/<id>.csv (same format as src/03_fit_bart.R).
"""
import glob, os, sys, time
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as HR, HistGradientBoostingClassifier as HC
from sklearn.model_selection import StratifiedKFold

in_dir, out_dir = sys.argv[1], sys.argv[2]
os.makedirs(f"{out_dir}/ite", exist_ok=True)
kw = dict(max_iter=300, learning_rate=0.05, early_stopping=True, validation_fraction=0.15, n_iter_no_change=20,
          random_state=20595)
out_file = f"{out_dir}/satt_0.csv"
done = set(pd.read_csv(out_file).dataset_id) if os.path.exists(out_file) else set()
for f in sorted(glob.glob(f"{in_dir}/*.csv.gz")):
    t0 = time.time()
    sid = os.path.basename(f).replace(".csv.gz", "")
    if sid in done:
        continue
    d = pd.read_csv(f)
    X = d.drop(columns=["z", "y"])
    cat = [c in ("x_2", "x_21", "x_24") for c in X.columns]
    for c in ("x_2", "x_21", "x_24"):
        X[c] = X[c].astype("category").cat.codes
    z, y = d.z.values, d.y.values
    mu0, mu1, e = np.zeros(len(y)), np.zeros(len(y)), np.zeros(len(y))
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=20595).split(X, z):
        Xtr, ztr, ytr = X.iloc[tr], z[tr], y[tr]
        mu0[te] = HR(categorical_features=cat, **kw).fit(Xtr[ztr == 0], ytr[ztr == 0]).predict(X.iloc[te])
        mu1[te] = HR(categorical_features=cat, **kw).fit(Xtr[ztr == 1], ytr[ztr == 1]).predict(X.iloc[te])
        e[te] = HC(categorical_features=cat, **kw).fit(Xtr, ztr).predict_proba(X.iloc[te])[:, 1]
    e = e.clip(0.01, 0.99)
    p1 = z.mean()
    r = y - mu0
    att = np.sum(z * r - (1 - z) * e / (1 - e) * r) / z.sum()
    phi = (z * (r - att) - (1 - z) * e / (1 - e) * r) / p1
    se = phi.std(ddof=1) / np.sqrt(len(y))
    pd.DataFrame([dict(dataset_id=sid, estimate=att, ci_low=att - 1.96 * se, ci_high=att + 1.96 * se, sd=se,
                       seconds=time.time() - t0)]).to_csv(out_file, mode="a", header=not os.path.exists(out_file),
                                                          index=False)
    pd.DataFrame(dict(row=np.arange(1, len(y) + 1), ite=mu1 - mu0)).to_csv(f"{out_dir}/ite/{sid}.csv", index=False)
    print(f"{sid}: n={len(y)} treated={z.sum()} att={att:.3f} [{att-1.96*se:.3f}, {att+1.96*se:.3f}] "
          f"({time.time()-t0:.0f}s)", flush=True)
