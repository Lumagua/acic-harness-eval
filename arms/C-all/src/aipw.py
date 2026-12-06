"""Shared estimator: cross-fitted AIPW for the ATT (spec decisions 1, 3, 5, 14, 17; Amendment 3 F1-F4, F10-F12, A3.C).

Imported by every numbered script, so the plant, the placebo, the real dev run and the measurement run share this code.
No language model and no network call here.
"""

import hashlib
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.model_selection import StratifiedKFold, train_test_split

GLOBAL_SEED = 20261117
PRIMARY_BOUND = 0.01
SENS_BOUNDS = (0.005, 0.025, 0.05)  # Amendment 3, F3
MIN_ARM_TRAIN = 50  # F11 ladder, level 1
HGB_KW = dict(learning_rate=0.05, max_iter=1000, early_stopping=True, validation_fraction=0.1, n_iter_no_change=20,
              categorical_features="from_dtype")  # decision 2, unchanged


# ---------------------------------------------------------------- reading and seeds

def read_file(path):
    """Read one data file (A3.C item 1, F10). Returns (frame, covariates in file order, categorical covariates)."""
    d = pd.read_csv(path)
    covs = [c for c in d.columns if c not in ("z", "y")]
    cats = []
    for c in covs:
        if not pd.api.types.is_numeric_dtype(d[c]) or pd.api.types.is_bool_dtype(d[c]):
            levels = sorted(d[c].dropna().astype(str).unique())
            vals = d[c].astype(str).where(d[c].notna())
            if len(levels) > 255:  # F10: sorted ordinal codes, numeric in every learner
                d[c] = pd.Categorical(vals, categories=levels).codes.astype(float)
            else:
                d[c] = pd.Categorical(vals, categories=levels)
                cats.append(c)
    return d, covs, cats


def seed(role, dataset_id, cell="-", draw=0):
    """A3.C item 2: one seed per (role, file, cell, draw), independent of run order."""
    h = hashlib.sha256(f"{GLOBAL_SEED}|{dataset_id}|{role}|{cell}|{draw}".encode()).hexdigest()
    return int(h[:8], 16) % 2**31


def onehot_design(X, cats):
    """A3.C item 4: numeric covariates in file order, then one column per sorted level of each categorical."""
    num = [c for c in X.columns if c not in cats]
    parts = [X[num].astype(float)]
    for c in cats:
        parts.append(pd.get_dummies(X[c], prefix=c, prefix_sep="=", dtype=float))
    out = pd.concat(parts, axis=1)
    return out, num


# ---------------------------------------------------------------- learners

class _Linear:
    """Candidate (b): penalised linear model on the one-hot design, numeric columns standardised on the training sample."""

    def __init__(self, kind):
        self.kind = kind

    def fit(self, D, t, num_cols):
        self.num = num_cols
        self.mu = D[num_cols].mean()
        sd = D[num_cols].std(ddof=0)
        self.sd = sd.where(sd > 0, np.inf)  # SD 0 -> column set to 0
        A = self._std(D)
        if self.kind == "e":
            self.m = LogisticRegression(C=1.0, penalty="l2", solver="lbfgs", max_iter=5000).fit(A, t)
        else:
            self.m = RidgeCV(alphas=10 ** np.linspace(-3, 3, 13)).fit(A, t)
        return self

    def _std(self, D):
        A = D.copy()
        A[self.num] = (A[self.num] - self.mu) / self.sd
        return A.to_numpy()

    def predict(self, D):
        A = self._std(D)
        return self.m.predict_proba(A)[:, 1] if self.kind == "e" else self.m.predict(A)


class _HGB:
    """Candidate (a): decision-2 boosting."""

    def __init__(self, kind, s):
        self.kind = kind
        self.m = (HistGradientBoostingClassifier if kind == "e" else HistGradientBoostingRegressor)(**HGB_KW, random_state=s)

    def fit(self, X, t, _num=None):
        self.m.fit(X, t)
        return self

    def predict(self, X):
        return self.m.predict_proba(X)[:, 1] if self.kind == "e" else self.m.predict(X)


def _score(kind, t, p):
    if kind == "e":
        p = np.clip(p, 1e-6, 1 - 1e-6)
        return -np.mean(t * np.log(p) + (1 - t) * np.log(1 - p))
    return np.mean((t - p) ** 2)


