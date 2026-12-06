"""Task 5a: the semi-synthetic plant on the 77 dev files (spec decisions 6-8, Amendment 1, Amendment 3.2).

Output: results/04_plant_runs.csv, one row per file x cell x draw (expected 1,848). Uses the seeds of
results/03_plant_spec.json, so a row does not depend on run order. Usage: uv run python src/04_dev_plant.py [n_jobs]
"""

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from multiprocessing import Pool

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402
import plant  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def run_file(dataset_id, draws, cov, s_f):
    df = plant.load(dataset_id)
    f0, resid, e_tilde = plant.fit_plant(df, s_f)
    x = aipw.prepare_x(df)
    rows = []
    for u in draws:
        shape, size = u["cell"].rsplit("_", 1)
        y, truth, sd_y0 = plant.plant_draw(df, f0, resid, e_tilde, cov, shape, float(size), u["seed"])
        res = aipw.estimate(x, df.z, y, u["seed"])
        rows.append(dict(dataset_id=dataset_id, cell=u["cell"], shape=shape, size=float(size), draw=u["draw"],
                         seed=u["seed"], truth=truth, sd_y0=sd_y0, **aipw.summary(res)))
    return rows


def main(n_jobs):
    spec = plant.load_spec()
    cov = spec["effect_covariates"]
    by_file = {}
    for u in spec["draw_seeds"]:
        if u["cell"] != "placebo":
            by_file.setdefault(u["dataset_id"], []).append(u)
    print(f"plant: {len(by_file)} files, {sum(map(len, by_file.values()))} draws, effect covariates {cov}")
    t0 = time.time()
    with Pool(n_jobs) as pool:  # stdlib pool: the sandbox blocks the sysconf call of joblib/loky
        out = pool.starmap(run_file, [(i, d, cov, spec["file_seeds"][i]) for i, d in sorted(by_file.items())])
    df = pd.DataFrame([r for rows in out for r in rows])
    df["err_std"] = (df.satt - df.truth) / df.sd_y0
    df["covered"] = (df.ci_low <= df.truth) & (df.truth <= df.ci_high)
    df.to_csv(ROOT / "results/04_plant_runs.csv", index=False)
    print(f"wrote {len(df)} rows in {time.time() - t0:.0f} s; NaN in key columns: "
          f"{int(df[['truth', 'satt', 'se', 'ci_low', 'ci_high']].isna().sum().sum())}")
    print(f"edge cases: runs with a held-out fold arm < 20: {int((df.min_fold_arm < 20).sum())}; "
          f"files with n1 < 200: {df.loc[df.n1 < 200, 'dataset_id'].nunique()}; "
          f"runs with fallback: {int((df.n_fallback > 0).sum())}; limited_overlap runs: {int(df.limited_overlap.sum())}")
    assert len(df) == 1848, len(df)
    assert np.isfinite(df[["truth", "satt", "se", "ci_low", "ci_high"]].to_numpy()).all()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
