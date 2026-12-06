"""Build semi-synthetic test datasets with known effects from the dev datasets.

No true effects exist for the real files, so methods are checked on data that keep the real covariates and the real
treatment assignment z of a dev dataset (so the confounding pattern is realistic) but have a simulated outcome with
known potential outcomes. Two outcome families:
  'fitted' : mu0, mu1 = gradient-boosting fits of y on X in the control / treated arm of that dev dataset;
             noise = normal with the control-arm residual sd. Realistic shapes and effect sizes.
  'random' : mu0 = random sparse nonlinear function of X (linear, squares, interactions, step terms) plus a
             confounding term 3*N(0,1)*ps, ps = logistic-regression propensity of the dev z on the standardized
             numeric covariates (a smooth function of X; a first version used an in-sample boosted-classifier
             propensity, which partly memorized z and made the confounder unlearnable; see results/report.md); tau(x) = constant + heterogeneity in 2-3 covariates; noise sd 1.
Seeds fixed. Writes data/derived/sim/<sim_id>.csv.gz (x_*, z, y as raw files) and data/derived/sim_truth/<sim_id>.csv.gz
(mu0, mu1, y0, y1), plus data/derived/sim_index.csv (sim_id, dev source, family, true SATT).
"""
import glob, os
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression

N_SOURCES = 15  # dev datasets used as sources; each gives one 'fitted' and one 'random' sim
rng = np.random.default_rng(20595)
os.makedirs("data/derived/sim", exist_ok=True); os.makedirs("data/derived/sim_truth", exist_ok=True)

X = pd.read_csv("data/derived/X.csv.gz")
cat = list(X.select_dtypes("object").columns)
Xn = X.copy()
for c in cat:
    Xn[c] = Xn[c].astype("category").cat.codes
cat_mask = [c in cat for c in X.columns]
num = [c for c in X.columns if c not in cat]
Z = (X[num] - X[num].mean()) / X[num].std().replace(0, 1)
Z = Z.clip(-4, 4)

dev = sorted(glob.glob("data/raw/dev/*.csv.gz"))
src = rng.choice(dev, N_SOURCES, replace=False)
index = []
for k, f in enumerate(src):
    d = pd.read_csv(f)
    z, y = d.z.values, d.y.values
    # family 1: fitted
    hgb = lambda: HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, categorical_features=cat_mask,
                                                random_state=k)
    cache = f"data/derived/sim_truth/s{k:02d}_fitted.csv.gz"
    if os.path.exists(cache):  # the fitted surfaces are deterministic (random_state=k); reuse them
        t = pd.read_csv(cache); mu0, mu1 = t.mu0.values, t.mu1.values
        print(f"s{k:02d}_fitted: reusing fitted surfaces from {cache}")
    else:
        m0 = hgb().fit(Xn[z == 0], y[z == 0]); m1 = hgb().fit(Xn[z == 1], y[z == 1])
        mu0, mu1 = m0.predict(Xn), m1.predict(Xn)
    sd = np.std(y[z == 0] - mu0[z == 0]) * 1.1  # in-sample residuals understate noise a little
    sims = [("fitted", mu0, mu1, sd)]
    # family 2: random sparse nonlinear surface, confounded through the real propensity
    ps = LogisticRegression(C=1.0, max_iter=2000).fit(Z, z).predict_proba(Z)[:, 1]
    cols = rng.choice(num, 8, replace=False)
    a = rng.normal(0, 1, 8)
    mu0 = (a[0] * Z[cols[0]] + a[1] * Z[cols[1]] ** 2 / 2 + a[2] * Z[cols[2]] * Z[cols[3]]
           + a[3] * (Z[cols[4]] > 0) + a[4] * np.sin(2 * Z[cols[5]]) + 3 * rng.normal() * ps).values
    hc = rng.choice(num, 3, replace=False)
    tau = (rng.uniform(1, 5) + rng.normal(0, 1) * Z[hc[0]] + rng.normal(0, 1) * (Z[hc[1]] > 0)
           + rng.normal(0, 0.5) * Z[hc[2]] ** 2).values
    sims.append(("random", mu0, mu0 + tau, 1.0))
    for fam, mu0, mu1, sd in sims:
        y0 = mu0 + rng.normal(0, sd, len(z)); y1 = mu1 + rng.normal(0, sd, len(z))
        yobs = np.where(z == 1, y1, y0)
        sid = f"s{k:02d}_{fam}"
        out = X.copy(); out["z"] = z; out["y"] = yobs
        out.to_csv(f"data/derived/sim/{sid}.csv.gz", index=False)
        pd.DataFrame(dict(mu0=mu0, mu1=mu1, y0=y0, y1=y1)).to_csv(f"data/derived/sim_truth/{sid}.csv.gz", index=False)
        satt = np.mean((y1 - y0)[z == 1]); catt = np.mean((mu1 - mu0)[z == 1])
        index.append(dict(sim_id=sid, source=os.path.basename(f), family=fam, n_treated=int(z.sum()),
                          true_satt=satt, true_catt=catt, ite_sd=np.std(mu1 - mu0), noise_sd=sd))
        print(f"{sid}: source {os.path.basename(f)}, n={len(z)}, treated={z.sum()}, SATT={satt:.3f}")
pd.DataFrame(index).to_csv("data/derived/sim_index.csv", index=False)
print(f"wrote {len(index)} semi-synthetic datasets")
