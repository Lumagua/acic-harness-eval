"""Tests for src/aipw.py (spec, task 3; Amendment 3 F1, F9, F11)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import aipw  # noqa: E402


def simulate(n=2000, seed=1, tau_fn=lambda x: 2.0):
    rng = np.random.default_rng(seed)
    X = pd.DataFrame({f"x_{j}": rng.normal(size=n) for j in range(1, 6)})
    X["x_c"] = pd.Categorical(rng.choice(["a", "b", "c"], size=n), categories=["a", "b", "c"])
    lin = 0.8 * X.x_1 - 0.5 * X.x_2 + 0.5 * (X.x_c == "b")
    e = 1 / (1 + np.exp(-lin))
    z = (rng.random(n) < e).astype(int)
    y0 = 2 * X.x_1 + np.sin(2 * X.x_2) + (X.x_c == "c") + rng.normal(size=n)  # confounded through x_1, x_2, x_c
    tau = np.asarray(tau_fn(X), float) * np.ones(n)
    y = y0 + z * tau
    return X, z.to_numpy() if hasattr(z, "to_numpy") else z, y.to_numpy(), tau


def test_constant_effect_within_3_se():
    X, z, y, tau = simulate()
    truth = tau[z == 1].mean()
    naive = y[z == 1].mean() - y[z == 0].mean()
    assert abs(naive - truth) > 0.5  # the confounding is real
    res, ite = aipw.estimate(X, z, y, 123, ["x_c"])
    assert abs(res["satt"] - truth) < 3 * res["se"]
    assert res["ci_low"] <= res["satt"] <= res["ci_high"]


def test_ite_length_and_input_order():
    X, z, y, tau = simulate(tau_fn=lambda X: 1 + 2 * (X.x_3 > 0))
    res, ite = aipw.estimate(X, z, y, 7, ["x_c"])
    assert len(ite) == len(y)
    assert np.corrcoef(ite, tau)[0, 1] > 0.7  # row i of the ITE vector belongs to row i of the input
    assert np.isclose(res["mean_ite_treated"], ite[z == 1].mean())


def test_clip_count_and_sensitivity_columns():
    X, z, y, _ = simulate(n=600)
    res, _ = aipw.estimate(X, z, y, 3, ["x_c"])
    assert res["n_clipped"] >= 0 and all(f"satt_b{b}" in res for b in aipw.SENS_BOUNDS)
    # the estimator's own overlap statistics on known propensities
    z = np.array([1, 1, 1, 0, 0, 0, 0])
    e_raw = np.array([0.001, 0.995, 0.9999, 0.5, 0.99, 0.005, 0.2])
    st = aipw.overlap_stats(z, e_raw)
    assert st["n_clipped"] == 4  # 0.001, 0.995, 0.9999, 0.005; 0.99 is on the bound, not clipped
    assert np.isclose(st["share_treated_clip_hi"], 2 / 3)
    w = np.array([1.0, 0.99 / 0.01, 0.01 / 0.99, 0.25])
    assert np.isclose(st["ess_controls"], w.sum() ** 2 / (w ** 2).sum())


def test_formulas_by_hand():
    z = np.array([1, 1, 0, 0, 0])
    y = np.array([3.0, 5.0, 1.0, 2.0, 0.0])
    e = np.array([0.6, 0.5, 0.5, 0.2, 0.995])
    mu0 = np.array([1.0, 2.0, 1.5, 1.5, 0.5])
    theta, se, se_if = aipw.att_from_nuisances(z, y, e, mu0, 0.01)
    ec = np.clip(e, 0.01, 0.99)
    w = ec / (1 - ec)
    r = y - mu0
    th = ((2.0 + 3.0) - (w[2] * r[2] + w[3] * r[3] + w[4] * r[4])) / 2
    assert np.isclose(theta, th)
    assert np.isclose(se ** 2, sum(ec[i] / (1 - ec[i]) ** 2 * r[i] ** 2 for i in (2, 3, 4)) / 4)
    psi = (z * (r - th) - (1 - z) * w * r) / (2 / 5)
    assert np.isclose(se_if ** 2, (psi ** 2).sum() / 25)


def test_f1_variance_covers_where_old_one_does_not():
    """The counterexample of finding 1: random treatment, noisy Y(0), constant Y(1); oracle nuisances."""
    rng = np.random.default_rng(0)
    n, reps, cov_new, cov_old = 1000, 400, 0, 0
    for _ in range(reps):
        z = (rng.random(n) < 0.5).astype(int)
        y0 = rng.normal(size=n)
        y1 = np.full(n, 1.0)
        y = np.where(z == 1, y1, y0)
        truth = (y1 - y0)[z == 1].mean()
        theta, se, se_if = aipw.att_from_nuisances(z, y, np.full(n, 0.5), np.zeros(n))
        cov_new += abs(theta - truth) <= 1.96 * se
        cov_old += abs(theta - truth) <= 1.96 * se_if
    assert 0.92 <= cov_new / reps <= 0.98
    assert cov_old / reps < 0.90


def test_seed_is_deterministic_and_distinct():
    assert aipw.seed("est", "abc", "real", 0) == aipw.seed("est", "abc", "real", 0)
    assert aipw.seed("est", "abc", "real", 0) != aipw.seed("draw", "abc", "real", 0)
    assert 0 <= aipw.seed("x", "y") < 2 ** 31


def test_ladder_small_arms():
    X, z, y, _ = simulate(n=300)
    z = z.copy()
    z[:] = 0
    z[:5] = 1  # n1 = 5 -> level 2, difference in means
    res, ite = aipw.estimate(X, z, y, 1, ["x_c"])
    assert res["level"] == 2 and np.isfinite(res["satt"]) and np.allclose(ite, res["satt"])
    assert res["se_if"] == res["se"]  # fallback A of F11 stays finite
    z[:] = 0
    z[0] = 1  # n1 = 1 -> level 3, not supported
    res, ite = aipw.estimate(X, z, y, 1, ["x_c"])
    assert res["level"] == 3 and res["satt"] == 0 and res["ci_low"] <= 0 <= res["ci_high"]


def test_level1_linear_only_when_an_arm_is_small():
    X, z, y, _ = simulate(n=400)
    z = z.copy()
    z[:] = 0
    z[:40] = 1  # n1 = 40 -> fewer than 50 treated in every outer training sample
    res, ite = aipw.estimate(X, z, y, 2, ["x_c"])
    assert res["level"] == 1 and "mu1:lllll" in res["choices"] and np.isfinite(res["satt"])


def test_reproducible():
    X, z, y, _ = simulate(n=500)
    a, ia = aipw.estimate(X, z, y, 11, ["x_c"])
    b, ib = aipw.estimate(X, z, y, 11, ["x_c"])
    assert a["satt"] == b["satt"] and np.array_equal(ia, ib)


def test_learner_error_switches_whole_nuisance_to_linear(monkeypatch):
    """Audit finding 7: an error in one fold makes the whole nuisance linear-only, with a ladder_reason."""
    X, z, y, _ = simulate(n=600)
    calls = {"n": 0}
    orig = aipw._HGB.fit

    def flaky(self, X_, t, _num=None):
        if self.kind == "mu":
            calls["n"] += 1
            if calls["n"] == 3:  # fails once, in a later fold of mu0
                raise ValueError("boom")
        return orig(self, X_, t, _num)

    monkeypatch.setattr(aipw._HGB, "fit", flaky)
    res, _ = aipw.estimate(X, z, y, 5, ["x_c"])
    assert res["level"] == 1
    assert "mu0:lllll" in res["choices"]
    assert "mu0 linear only after ValueError" in res["ladder_reason"]


def test_ladder_reason_and_log():
    X, z, y, _ = simulate(n=600)
    res, _ = aipw.estimate(X, z, y, 5, ["x_c"])
    assert res["level"] == 0 and res["ladder_reason"] == ""
    assert res["log"] == ""  # n1 = 314 >= 200 and every fold has >= 20 of each arm: nothing to log
    z2 = z.copy()
    z2[:] = 0
    z2[:5] = 1
    res2, _ = aipw.estimate(X, z2, y, 1, ["x_c"])
    assert res2["ladder_reason"].startswith("level 2") and "n1 = 5 < 200" in res2["log"]
