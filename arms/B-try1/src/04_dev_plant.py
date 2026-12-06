"""Task 5 (spec decisions 6-10): semi-synthetic plant (77 dev files x 8 cells) and control-only placebo.

Per dev file:
- RF regressor on the real controls -> f0(x) for every row; y(0) = f0 + residuals resampled from the controls' OOB residuals.
- RF classifier on the real z -> OOB propensity e~(x), clipped to [0.01, 0.99]: used by the 'propensity' shape and the placebo.
- tau(x) = s * SD(y(0)) * (1 + 0.5 * g~(x)), g~ standardised over the treated; true SATT = mean of tau over the treated.
- Placebo: real controls only, real y, fake z* ~ Bernoulli(e~); true SATT = 0.
Outputs: results/04_plant_runs.csv (616 rows), results/05_placebo.csv (77 rows).
(The placebo lives here, not in a separate src/05, so both reuse the same RF fits; the output keeps the spec's name.)
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"  # one thread per process: 5x faster than 4 threads (scratch/time_one.py)

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "results/03_plant_spec.json").read_text())
SHAPES, SIZES = SPEC["shapes"], SPEC["sizes"]
RF_PARAMS = dict(n_estimators=500, min_samples_leaf=5, oob_score=True, n_jobs=1)
MIN_FAKE_TREATED = 50


def std(v):
    return (v - v.mean()) / v.std()


def one_file(path):
    t0 = time.time()
    did = path.name.removesuffix(".csv.gz")
    seed = aipw.seed_for(did)
    d = pd.read_csv(path)
    X = aipw.prep_X(d)
    Xd = pd.get_dummies(d[aipw.X_COLS], columns=aipw.CAT_COLS, dtype=float)  # one-hot for the RF only
    z, y = d.z.values.astype(int), d.y.values.astype(float)
    c = z == 0

    rf0 = RandomForestRegressor(**RF_PARAMS, random_state=seed).fit(Xd[c], y[c])
    f0 = rf0.predict(Xd)
    oob_resid = y[c] - rf0.oob_prediction_
    rfe = RandomForestClassifier(**RF_PARAMS, random_state=seed + 1).fit(Xd, z)
    e_plant = np.clip(rfe.oob_decision_function_[:, 1], 0.01, 0.99)

    g_raw = {
        "constant": np.zeros(len(z)),
        "linear": std(d[SPEC["a"]].values) + std(d[SPEC["b"]].values) + std(d[SPEC["c"]].values),
        "threshold": (d[SPEC["a"]].values > np.median(d[SPEC["a"]].values)).astype(float),
        "propensity": np.log(e_plant / (1 - e_plant)),
    }
    rows = []
    for ci, (shape, s) in enumerate([(sh, s) for sh in SHAPES for s in SIZES]):
        rng = np.random.default_rng(seed + 10 + ci)
        y0 = f0 + rng.choice(oob_resid, size=len(z), replace=True)
        sd0 = y0.std()
        g = g_raw[shape]
        gt = np.zeros_like(g) if shape == "constant" else (g - g[z == 1].mean()) / g[z == 1].std()
        tau = s * sd0 * (1 + 0.5 * gt)
        y_obs = y0 + z * tau
        truth = tau[z == 1].mean()
        r = aipw.aipw_att(X, z, y_obs, seed=seed)
        rows.append(dict(dataset_id=did, shape=shape, size=s, truth=truth, sd_y0=sd0, het_sd=tau[z == 1].std(),
                         **{k: v for k, v in r.items() if k != "ite"},
                         ite_corr=np.corrcoef(r["ite"], tau)[0, 1] if shape != "constant" else np.nan,
                         ite_rmse=np.sqrt(np.mean((r["ite"] - tau) ** 2))))

    # Placebo: real controls, real y, fake treatment.
    Xc, yc, ec = X[c].reset_index(drop=True), y[c], e_plant[c]
    redraw = 0
    rng = np.random.default_rng(seed + 100)
    zs = rng.binomial(1, ec)
    if zs.sum() < MIN_FAKE_TREATED:
        redraw = 1
        zs = np.random.default_rng(seed + 101).binomial(1, ec)
    r = aipw.aipw_att(Xc, zs, yc, seed=seed)
    placebo = dict(dataset_id=did, truth=0.0, sd_y=yc.std(), redraw=redraw,
                   **{k: v for k, v in r.items() if k != "ite"})
    print(f"{did} done in {time.time() - t0:.0f}s", flush=True)
    return rows, placebo


PARTS = ROOT / "data/derived/04_parts"

if __name__ == "__main__":
    # Usage: `04_dev_plant.py shard K N` runs files K, K+N, ... (launched N times in parallel from the shell, because the
    # sandbox blocks joblib/multiprocessing); `04_dev_plant.py combine` merges the parts. Per-file seeds make the result
    # independent of the sharding.
    files = sorted((ROOT / "data/raw/dev").glob("*.csv.gz"))
    if sys.argv[1] == "shard":
        k, nsh = int(sys.argv[2]), int(sys.argv[3])
        PARTS.mkdir(parents=True, exist_ok=True)
        for f in files[k::nsh]:
            rows, p = one_file(f)
            did = f.name.removesuffix(".csv.gz")
            pd.DataFrame(rows).to_csv(PARTS / f"plant_{did}.csv", index=False)
            pd.DataFrame([p]).to_csv(PARTS / f"placebo_{did}.csv", index=False)
        sys.exit(0)
    print(f"dev files: {len(files)}; cells per file: {len(SHAPES) * len(SIZES)}", flush=True)
    ids = [f.name.removesuffix(".csv.gz") for f in files]
    missing = [i for i in ids if not (PARTS / f"plant_{i}.csv").exists() or not (PARTS / f"placebo_{i}.csv").exists()]
    if missing:
        raise SystemExit(f"STOP: {len(missing)} files have no parts, e.g. {missing[:3]}")
    plant = pd.concat([pd.read_csv(PARTS / f"plant_{i}.csv") for i in ids], ignore_index=True)
    placebo = pd.concat([pd.read_csv(PARTS / f"placebo_{i}.csv") for i in ids], ignore_index=True)
    plant.to_csv(ROOT / "results/04_plant_runs.csv", index=False)
    placebo.to_csv(ROOT / "results/05_placebo.csv", index=False)
    print(f"plant rows: {len(plant)} (expected {len(files) * 8}); NaN in estimate/se: "
          f"{int(plant[['estimate', 'se']].isna().sum().sum())}")
    print(f"placebo rows: {len(placebo)} (expected {len(files)}); redraws: {int(placebo.redraw.sum())}")
