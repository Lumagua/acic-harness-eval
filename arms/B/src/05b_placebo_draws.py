"""Fix 1 after the gate FAIL (plan.md amendment): 2 more independent placebo draws per dev file. Draw k (1, 2) uses
z* seed = file seed + 100(k+1), i.e. +200 and +300, with a redraw at that seed + 50 if z* gives < 50 fake treated
(plan.md, choice 17). Everything else is as in src/05_placebo.py. Writes results/05b_placebo_draws.csv (154 rows)."""

import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from aipw import aipw_att, file_seed, prepare_X, summary_row  # noqa: E402
from plant import onehot, rf_propensity  # noqa: E402

DRAWS = [1, 2]
MIN_FAKE_TREATED = 50
OUT = ROOT / "results" / "05b_placebo_draws.csv"


def run_file(path):
    did = path.name.removesuffix(".csv.gz")
    seed = file_seed(did)
    df = pd.read_csv(path)
    z = df["z"].to_numpy(int)
    X = prepare_X(df)
    e_rf = rf_propensity(onehot(df), z, seed)
    c = z == 0
    y = df["y"].to_numpy(float)[c]
    rows = []
    for k in DRAWS:
        zseed = seed + 100 * (k + 1)
        zs = np.random.default_rng(zseed).binomial(1, e_rf[c])
        redrawn = False
        if zs.sum() < MIN_FAKE_TREATED:
            zs = np.random.default_rng(zseed + 50).binomial(1, e_rf[c])
            redrawn = True
            print(f"{did} draw {k}: fewer than {MIN_FAKE_TREATED} fake treated, redrawn -> {zs.sum()}")
        r = aipw_att(X[c].reset_index(drop=True), zs, y, seed)
        row = dict(dataset_id=did, draw=k, truth=0.0, n_controls=int(c.sum()), n_fake_treated=int(zs.sum()),
                   redrawn=redrawn, sd_y=float(df["y"][c].std()), **summary_row(r))
        row["covered"] = bool(row["ci_low"] <= 0.0 <= row["ci_high"])
        row["err_std"] = row["theta"] / row["sd_y"]
        rows.append(row)
    return rows


def main():
    files = sorted((ROOT / "data" / "raw" / "dev").glob("*.csv.gz"))
    print(f"dev files: {len(files)}; extra draws: {DRAWS}")
    with Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox (os.sysconf)
        res = pd.DataFrame([r for rows in ex.map(run_file, files) for r in rows])
    res.to_csv(OUT, index=False)
    n_nan = int(res.select_dtypes("number").isna().sum().sum())
    print(f"rows written: {len(res)} (154 expected) -> {OUT.relative_to(ROOT)}; NaN cells: {n_nan}; "
          f"redrawn: {int(res.redrawn.sum())}")
    if len(res) != 154 or n_nan:
        sys.exit(1)


if __name__ == "__main__":
    main()
