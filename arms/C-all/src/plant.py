"""Shared plant pieces (spec decisions 7-8, 10; Amendment 3 F5, A3.C items 4-6). Imported by src/04 and src/05.

The per-file forests are fitted once on the real data and cached in data/derived/plant/<dataset_id>.npz.
"""

import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from aipw import onehot_design, read_file, seed

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "derived" / "plant"
SPEC = json.loads((ROOT / "results" / "03_plant_spec.json").read_text())


def forests(path):
    """f₀ for every row, OOB control residuals r (controls in file order), and the OOB RF propensity ẽ clipped."""
    ds = path.name.removesuffix(".csv.gz")
    f = CACHE / f"{ds}.npz"
    if f.exists():
        c = np.load(f)
        return c["f0"], c["r"], c["e_tilde"]
    d, covs, cats = read_file(path)
    D, _ = onehot_design(d[covs], cats)
    z, y = d["z"].to_numpy(), d["y"].to_numpy(float)
    c0 = z == 0
    rf = RandomForestRegressor(n_estimators=500, min_samples_leaf=5, max_features=1.0, bootstrap=True, oob_score=True,
                               random_state=seed("plant_f0", ds, "-", 0), n_jobs=1).fit(D[c0], y[c0])
    f0 = rf.predict(D)
    r = y[c0] - rf.oob_prediction_
    rc = RandomForestClassifier(n_estimators=500, min_samples_leaf=5, max_features="sqrt", bootstrap=True,
                                oob_score=True, random_state=seed("plant_e", ds, "-", 0), n_jobs=1).fit(D, z)
    e = rc.oob_decision_function_[:, 1].copy()
    miss = rc.oob_decision_function_.sum(axis=1) == 0  # sklearn returns 0, not NaN, for rows with no OOB tree
    if miss.any():
        e[miss] = rc.predict_proba(D[miss])[:, 1]
    e = np.clip(e, 0.01, 0.99)
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{ds}.{np.random.default_rng().integers(1 << 30)}.tmp.npz"
    np.savez(tmp, f0=f0, r=r, e_tilde=e, n_oob_missing=int(miss.sum()))
    tmp.replace(f)  # atomic, so two processes never read a half-written cache
    return f0, r, e


def _std_treated(v, t):
    sd = v[t].std()
    return (v - v[t].mean()) / sd if sd > 0 else np.zeros_like(v)


def plant_outcome(d, f0, r, e_tilde, cell, rng):
    """One plant draw (A3.C item 5). Returns (y, truth SATT, SD(y(0)))."""
    z = d["z"].to_numpy()
    t = z == 1
    n, n0 = len(z), len(r)
    eps = r[rng.integers(0, n0, size=n)]
    u = np.log(e_tilde / (1 - e_tilde))
    ubar = (u - u.mean()) / u.std()
    if cell.startswith("S-"):
        shape, s = "constant", 1.0
        base = f0.copy()
        if cell in ("S-extrap", "S-both"):
            q = np.percentile(ubar[z == 0], 90)
            base = base + f0.std() * np.maximum(0.0, ubar - q)
        if cell in ("S-hetero", "S-both"):
            sigma = np.exp(ubar / 2) / np.sqrt(np.mean(np.exp(ubar)))
            eps = sigma * eps
        y0 = base + eps
    else:
        shape, s = cell.rsplit("_", 1)
        s = float(s)
        y0 = f0 + eps
    if shape == "constant":
        g = np.zeros(n)
    elif shape == "linear":
        g = sum(_std_treated(d[SPEC[k]].to_numpy(float), t) for k in ("a", "b", "c"))
    elif shape == "threshold":
        a = d[SPEC["a"]].to_numpy(float)
        g = (a > np.median(a)).astype(float)
    elif shape == "propensity":
        g = u
    else:
        raise ValueError(cell)
    sd0 = y0.std()
    tau = s * sd0 * (1 + _std_treated(g, t) / 2)
    y = y0 + z * tau
    return y, float(tau[t].mean()), float(sd0)