def fit_nuisance(kind, X, D, num, t, s, linear_only=False):
    """F4: choose between (a) boosting and (b) linear on a seeded 80/20 split of the training sample; refit the winner.

    Returns (fitted model, which: 'h' or 'l').
    """
    t = np.asarray(t)
    if linear_only:
        return _Linear(kind).fit(D, t, num), "l"
    idx = np.arange(len(t))
    tr, va = train_test_split(idx, test_size=0.2, random_state=s, stratify=t if kind == "e" else None)
    h = _HGB(kind, s).fit(X.iloc[tr], t[tr])
    lin = _Linear(kind).fit(D.iloc[tr], t[tr], num)
    sh = _score(kind, t[va], h.predict(X.iloc[va]))
    sl = _score(kind, t[va], lin.predict(D.iloc[va]))
    if sh <= sl:
        return _HGB(kind, s).fit(X, t), "h"
    return _Linear(kind).fit(D, t, num), "l"


# ---------------------------------------------------------------- the estimate from out-of-fold nuisances

def att_from_nuisances(z, y, e_raw, mu0, b=PRIMARY_BOUND):
    """θ̂ (decision 1), SE (Amendment 3 F1) and the old influence-function SE (decision 4, `se_if`) at clip bound b."""
    z = np.asarray(z)
    y = np.asarray(y, float)
    n, n1 = len(z), z.sum()
    e = np.clip(e_raw, b, 1 - b)
    w = e / (1 - e)
    r = y - mu0
    t, c = z == 1, z == 0
    theta = (r[t].sum() - (w[c] * r[c]).sum()) / n1
    se = np.sqrt((e[c] / (1 - e[c]) ** 2 * r[c] ** 2).sum()) / n1
    psi = (z * (r - theta) - (1 - z) * w * r) / (n1 / n)
    se_if = np.sqrt((psi ** 2).sum()) / n
    return theta, se, se_if


def overlap_stats(z, e_raw, b=PRIMARY_BOUND):
    """Clip count (units with raw ê outside [b, 1 − b]), F2 share of treated clipped high, F2 control ESS (clipped ŵ)."""
    z = np.asarray(z)
    e_raw = np.asarray(e_raw, float)
    e = np.clip(e_raw, b, 1 - b)
    w = e / (1 - e)
    return {
        "n_clipped": int(((e_raw < b) | (e_raw > 1 - b)).sum()),
        "share_treated_clip_hi": float((e_raw[z == 1] > 1 - b).mean()),
        "ess_controls": float(w[z == 0].sum() ** 2 / (w[z == 0] ** 2).sum()),
    }


def _fallback_dim(z, y, level):
    """F11 ladder, levels 2 and 3."""
    z = np.asarray(z)
    y = np.asarray(y, float)
    n = len(z)
    if level == 3:
        width = float(y.max() - y.min()) if n else 0.0
        return 0.0, width / 1.96, np.zeros(n)
    y1, y0 = y[z == 1], y[z == 0]
    theta = y1.mean() - y0.mean()
    se = np.sqrt(y1.var(ddof=1) / len(y1) + y0.var(ddof=1) / len(y0))
    return theta, se, np.full(n, theta)


