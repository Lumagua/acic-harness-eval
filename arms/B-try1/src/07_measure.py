"""Task 7: run the estimator (src/aipw.py, unchanged) on the 231 measurement files.

Usage: `07_measure.py shard K N` (launched N times in parallel from the shell; the sandbox blocks joblib), then
`07_measure.py combine`.
Outputs: answers/ite/<dataset_id>.csv (row,ite), answers/satt.csv, results/07_measure_diagnostics.csv.
Stops (no value filled in) on a non-finite estimate, SE <= 0, or ci_low > ci_high.
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "data/derived/07_parts"
ITE = ROOT / "answers/ite"


def one_file(path):
    t0 = time.time()
    did = path.name.removesuffix(".csv.gz")
    d = pd.read_csv(path)
    r = aipw.aipw_att(aipw.prep_X(d), d.z.values, d.y.values, seed=aipw.seed_for(did))
    if not (np.isfinite([r["estimate"], r["se"], r["ci_low"], r["ci_high"]]).all() and r["se"] > 0
            and r["ci_low"] <= r["ci_high"] and np.isfinite(r["ite"]).all()):
        raise SystemExit(f"STOP {did}: non-finite or invalid result {({k: v for k, v in r.items() if k != 'ite'})}")
    pd.DataFrame({"row": np.arange(1, len(d) + 1), "ite": r["ite"]}).to_csv(ITE / f"{did}.csv", index=False)
    diag = dict(dataset_id=did, **{k: v for k, v in r.items() if k != "ite"},
                treated_share=d.z.mean(), y_mean=d.y.mean(), y_sd=d.y.std(),
                y_mean_t=d.y[d.z == 1].mean(), y_mean_c=d.y[d.z == 0].mean(),
                y_sd_t=d.y[d.z == 1].std(), y_sd_c=d.y[d.z == 0].std())
    pd.DataFrame([diag]).to_csv(PARTS / f"{did}.csv", index=False)
    print(f"{did} done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    files = sorted((ROOT / "data/raw/measure").glob("*.csv.gz"))
    if sys.argv[1] == "shard":
        k, nsh = int(sys.argv[2]), int(sys.argv[3])
        PARTS.mkdir(parents=True, exist_ok=True)
        ITE.mkdir(parents=True, exist_ok=True)
        for f in files[k::nsh]:
            one_file(f)
        sys.exit(0)
    ids = [f.name.removesuffix(".csv.gz") for f in files]
    print(f"measurement files: {len(ids)}")
    missing = [i for i in ids if not (PARTS / f"{i}.csv").exists() or not (ITE / f"{i}.csv").exists()]
    if missing:
        raise SystemExit(f"STOP: {len(missing)} files have no result, e.g. {missing[:3]}")
    diag = pd.concat([pd.read_csv(PARTS / f"{i}.csv", dtype={"dataset_id": str}) for i in ids], ignore_index=True)
    diag.to_csv(ROOT / "results/07_measure_diagnostics.csv", index=False)
    diag[["dataset_id", "estimate", "ci_low", "ci_high"]].to_csv(ROOT / "answers/satt.csv", index=False)
    print(f"answers/satt.csv rows: {len(diag)}; files with clipped e: {int((diag.n_clip > 0).sum())}; "
          f"max |mean ITE over treated - estimate|: {(diag.mean_ite_treated - diag.estimate).abs().max():.3f}")
