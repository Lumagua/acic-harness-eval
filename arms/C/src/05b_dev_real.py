"""Extra output of this run (plan.md choice 21): the shared estimator src/aipw.py on the real (X, z, y) of each of the
77 dev files, seed = file seed (decision 14, Amendment 3.2 items 1-2). For the comparison with the second
implementation (`gpt-6.1-terra`) in the next run.

Outputs: results/dev_real_estimates.csv (dataset_id, satt, se, ci_low, ci_high, n_clipped), and
results/05b_dev_real_diagnostics.csv (the same plus overlap, fallback and ITE diagnostics).
Usage: uv run python src/05b_dev_real.py [n_jobs]
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from multiprocessing import Pool

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
COLS = ["dataset_id", "satt", "se", "ci_low", "ci_high", "n_clipped"]


def run_file(path):
    did = path.name.removesuffix(".csv.gz")
    df = pd.read_csv(path)
    assert df.shape == (4802, 60), (did, df.shape)
    res = aipw.estimate(aipw.prepare_x(df), df.z, df.y, aipw.file_seed(did))
    return dict(dataset_id=did, file_seed=aipw.file_seed(did), **aipw.summary(res))


def main(n_jobs):
    files = sorted((ROOT / "data/raw/dev").glob("*.csv.gz"))
    print(f"dev real run: {len(files)} files")
    with Pool(n_jobs) as pool:  # stdlib pool: the sandbox blocks the sysconf call of joblib/loky
        out = pd.DataFrame(pool.map(run_file, files))
    vals = out[["satt", "se", "ci_low", "ci_high"]].to_numpy()
    assert len(out) == 77 and np.isfinite(vals).all() and (out.se >= 0).all() and (out.ci_low <= out.ci_high).all()
    out[COLS].to_csv(ROOT / "results/dev_real_estimates.csv", index=False)
    out.to_csv(ROOT / "results/05b_dev_real_diagnostics.csv", index=False)
    print(f"wrote {len(out)} rows; all finite; ci_low <= ci_high in all; "
          f"files with clipping: {int((out.n_clipped > 0).sum())}; limited_overlap: {int(out.limited_overlap.sum())}; "
          f"fallbacks: {int(out.n_fallback.sum())}; min held-out fold arm: {out.min_fold_arm.min()}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
