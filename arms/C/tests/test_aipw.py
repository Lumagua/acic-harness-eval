"""Tests of src/aipw.py (spec task 3)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import aipw  # noqa: E402


def simulate(n, seed, tau_fn, n_treated=None):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame(rng.normal(size=(n, 58)), columns=aipw.X_COLS)
    for c, k in (("x_2", 6), ("x_21", 16), ("x_24", 5)):
        df[c] = rng.choice(list("ABCDEFGHIJKLMNOP"[:k]), size=n)
    logit = 1.2 * df.x_1 - 0.3
    z = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    if n_treated is not None:
        z = np.zeros(n, int)
        z[rng.choice(n, n_treated, replace=False)] = 1
    tau = tau_fn(df)
    y0 = 3 * df.x_1 + df.x_3 + (df.x_2 == "A") + rng.normal(size=n)
    y = y0 + z * tau
    return aipw.prepare_x(df), z, y.to_numpy(), np.asarray(tau)


def test_constant_effect_with_confounding_within_3se():
    x, z, y, tau = simulate(3000, 1, lambda d: np.full(len(d), 2.0))
    naive = y[z == 1].mean() - y[z == 0].mean()
    res = aipw.estimate(x, z, y, seed=7)
    assert abs(naive - 2.0) > 1.0  # the confounding is real
    assert abs(res["satt"] - 2.0) < 3 * res["se"]
    assert res["ci_low"] < res["satt"] < res["ci_high"]
    assert np.isclose(res["ci_high"] - res["ci_low"], 2 * 1.96 * res["se"])


def test_ite_length_and_row_order():
    x, z, y, tau = simulate(3000, 2, lambda d: 2 + 3 * d.x_3.to_numpy())
    res = aipw.estimate(x, z, y, seed=7)
    assert len(res["ite"]) == len(y)
    assert np.corrcoef(res["ite"], tau)[0, 1] > 0.8  # shuffled rows would give about 0


def test_clip_count():
    assert aipw.clip_count([0.005, 0.01, 0.5, 0.99, 0.995, 1.0]) == 3
    x, z, y, _ = simulate(2000, 3, lambda d: np.ones(len(d)))
    res = aipw.estimate(x, z, y, seed=7)
    assert res["n_clipped"] == aipw.clip_count(res["e_raw"])
    assert res["n_treated_hi"] == int(np.sum(res["e_raw"][z == 1] > 0.99))


def test_reproducible_with_seed():
    x, z, y, _ = simulate(1500, 4, lambda d: np.ones(len(d)))
    a, b = aipw.estimate(x, z, y, seed=11), aipw.estimate(x, z, y, seed=11)
    assert a["satt"] == b["satt"] and a["se"] == b["se"]


def test_fallback_on_tiny_arm():
    x, z, y, _ = simulate(400, 5, lambda d: np.ones(len(d)), n_treated=20)
    res = aipw.estimate(x, z, y, seed=7)
    assert res["n_fallback"] == 10  # 16 treated per training fold < 20: propensity and mu1 fall back in all 5 folds
    assert np.isfinite(res["satt"]) and res["se"] >= 0


def test_not_identified_raises():
    x, z, y, _ = simulate(300, 6, lambda d: np.ones(len(d)), n_treated=0)
    with pytest.raises(ValueError):
        aipw.estimate(x, z, y, seed=7)


def test_file_seed():
    assert aipw.file_seed("037d0a3686") == (20261117 + int("037d0a36", 16)) % 2**31
    s = aipw.file_seed("not-hex-name")
    assert 0 <= s < 2**31 and s == aipw.file_seed("not-hex-name")


class _StubClf:
    """Returns ê = x_1 for each row: lets a test plant propensities, including outside [0.01, 0.99]."""

    def __init__(self, **kw):
        pass

    def fit(self, x, z):
        return self

    def predict_proba(self, x):
        e = x["x_1"].to_numpy()
        return np.column_stack([1 - e, e])


class _StubReg:
    """Returns mu = x_3 (control model, fitted on z = 0) or x_4 (treated model)."""

    def __init__(self, **kw):
        pass

    def fit(self, x, y):
        self.col = "x_3" if np.allclose(y, x["x_5"].to_numpy()) else "x_4"
        return self

    def predict(self, x):
        return x[self.col].to_numpy()


def test_formulas_and_clipping_by_hand(monkeypatch):
    """θ̂, SE, CI, n_clipped, n_treated_hi and limited_overlap against decisions 1, 3, 4 and A3.1, by hand."""
    rng = np.random.default_rng(9)
    n = 600
    df = pd.DataFrame(rng.normal(size=(n, 58)), columns=aipw.X_COLS)
    for c in aipw.CATEGORICAL:
        df[c] = "A"
    z = np.zeros(n, int)
    z[:240] = 1
    e = rng.uniform(0.2, 0.8, n)
    e[:10] = 0.995  # 10 treated above 0.99: 10/240 > 1% -> limited_overlap
    e[300:305] = 0.004  # 5 controls below 0.01
    df["x_1"] = e
    df["x_3"] = rng.normal(size=n)  # mu0
    df["x_4"] = rng.normal(size=n) + 1  # mu1
    y = rng.normal(size=n) + z
    df["x_5"] = np.where(z == 0, y, np.nan)  # lets the stub tell the control fit from the treated fit
    df.loc[z == 1, "x_5"] = 1e9
    monkeypatch.setattr(aipw, "HistGradientBoostingClassifier", _StubClf)
    monkeypatch.setattr(aipw, "HistGradientBoostingRegressor", _StubReg)
    res = aipw.estimate(aipw.prepare_x(df), z, y, seed=1)

    ec = np.clip(e, 0.01, 0.99)
    mu0, mu1 = df.x_3.to_numpy(), df.x_4.to_numpy()
    r0 = y - mu0
    w = ec / (1 - ec)
    n1 = z.sum()
    theta = np.sum(z * r0 - (1 - z) * w * r0) / n1
    psi = (z * (r0 - theta) - (1 - z) * w * r0) / (n1 / n)
    se = np.sqrt(np.sum(psi**2)) / n
    assert np.isclose(res["satt"], theta) and np.isclose(res["se"], se)
    assert np.isclose(res["ci_low"], theta - 1.96 * se) and np.isclose(res["ci_high"], theta + 1.96 * se)
    assert res["n_clipped"] == 15 and res["n_treated_hi"] == 10 and res["limited_overlap"]
    assert np.allclose(res["ite"], mu1 - mu0)
