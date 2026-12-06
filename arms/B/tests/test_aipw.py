"""Task 3 checks for src/aipw.py on small simulated data with known effects and known confounding."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from aipw import aipw_att, clip_propensity, file_seed, prepare_X  # noqa: E402


def simulate(n=3000, tau=None, seed=1, strength=1.0):
    rng = np.random.default_rng(seed)
    x1, x2, x3 = rng.normal(size=(3, n))
    cat = rng.choice(list("abcd"), size=n)
    cat_eff = pd.Series(cat).map({"a": 0.0, "b": 1.0, "c": -1.0, "d": 0.5}).to_numpy()
    e = 1 / (1 + np.exp(-strength * (x1 + 0.5 * cat_eff)))
    z = rng.binomial(1, e)
    tau_i = np.full(n, 2.0) if tau is None else tau(x1, x2)
    y0 = 3 * x1 + x2**2 + 2 * cat_eff + rng.normal(size=n)
    y = y0 + z * tau_i
    df = pd.DataFrame(dict(a=x1, b=x2, c=x3, k=cat))
    return prepare_X(df, cols=["a", "b", "c", "k"]), z, y, tau_i


def test_constant_effect_within_3se():
    X, z, y, tau = simulate()
    naive = y[z == 1].mean() - y[z == 0].mean()
    r = aipw_att(X, z, y, seed=7)
    assert abs(naive - 2.0) > 1.0  # confounding is real
    assert abs(r["theta"] - 2.0) < 3 * r["se"], (r["theta"], r["se"])
    assert r["ci_low"] < r["theta"] < r["ci_high"]


def test_ite_length_and_input_order():
    X, z, y, tau = simulate(tau=lambda a, b: 2.0 + 2.0 * (a > 0), seed=2)
    r = aipw_att(X, z, y, seed=7)
    assert len(r["ite"]) == len(y)
    # ITEs must follow the rows: higher where the true effect is higher, row by row
    assert r["ite"][tau > 3].mean() - r["ite"][tau < 3].mean() > 1.0
    # a permutation of the input permutes the ITEs (same folds would differ, so check correlation with truth)
    assert np.corrcoef(r["ite"], tau)[0, 1] > 0.5


def test_clip_count():
    e = np.array([0.0, 0.005, 0.01, 0.5, 0.99, 0.995, 1.0])
    c, k = clip_propensity(e)
    assert k == 4
    assert c.min() == 0.01 and c.max() == 0.99
    # strong confounding: the estimator's reported clip count equals the count on its own raw ê range
    X, z, y, _ = simulate(strength=6.0, seed=3)
    r = aipw_att(X, z, y, seed=7)
    assert r["n_clipped"] > 0
    assert r["e_min"] < 0.01 or r["e_max"] > 0.99
    assert r["e_hat"].min() >= 0.01 and r["e_hat"].max() <= 0.99
    # clipped units sit exactly on a bound (a raw ê exactly at 0.01 or 0.99 has probability ~0)
    assert r["n_clipped"] == int(((r["e_hat"] == 0.01) | (r["e_hat"] == 0.99)).sum())


def test_seed_reproducible_and_file_seed():
    X, z, y, _ = simulate(n=1500, seed=4)
    a, b = aipw_att(X, z, y, seed=11), aipw_att(X, z, y, seed=11)
    assert a["theta"] == b["theta"] and np.array_equal(a["ite"], b["ite"])
    assert file_seed("037d0a3686") == (20261117 + int("037d0a36", 16)) % 2**31
