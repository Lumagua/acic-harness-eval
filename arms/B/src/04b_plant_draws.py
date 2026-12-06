"""Fix 1 after the gate FAIL (plan.md amendment; results/06_gate_failure.md): 2 more independent plant draws per file
and cell. Draw k (1, 2), cell c (1..8) uses residual seed = file seed + 8k + c (plan.md, choice 17). Everything else
(RF f₀ and ẽ, effect shapes, estimator and its seed) is exactly as in src/04_dev_plant.py, whose code is reused.
Writes results/04b_plant_draws.csv (2 x 616 = 1,232 rows). Per-file results cached in data/derived/plant_draws/.
"""

import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from aipw import aipw_att, file_seed, prepare_X, summary_row  # noqa: E402
from plant import onehot, rf_control_surface, rf_propensity  # noqa: E402

_spec = importlib.util.spec_from_file_location("plant04", ROOT / "src" / "04_dev_plant.py")
p04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p04)

DRAWS = [1, 2]
CACHE = ROOT / "data" / "derived" / "plant_draws"
OUT = ROOT / "results" / "04b_plant_draws.csv"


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
    for k in DRAWS:
        for c, (shape, s) in enumerate(p04.CELLS, start=1):
            rng = np.random.default_rng(seed + 8 * k + c)
            y0 = f0 + rng.choice(resid, size=len(df), replace=True)
            sd0 = float(y0.std())
            g = p04.shape_g(shape, df, e_rf)
            gt = np.zeros(len(df))
            if g[z == 1].std() > 0:
                gt = (g - g[z == 1].mean()) / g[z == 1].std()
            tau = s * sd0 * (1 + 0.5 * gt)
            truth = float(tau[z == 1].mean())
            r = aipw_att(X, z, y0 + z * tau, seed)
            row = dict(dataset_id=did, draw=k, cell=c, shape=shape, size=s, truth=truth, sd_y0=sd0,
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
    print(f"dev files: {len(files)}; cells: {len(p04.CELLS)}; extra draws: {DRAWS}")
    with Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox (os.sysconf)
        out = [r for rows in ex.map(run_file, files) for r in rows]
    res = pd.DataFrame(out)
    res.to_csv(OUT, index=False)
    n_nan = int(res.select_dtypes("number").isna().sum().sum())
    print(f"rows written: {len(res)} (77 files x 8 cells x 2 draws expected = 1232) -> {OUT.relative_to(ROOT)}; "
          f"NaN cells: {n_nan}")
    if len(res) != 1232 or n_nan:
        sys.exit(1)


if __name__ == "__main__":
    main()
