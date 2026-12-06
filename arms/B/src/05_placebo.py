"""Task 5b (D10): control-only placebo. In each dev file keep the real controls and their real y, draw a fake treatment
z* ~ Bernoulli(ẽ(x)) with ẽ the out-of-bag RF propensity fitted on the full file, and run the shared estimator.
The true SATT is exactly 0. Writes results/05_placebo.csv (77 rows)."""

import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from aipw import aipw_att, file_seed, prepare_X, summary_row  # noqa: E402
from plant import onehot, rf_propensity  # noqa: E402

OUT = ROOT / "results" / "05_placebo.csv"
MIN_FAKE_TREATED = 50
REDRAW_OFFSET = 100  # plan.md, choice 11


def run_file(path):
    did = path.name.removesuffix(".csv.gz")
    seed = file_seed(did)
    df = pd.read_csv(path)
    z = df["z"].to_numpy(int)
    X = prepare_X(df)  # categories fixed from the full file before keeping the controls
    e_rf = rf_propensity(onehot(df), z, seed)
    c = z == 0
    zs = np.random.default_rng(seed).binomial(1, e_rf[c])
    redrawn = False
    if zs.sum() < MIN_FAKE_TREATED:
        zs = np.random.default_rng(seed + REDRAW_OFFSET).binomial(1, e_rf[c])
        redrawn = True
        print(f"{did}: fewer than {MIN_FAKE_TREATED} fake treated, redrawn -> {zs.sum()}")
    r = aipw_att(X[c].reset_index(drop=True), zs, df["y"].to_numpy(float)[c], seed)
    row = dict(dataset_id=did, truth=0.0, n_controls=int(c.sum()), n_fake_treated=int(zs.sum()), redrawn=redrawn,
               sd_y=float(df["y"][c].std()), **summary_row(r))
    row["covered"] = bool(row["ci_low"] <= 0.0 <= row["ci_high"])
    row["err_std"] = row["theta"] / row["sd_y"]
    return row


def main():
    files = sorted((ROOT / "data" / "raw" / "dev").glob("*.csv.gz"))
    print(f"dev files: {len(files)}")
    with Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox (os.sysconf)
        res = pd.DataFrame(list(ex.map(run_file, files)))
    res.to_csv(OUT, index=False)
    n_nan = int(res.select_dtypes("number").isna().sum().sum())
    print(f"rows written: {len(res)} (77 expected) -> {OUT.relative_to(ROOT)}; NaN cells: {n_nan}; "
          f"redrawn: {int(res.redrawn.sum())}")
    if len(res) != 77 or n_nan:
        sys.exit(1)


if __name__ == "__main__":
    main()
