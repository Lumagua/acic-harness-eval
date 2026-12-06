"""Shared plant pieces for src/04_dev_plant.py and src/05_placebo.py (spec decisions 7, 8, 10; Amendment 3.2 items
3, 5, 7). A module without a number, like aipw.py.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

import aipw

ROOT = Path(__file__).resolve().parents[1]
RF = dict(n_estimators=500, min_samples_leaf=5, oob_score=True)


def load_spec():
    return json.loads((ROOT / "results/03_plant_spec.json").read_text())


def load(dataset_id):
    df = pd.read_csv(ROOT / f"data/raw/dev/{dataset_id}.csv.gz")
    assert df.shape == (4802, 60), (dataset_id, df.shape)
    return df


def one_hot(df):
    """Categoricals one-hot over all levels of the full file, none dropped; other columns as stored."""
    x = df[aipw.X_COLS].copy()
    for c in aipw.CATEGORICAL:
        x[c] = pd.Categorical(x[c], categories=sorted(x[c].unique()))
    return pd.get_dummies(x, columns=aipw.CATEGORICAL, dtype=float)


def fit_plant(df, s_f):
    """Per file, once: f0 for every row, OOB residuals of the controls, OOB RF propensity e_tilde (clipped)."""
    xh = one_hot(df)
    z, y = df.z.to_numpy(), df.y.to_numpy()
    ctrl = z == 0
    reg = RandomForestRegressor(random_state=s_f, **RF).fit(xh[ctrl], y[ctrl])
    f0 = reg.predict(xh)
    resid = y[ctrl] - reg.oob_prediction_
    clf = RandomForestClassifier(random_state=s_f, **RF).fit(xh, z)
    e_tilde = np.clip(clf.oob_decision_function_[:, 1], 0.01, 0.99)
    assert np.isfinite(f0).all() and np.isfinite(resid).all() and np.isfinite(e_tilde).all()
    return f0, resid, e_tilde


def _std(v):
    v = np.asarray(v, dtype=float)
    return (v - v.mean()) / v.std()


def g_shape(shape, df, e_tilde, cov):
    """g(x) of decision 8 for every row."""
    n = len(df)
    if shape == "constant":
        return np.zeros(n)
    if shape == "linear":
        return _std(df[cov["a"]]) + _std(df[cov["b"]]) + _std(df[cov["c"]])
    if shape == "threshold":
        a = df[cov["a"]].to_numpy(dtype=float)
        return (a > np.median(a)).astype(float)
    if shape == "propensity":
        return np.log(e_tilde / (1 - e_tilde))
    raise ValueError(shape)


def plant_draw(df, f0, resid, e_tilde, cov, shape, size, seed):
    """One plant draw (Amendment 3.2 item 5). Returns planted y and the true SATT and SD(y(0))."""
    rng = np.random.default_rng(seed)
    z = df.z.to_numpy()
    y0 = f0 + rng.choice(resid, size=len(df), replace=True)
    sd_y0 = float(y0.std())
    g = g_shape(shape, df, e_tilde, cov)
    gt = g[z == 1]
    g_tilde = np.zeros(len(df)) if gt.std() == 0 else (g - gt.mean()) / gt.std()
    tau = size * sd_y0 * (1 + 0.5 * g_tilde)
    y = y0 + z * tau
    return y, float(tau[z == 1].mean()), sd_y0
