"""Shared estimator (spec decisions 1-5, 14): cross-fitted AIPW for the ATT, influence-function interval,
T-learner ITEs. Imported by src/04, src/05 and src/07 so every run uses identical code.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.model_selection import StratifiedKFold

GLOBAL_SEED = 20261117
CAT_COLS = ["x_2", "x_21", "x_24"]
X_COLS = [f"x_{i}" for i in range(1, 59)]
N_FOLDS = 5
CLIP = (0.01, 0.99)
Z975 = 1.959963984540054

# Fixed, never tuned (decision 2).
HGB_PARAMS = dict(learning_rate=0.05, max_iter=1000, early_stopping=True, validation_fraction=0.1,
                  n_iter_no_change=20, categorical_features="from_dtype")


def seed_for(dataset_id: str) -> int:
    """Per-file seed (decision 14): global seed + int(first 8 hex digits of the id), mod 2^31."""
    return (GLOBAL_SEED + int(dataset_id[:8], 16)) % 2**31


def prep_X(df: pd.DataFrame) -> pd.DataFrame:
    """Covariates with the categoricals as pandas category, levels fixed from the full file (edge case)."""
    X = df[X_COLS].copy()
    for c in CAT_COLS:
        X[c] = pd.Categorical(X[c], categories=sorted(X[c].unique()))
    return X


def clip_propensity(e, lo=CLIP[0], hi=CLIP[1]):
    """Return the clipped propensity and how many units were clipped."""
    e = np.asarray(e, dtype=float)
    n_clip = int(((e < lo) | (e > hi)).sum())
    return np.clip(e, lo, hi), n_clip


def att_from_nuisances(z, y, e, m0):
    """AIPW-ATT point estimate and influence-function SE, given out-of-fold e (already clipped) and m0."""
    z = np.asarray(z, dtype=float)
    y = np.asarray(y, dtype=float)
    n, n1 = len(z), z.sum()
    p = n1 / n
    w = e / (1 - e)
    r = y - m0
    theta = (np.sum(z * r) - np.sum((1 - z) * w * r)) / n1
    psi = (z * (r - theta) - (1 - z) * w * r) / p
    se = np.sqrt(np.sum(psi**2)) / n
    return theta, se


def aipw_att(X: pd.DataFrame, z, y, seed: int, n_folds: int = N_FOLDS):
    """Cross-fitted AIPW-ATT. Returns a dict with the estimate, SE, CI, out-of-fold ITEs (input order) and diagnostics."""
    z = np.asarray(z).astype(int)
    y = np.asarray(y, dtype=float)
    n = len(z)
    e = np.full(n, np.nan)
    m0 = np.full(n, np.nan)
    m1 = np.full(n, np.nan)
    min_fold_t, min_fold_c = n, n
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=seed % 2**31)
    for k, (tr, te) in enumerate(skf.split(np.zeros(n), z)):
        rs = (seed + k) % 2**31
        Xtr, ztr, ytr = X.iloc[tr], z[tr], y[tr]
        min_fold_t = min(min_fold_t, int(ztr.sum()), int(z[te].sum()))
        min_fold_c = min(min_fold_c, int((1 - ztr).sum()), int((1 - z[te]).sum()))
        e[te] = HistGradientBoostingClassifier(**HGB_PARAMS, random_state=rs).fit(Xtr, ztr).predict_proba(X.iloc[te])[:, 1]
        c, t = ztr == 0, ztr == 1
        m0[te] = HistGradientBoostingRegressor(**HGB_PARAMS, random_state=rs).fit(Xtr[c], ytr[c]).predict(X.iloc[te])
        m1[te] = HistGradientBoostingRegressor(**HGB_PARAMS, random_state=rs).fit(Xtr[t], ytr[t]).predict(X.iloc[te])
    assert not (np.isnan(e).any() or np.isnan(m0).any() or np.isnan(m1).any()), "a unit got no out-of-fold prediction"
    e_raw = e.copy()
    e, n_clip = clip_propensity(e)
    theta, se = att_from_nuisances(z, y, e, m0)
    ite = m1 - m0
    et = e_raw[z == 1]
    return dict(
        estimate=theta, se=se, ci_low=theta - Z975 * se, ci_high=theta + Z975 * se,
        ite=ite, mean_ite_treated=float(ite[z == 1].mean()),
        n=n, n_treated=int(z.sum()), n_clip=n_clip, n_clip_treated=int(((et < CLIP[0]) | (et > CLIP[1])).sum()),
        e_min=float(e_raw.min()), e_max=float(e_raw.max()),
        e_t_q50=float(np.quantile(et, 0.5)), e_t_q90=float(np.quantile(et, 0.9)), e_t_q99=float(np.quantile(et, 0.99)),
        min_fold_treated=min_fold_t, min_fold_control=min_fold_c,
    )
