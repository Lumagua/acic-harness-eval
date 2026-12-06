"""Tests for src/aipw.py (spec task 3)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import aipw  # noqa: E402


def simulate(n=3000, seed=1, hetero=False):
    rng = np.random.default_rng(seed)
    x1, x2 = rng.normal(size=n), rng.normal(size=n)
    g = rng.choice(list("ABC"), size=n)
    X = pd.DataFrame({"x1": x1, "x2": x2, "g": pd.Categorical(g, categories=list("ABC"))})
    lin = 0.8 * x1 - 0.5 * x2 + 0.5 * (g == "B")
    z = rng.binomial(1, 1 / (1 + np.exp(-lin)))
    tau = 2.0 + (1.0 * x1 if hetero else 0.0)
    y0 = 1.5 * x1 + x2**2 + 1.0 * (g == "C") + rng.normal(size=n)
    y = y0 + z * tau
    tau = np.broadcast_to(tau, (n,)).astype(float)
    return X, z, y, tau


def test_constant_effect_within_3se():
    X, z, y, tau = simulate()
    r = aipw.aipw_att(X, z, y, seed=7)
    assert abs(r["estimate"] - 2.0) < 3 * r["se"], r


def test_heterogeneous_satt_within_3se():
    X, z, y, tau = simulate(hetero=True, seed=2)
    truth = tau[z == 1].mean()
    r = aipw.aipw_att(X, z, y, seed=7)
    assert abs(r["estimate"] - truth) < 3 * r["se"], (r["estimate"], truth, r["se"])


def test_ite_length_and_order():
    X, z, y, tau = simulate(hetero=True, seed=3)
    r = aipw.aipw_att(X, z, y, seed=7)
    assert len(r["ite"]) == len(z)
    # input order is kept: ITEs track the true effect unit by unit
    assert np.corrcoef(r["ite"], tau)[0, 1] > 0.7


def test_clip_count():
    e, k = aipw.clip_propensity(np.array([0.001, 0.5, 0.995, 0.99, 0.01]))
    assert k == 2
    assert e.min() == 0.01 and e.max() == 0.99


def test_att_formula_matches_hand_computation():
    z = np.array([1, 1, 0, 0])
    y = np.array([3.0, 5.0, 1.0, 2.0])
    m0 = np.array([1.0, 2.0, 1.5, 1.5])
    e = np.array([0.5, 0.5, 0.5, 0.2])
    theta, se = aipw.att_from_nuisances(z, y, e, m0)
    # treated residuals: 2, 3 -> 5; control weighted residuals: 1*(-0.5) + 0.25*(0.5) = -0.375
    assert np.isclose(theta, (5 + 0.375) / 2)


def test_seed_for():
    assert aipw.seed_for("00860c5153") == (aipw.GLOBAL_SEED + 0x00860c51) % 2**31
