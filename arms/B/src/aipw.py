"""Cross-fitted AIPW estimator of the ATT, shared by the plant, the placebo and the measurement run.

Spec docs/specs/2026-11-17-satt-aipw-design.md, decisions 1-5, 14, 17. Nothing here is tuned per file.
"""

import os

# One OpenMP thread per process: measured 7.3 s per file with 1 thread vs 48 s with 8 (oversubscription), identical
# results. Parallelism is across files instead (scripts use process pools). Must be set before sklearn is imported.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "8")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402

GLOBAL_SEED = 20261117
CATS = ["x_2", "x_21", "x_24"]
XCOLS = [f"x_{i}" for i in range(1, 59)]
N_FOLDS = 5
CLIP = (0.01, 0.99)
# D2: fixed settings, the same for every file, never tuned.
HGB = dict(learning_rate=0.05, max_iter=1000, early_stopping=True, validation_fraction=0.1, n_iter_no_change=20,
           categorical_features="from_dtype")


def file_seed(dataset_id: str) -> int:
    """D14: global seed + integer of the first 8 hex digits of the dataset_id, mod 2^31."""
    return (GLOBAL_SEED + int(dataset_id[:8], 16)) % 2**31


def prepare_X(df: pd.DataFrame, cols=None) -> pd.DataFrame:
    """Covariates with object columns as pandas category, categories fixed from the full file before any split."""
    X = df[cols if cols is not None else XCOLS].copy()
    for c in X.columns:
        if X[c].dtype == object or isinstance(X[c].dtype, pd.CategoricalDtype):
            X[c] = pd.Categorical(X[c].astype(str), categories=sorted(X[c].astype(str).unique()))
    return X


def clip_propensity(e):
    """D3: clip at [0.01, 0.99]; returns the clipped vector and the number of units clipped."""
    e = np.asarray(e, dtype=float)
    n_clipped = int(((e < CLIP[0]) | (e > CLIP[1])).sum())
    return np.clip(e, *CLIP), n_clipped


def aipw_att(X: pd.DataFrame, z, y, seed: int, n_folds: int = N_FOLDS) -> dict:
    """Cross-fitted AIPW-ATT with influence-function Wald interval (D1, D4) and T-learner ITEs (D5).

    All predictions are out of fold. Returns a dict; `ite` and `e_hat` are in input order.
    """
    z = np.asarray(z, dtype=int)
    y = np.asarray(y, dtype=float)
    n = len(y)
    if len(X) != n or len(z) != n:
        raise ValueError("X, z, y lengths differ")
    X = X.reset_index(drop=True)
    e_raw, mu0, mu1 = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    fold_min_treated, fold_min_control, n_iter = n, n, {"e": [], "mu0": [], "mu1": []}
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=seed)
    for tr, te in skf.split(np.zeros(n), z):
        ztr = z[tr]
        fold_min_treated = min(fold_min_treated, int(ztr.sum()), int(z[te].sum()))
        fold_min_control = min(fold_min_control, int((1 - ztr).sum()), int((1 - z[te]).sum()))
        clf = HistGradientBoostingClassifier(**HGB, random_state=seed).fit(X.iloc[tr], ztr)
        e_raw[te] = clf.predict_proba(X.iloc[te])[:, 1]
        t1, t0 = tr[ztr == 1], tr[ztr == 0]
        r0 = HistGradientBoostingRegressor(**HGB, random_state=seed).fit(X.iloc[t0], y[t0])
        r1 = HistGradientBoostingRegressor(**HGB, random_state=seed).fit(X.iloc[t1], y[t1])
        mu0[te] = r0.predict(X.iloc[te])
        mu1[te] = r1.predict(X.iloc[te])
        n_iter["e"].append(clf.n_iter_); n_iter["mu0"].append(r0.n_iter_); n_iter["mu1"].append(r1.n_iter_)
    e, n_clipped = clip_propensity(e_raw)
    n1 = z.sum()
    p = n1 / n
    w = e / (1 - e)
    resid0 = y - mu0
    theta = float(np.sum(z * resid0 - (1 - z) * w * resid0) / n1)
    psi = (z * (resid0 - theta) - (1 - z) * w * resid0) / p
    se = float(np.sqrt(np.sum(psi**2) / n**2))
    ite = mu1 - mu0
    out = dict(
        theta=theta, se=se, ci_low=theta - 1.96 * se, ci_high=theta + 1.96 * se, ite=ite, e_hat=e,
        n=n, n_treated=int(n1), n_clipped=n_clipped, n_clipped_high=int((e_raw > CLIP[1]).sum()),
        e_min=float(e_raw.min()), e_max=float(e_raw.max()),
        e_treated_q05=float(np.quantile(e_raw[z == 1], 0.05)), e_treated_q50=float(np.quantile(e_raw[z == 1], 0.5)),
        e_treated_q95=float(np.quantile(e_raw[z == 1], 0.95)),
        mean_ite_treated=float(ite[z == 1].mean()), fold_min_treated=fold_min_treated,
        fold_min_control=fold_min_control, small_fold=bool(min(fold_min_treated, fold_min_control) < 20),
        small_n1=bool(n1 < 200), iter_e=float(np.mean(n_iter["e"])), iter_mu0=float(np.mean(n_iter["mu0"])),
        iter_mu1=float(np.mean(n_iter["mu1"])),
    )
    if not (np.isfinite(theta) and np.isfinite(se) and se > 0 and np.isfinite(ite).all()):
        raise FloatingPointError(f"non-finite estimate or SE<=0: theta={theta}, se={se}")
    return out


def summary_row(res: dict) -> dict:
    """The scalar part of an aipw_att result, for one CSV row."""
    return {k: v for k, v in res.items() if k not in ("ite", "e_hat")}
