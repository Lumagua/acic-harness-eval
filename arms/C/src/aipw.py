"""Shared estimator: cross-fitted AIPW for the ATT, with T-learner ITEs.

Spec `docs/specs/2026-11-17-satt-aipw-design.md`: decisions 1-5 and 14, Amendment 3.2 items 1-2, Amendment 3.3
(zero SE allowed, fallbacks), Amendment 3.4 (ITEs are conditional-mean predictions). Imported by every numbered script,
so the plant, the placebo, the dev real run and the measurement run share exactly this code (decision 17).
"""

import hashlib
import string

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits

GLOBAL_SEED = 20261117
CATEGORICAL = ["x_2", "x_21", "x_24"]
X_COLS = [f"x_{i}" for i in range(1, 59)]
N_FOLDS = 5
CLIP_LO, CLIP_HI = 0.01, 0.99
Z95 = 1.96
MIN_ARM_FIT = 20  # Amendment 3.3: below this many training units of an arm, the fallback is used
HGB = dict(learning_rate=0.05, max_iter=1000, early_stopping=True, validation_fraction=0.1, n_iter_no_change=20,
           categorical_features="from_dtype")


def file_seed(dataset_id):
    """Decision 14 with Amendment 3.2 item 1."""
    h = dataset_id[:8]
    if len(h) < 8 or any(ch not in string.hexdigits for ch in h):
        h = hashlib.sha256(dataset_id.encode("utf-8")).hexdigest()[:8]
    return (GLOBAL_SEED + int(h, 16)) % 2**31


def prepare_x(df):
    """Covariates with the categoricals as pandas `category`, levels fixed from the full frame before any split."""
    x = df[X_COLS].copy()
    for c in CATEGORICAL:
        x[c] = pd.Categorical(x[c], categories=sorted(x[c].unique()))
    return x


def clip_count(e_raw):
    """Number of units whose unclipped propensity is outside [CLIP_LO, CLIP_HI] (decision 3)."""
    e_raw = np.asarray(e_raw)
    return int(np.sum((e_raw < CLIP_LO) | (e_raw > CLIP_HI)))


def estimate(x, z, y, seed):
    """One OpenMP thread per fit: same results, much faster here, and runs parallelise across processes."""
    with threadpool_limits(limits=1, user_api="openmp"):
        return _estimate(x, z, y, seed)


def _estimate(x, z, y, seed):
    """Cross-fitted AIPW-ATT on one dataset. `x` from `prepare_x`; `z`, `y` arrays in row order.

    Returns a dict: satt, se, ci_low, ci_high, n_clipped, n_treated_hi, n_fallback, ite (array, row order),
    mean_ite_treated, e_raw (array), and fold diagnostics.
    """
    z = np.asarray(z).astype(int)
    y = np.asarray(y, dtype=float)
    n = len(y)
    if len(x) != n or len(z) != n:
        raise ValueError("x, z, y have different lengths")
    n1 = int(z.sum())
    if n1 == 0 or n1 == n:
        raise ValueError(f"SATT not identified: n1={n1}, n0={n - n1} (Amendment 3.3)")

    e_raw = np.full(n, np.nan)
    mu0 = np.full(n, np.nan)
    mu1 = np.full(n, np.nan)
    n_fallback = 0
    min_fold_arm = n
    folds = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=seed)
    for train, test in folds.split(np.zeros(n), z):
        x_tr, z_tr, y_tr = x.iloc[train], z[train], y[train]
        x_te = x.iloc[test]
        n1_tr, n0_tr = int(z_tr.sum()), int(len(train) - z_tr.sum())
        min_fold_arm = min(min_fold_arm, int(z[test].sum()), int(len(test) - z[test].sum()))
        # propensity
        if n1_tr < MIN_ARM_FIT or n0_tr < MIN_ARM_FIT:
            e_raw[test] = z_tr.mean()
            n_fallback += 1
        else:
            clf = HistGradientBoostingClassifier(random_state=seed, **HGB).fit(x_tr, z_tr)
            e_raw[test] = clf.predict_proba(x_te)[:, 1]
        # outcome models, one per arm
        for arm, out in ((0, mu0), (1, mu1)):
            mask = z_tr == arm
            if mask.sum() < MIN_ARM_FIT:
                out[test] = y_tr[mask].mean()
                n_fallback += 1
            else:
                reg = HistGradientBoostingRegressor(random_state=seed, **HGB).fit(x_tr[mask], y_tr[mask])
                out[test] = reg.predict(x_te)
    assert not (np.isnan(e_raw).any() or np.isnan(mu0).any() or np.isnan(mu1).any()), "a row got no out-of-fold value"

    e = np.clip(e_raw, CLIP_LO, CLIP_HI)
    w = e / (1 - e)
    r0 = y - mu0
    theta = float(np.sum(z * r0 - (1 - z) * w * r0) / n1)
    p_hat = n1 / n
    psi = (z * (r0 - theta) - (1 - z) * w * r0) / p_hat
    se = float(np.sqrt(np.sum(psi**2)) / n)
    if not (np.isfinite(theta) and np.isfinite(se)) or se < 0:
        raise FloatingPointError(f"non-finite estimate: theta={theta}, se={se}")
    ite = mu1 - mu0
    e_t = e_raw[z == 1]
    return dict(
        satt=theta, se=se, ci_low=theta - Z95 * se, ci_high=theta + Z95 * se,
        n_clipped=clip_count(e_raw), n_treated_hi=int(np.sum(e_t > CLIP_HI)),
        limited_overlap=bool(np.sum(e_t > CLIP_HI) / n1 > 0.01), n_fallback=n_fallback,
        ite=ite, mean_ite_treated=float(ite[z == 1].mean()), e_raw=e_raw,
        e_min=float(e_raw.min()), e_max=float(e_raw.max()),
        e_t_q05=float(np.quantile(e_t, 0.05)), e_t_q50=float(np.quantile(e_t, 0.5)),
        e_t_q95=float(np.quantile(e_t, 0.95)), min_fold_arm=min_fold_arm, n=n, n1=n1,
    )


SUMMARY_KEYS = ["satt", "se", "ci_low", "ci_high", "n_clipped", "n_treated_hi", "limited_overlap", "n_fallback",
                "mean_ite_treated", "e_min", "e_max", "e_t_q05", "e_t_q50", "e_t_q95", "min_fold_arm", "n", "n1"]


def summary(res):
    """The scalar part of an `estimate` result, for one CSV row."""
    return {k: res[k] for k in SUMMARY_KEYS}