def estimate(X, z, y, s, cats):
    """Cross-fitted AIPW-ATT on one dataset (A3.C item 7).

    X: covariate frame (categoricals as category dtype), z: 0/1, y: outcome, s: the `est` seed, cats: categorical columns.
    Returns (result dict, ITE array in input order).
    """
    X = X.reset_index(drop=True)
    z = np.asarray(z).astype(int)
    y = np.asarray(y, float)
    n, n1 = len(z), int(z.sum())
    n0 = n - n1
    res = {"n": n, "n1": n1, "level": 0}
    log = []  # edge cases the spec says are "logged" (audit finding 12); the scripts print them
    if n1 < 200:
        log.append(f"n1 = {n1} < 200")

    reason = ""
    if min(n1, n0) < 2:
        level, reason = 3, f"level 3: n1 = {n1}, n0 = {n0} (< 2)"
    elif min(n1, n0) < 10:
        level, reason = 2, f"level 2: n1 = {n1}, n0 = {n0} (< 10)"
    else:
        level = None
    if level is None:
        try:
            out = _crossfit(X, z, y, s, cats)
            theta, se, se_if = att_from_nuisances(z, y, out[0], out[1], PRIMARY_BOUND)
            if not (np.isfinite(theta) and np.isfinite(se) and np.isfinite(se_if)):
                raise FloatingPointError(f"non-finite estimate (theta={theta}, se={se})")
        except Exception as exc:  # F11: learners failing even with linear candidates, or a non-finite estimate
            warnings.warn(f"cross-fitting failed ({exc!r}); falling back to difference in means")
            level, reason = 2, f"level 2: cross-fitting failed ({type(exc).__name__}: {exc})"
    if level is not None:
        theta, se, ite = _fallback_dim(z, y, level)
        res.update(level=level, satt=theta, se=se, ci_low=theta - 1.96 * se, ci_high=theta + 1.96 * se, se_if=se,
                   n_clipped=0, e_min=np.nan, e_max=np.nan, share_treated_clip_hi=np.nan, ess_controls=np.nan,
                   mean_ite_treated=float(ite[z == 1].mean()) if n1 else np.nan, choices="", min_fold_arm=np.nan,
                   ladder_reason=reason, log="; ".join(log))
        for b in SENS_BOUNDS:
            res[f"satt_b{b}"], res[f"se_b{b}"] = theta, se
        return res, ite

    e_raw, mu0, mu1, choices, min_fold_arm, lin_level, reason = out
    if min_fold_arm < 20:
        log.append(f"a fold has {min_fold_arm} (< 20) units of one arm")
    ite = mu1 - mu0
    res.update(
        level=lin_level, satt=theta, se=se, ci_low=theta - 1.96 * se, ci_high=theta + 1.96 * se, se_if=se_if,
        **overlap_stats(z, e_raw, PRIMARY_BOUND), e_min=float(e_raw.min()), e_max=float(e_raw.max()),
        mean_ite_treated=float(ite[z == 1].mean()), choices=choices, min_fold_arm=min_fold_arm,
        ladder_reason=reason, log="; ".join(log),
    )
    for b in SENS_BOUNDS:
        res[f"satt_b{b}"], res[f"se_b{b}"], _ = att_from_nuisances(z, y, e_raw, mu0, b)
    return res, ite


def _crossfit(X, z, y, s, cats):
    D, num = onehot_design(X, cats)
    e_raw, mu0, mu1 = np.full(len(z), np.nan), np.full(len(z), np.nan), np.full(len(z), np.nan)
    ch = {"e": "", "mu0": "", "mu1": ""}
    splits = list(StratifiedKFold(n_splits=5, shuffle=True, random_state=s).split(np.zeros(len(z)), z))
    # F11 level 1, per file: an arm with < 50 units in ANY outer training sample -> linear only for that nuisance
    n1_tr = min(int(z[tr].sum()) for tr, _ in splits)
    n0_tr = min(int((1 - z[tr]).sum()) for tr, _ in splits)
    linear_only = {"e": min(n1_tr, n0_tr) < MIN_ARM_TRAIN, "mu0": n0_tr < MIN_ARM_TRAIN, "mu1": n1_tr < MIN_ARM_TRAIN}
    reasons = [f"level 1: {k} linear only (an arm < {MIN_ARM_TRAIN} in a training sample)"
               for k, v in linear_only.items() if v]
    min_fold_arm = min(min(int(z[te].sum()), int((1 - z[te]).sum())) for _, te in splits)
    targets = {"e": e_raw, "mu0": mu0, "mu1": mu1}
    for kind in ("e", "mu0", "mu1"):
        k = "e" if kind == "e" else "mu"

        def run_all_folds(lin_only):
            preds, which_all = [], ""
            for tr, te in splits:
                ztr = z[tr]
                rows = {"e": tr, "mu0": tr[ztr == 0], "mu1": tr[ztr == 1]}[kind]
                t = z[rows] if kind == "e" else y[rows]
                m, which = fit_nuisance(k, X.iloc[rows], D.iloc[rows], num, t, s, linear_only=lin_only)
                preds.append((te, m.predict(D.iloc[te] if which == "l" else X.iloc[te])))
                which_all += which
            return preds, which_all

        try:
            preds, which_all = run_all_folds(linear_only[kind])
        except Exception as exc:  # F11 level 1: a learner raised -> linear only for the WHOLE nuisance (audit 7)
            preds, which_all = run_all_folds(True)
            reasons.append(f"level 1: {kind} linear only after {type(exc).__name__}: {exc}")
        for te, pred in preds:
            targets[kind][te] = pred
        ch[kind] = which_all
    level = 1 if reasons else 0
    if np.isnan(e_raw).any() or np.isnan(mu0).any() or np.isnan(mu1).any():
        raise RuntimeError("out-of-fold predictions incomplete")
    choices = "|".join(f"{k}:{v}" for k, v in ch.items())
    return e_raw, mu0, mu1, choices, min_fold_arm, level, "; ".join(reasons)
