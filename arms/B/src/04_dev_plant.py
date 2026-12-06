"""Task 5a (D6-D8): semi-synthetic plant on all 77 dev files x 8 cells (4 shapes x 2 sizes), one draw each.

For each dev file: f₀ and ẽ by random forest (src/plant.py); for each cell, y(0) = f₀ + resampled OOB residuals,
τ(x) by the shape in results/03_plant_spec.json, y = y(0) + z τ; run the shared estimator (src/aipw.py).
Writes results/04_plant_runs.csv (616 rows: file x cell). Per-file results are cached in data/derived/plant/.
"""

import json
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from aipw import aipw_att, file_seed, prepare_X, summary_row  # noqa: E402
from plant import onehot, rf_control_surface, rf_propensity, std  # noqa: E402

SPEC = json.loads((ROOT / "results" / "03_plant_spec.json").read_text())
CACHE = ROOT / "data" / "derived" / "plant"
OUT = ROOT / "results" / "04_plant_runs.csv"
SHAPES = ["constant", "linear", "threshold", "propensity"]
SIZES = SPEC["sizes"]
CELLS = [(sh, s) for sh in SHAPES for s in SIZES]  # cell index 1..8 in this order


def shape_g(shape, df, e_rf):
    a, b, c = (df[SPEC[k]].to_numpy(float) for k in ("a", "b", "c"))
    if shape == "constant":
        return np.zeros(len(df))
    if shape == "linear":
        return std(a) + std(b) + std(c)
    if shape == "threshold":
        return (a > np.median(a)).astype(float)
    if shape == "propensity":
        return np.log(e_rf / (1 - e_rf))
    raise ValueError(shape)


def run_file(path):
    did = path.name.removesuffix(".csv.gz")
    cache = CACHE / f"{did}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    seed = file_seed(did)
    df = pd.read_csv(path)
    z = df["z"].to_numpy(int)
    X, Xoh = prepare_X(df), onehot(df)
    f0, resid, oob_r2 = rf_control_surface(Xoh, z, df["y"], seed)
    e_rf = rf_propensity(Xoh, z, seed)
    rows = []
    for k, (shape, s) in enumerate(CELLS, start=1):
        rng = np.random.default_rng(seed + k)
        y0 = f0 + rng.choice(resid, size=len(df), replace=True)
        sd0 = float(y0.std())
        g = shape_g(shape, df, e_rf)
        gt = np.zeros(len(df))
        if g[z == 1].std() > 0:
            gt = (g - g[z == 1].mean()) / g[z == 1].std()
        tau = s * sd0 * (1 + 0.5 * gt)
        truth = float(tau[z == 1].mean())
        y = y0 + z * tau
        r = aipw_att(X, z, y, seed)
        row = dict(dataset_id=did, cell=k, shape=shape, size=s, truth=truth, sd_y0=sd0,
                   tau_sd_treated=float(tau[z == 1].std()), rf_oob_r2=oob_r2, **summary_row(r))
        row["covered"] = bool(row["ci_low"] <= truth <= row["ci_high"])
        row["err_std"] = (row["theta"] - truth) / sd0
        row["ite_rmse_std"] = float(np.sqrt(np.mean((r["ite"] - tau) ** 2)) / sd0)
        rows.append(row)
    cache.write_text(json.dumps(rows))
    return rows


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    files = sorted((ROOT / "data" / "raw" / "dev").glob("*.csv.gz"))
    print(f"dev files: {len(files)}; cells: {len(CELLS)}")
    with Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox (os.sysconf)
        out = [r for rows in ex.map(run_file, files) for r in rows]
    res = pd.DataFrame(out)
    res.to_csv(OUT, index=False)
    n_nan = int(res.drop(columns=[]).select_dtypes("number").isna().sum().sum())
    print(f"rows written: {len(res)} (77 files x 8 cells expected = 616) -> {OUT.relative_to(ROOT)}; NaN cells: {n_nan}")
    if len(res) != 616 or n_nan:
        sys.exit(1)


if __name__ == "__main__":
    main()
