"""Extra output of this run (plan.md, choice 17): the shared estimator on the real z and y of each dev file.

Seed: seed("est", id, "real", 0) (A3.C item 2). Outputs:
- results/dev_real_estimates.csv: dataset_id, satt, se, ci_low, ci_high, n_clipped (for the comparison with the
  independent implementation);
- results/05b_dev_real_diagnostics.csv: everything else the estimator returns, with the F2 overlap and F3 clip flags;
- data/derived/dev_real_ite/<id>.csv: row, ite (row 1-based in file order).
"""

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import sys  # noqa: E402
import multiprocessing as mp  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from run_real import flags, run_real  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "data" / "raw" / "dev"
ITE = ROOT / "data" / "derived" / "dev_real_ite"


def run_file(path):
    return run_real(path, ITE)


def main():
    files = sorted(DEV.glob("*.csv.gz"))
    print(f"dev files: {len(files)}", flush=True)
    with mp.get_context("spawn").Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox
        df = pd.DataFrame(list(ex.map(run_file, files)))
    for r in df[df.log.fillna("") != ""].itertuples():  # edge cases the spec says are logged
        print(f"logged: {r.dataset_id}: {r.log}")
    print(f"files with a logged edge case: {int((df.log.fillna('') != '').sum())}")
    df = flags(df)  # F2 overlap-limited, F3 clip-sensitive
    bad = ~np.isfinite(df[["satt", "se", "ci_low", "ci_high"]]).all(axis=1) | (df.ci_low > df.ci_high)
    if bad.any():
        sys.exit(f"STOP: non-finite or inverted interval in {df.dataset_id[bad].tolist()}")
    est = df[["dataset_id", "satt", "se", "ci_low", "ci_high", "n_clipped"]].sort_values("dataset_id")
    est.to_csv(ROOT / "results" / "dev_real_estimates.csv", index=False)
    lead = ["dataset_id", "n", "n1", "level", "satt", "se", "se_if", "mean_ite_treated", "overlap_limited",
            "clip_sensitive", "max_clip_shift_in_se"]
    df[lead + [c for c in df.columns if c not in lead]].sort_values("dataset_id").to_csv(
        ROOT / "results" / "05b_dev_real_diagnostics.csv", index=False)
    print(f"rows written: {len(est)}; ladder levels: {df.level.value_counts().to_dict()}; "
          f"overlap-limited: {int(df.overlap_limited.sum())}; clip-sensitive: {int(df.clip_sensitive.sum())}; "
          f"n_clipped > 0: {int((df.n_clipped > 0).sum())}")
    print(est.describe().to_string())


if __name__ == "__main__":
    main()
