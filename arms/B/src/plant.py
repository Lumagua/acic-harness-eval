"""Random-forest plant models (D7, D8, D10), shared by src/04_dev_plant.py and src/05_placebo.py.

The plant family (random forest) differs from the estimator's (boosting) on purpose (D7, D9).
"""

import aipw  # noqa: F401  (sets the thread environment before sklearn is imported)

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from aipw import CATS, CLIP, XCOLS

RF = dict(n_estimators=500, min_samples_leaf=5, oob_score=True, n_jobs=1)


def onehot(df: pd.DataFrame) -> np.ndarray:
    """Covariates with the categoricals one-hot encoded (RF only); levels sorted, identical across files."""
    X = df[XCOLS].copy()
    for c in CATS:
        X[c] = pd.Categorical(X[c].astype(str), categories=sorted(X[c].astype(str).unique()))
    return pd.get_dummies(X, columns=CATS, dtype=float).to_numpy()


def rf_propensity(Xoh, z, seed):
    """Out-of-bag RF propensity ẽ(x) on the full file, clipped to [0.01, 0.99] (plan.md, choice 7)."""
    clf = RandomForestClassifier(**RF, random_state=seed).fit(Xoh, z)
    e = clf.oob_decision_function_[:, 1]
    if not np.isfinite(e).all():
        raise FloatingPointError("some units never out of bag")
    return np.clip(e, *CLIP)


def rf_control_surface(Xoh, z, y, seed):
    """f₀(x) for every row from an RF fitted on the real controls, and the controls' out-of-bag residuals (D7)."""
    c = np.asarray(z) == 0
    reg = RandomForestRegressor(**RF, random_state=seed).fit(Xoh[c], np.asarray(y)[c])
    f0 = reg.predict(Xoh)
    resid = np.asarray(y)[c] - reg.oob_prediction_
    if not np.isfinite(resid).all():
        raise FloatingPointError("some controls never out of bag")
    return f0, resid, float(reg.oob_score_)


def std(v):
    v = np.asarray(v, dtype=float)
    s = v.std()
    return (v - v.mean()) / s if s > 0 else np.zeros_like(v)
