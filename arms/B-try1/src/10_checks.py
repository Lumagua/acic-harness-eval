"""Post-answer checks (no answer is changed):
1. Reproducibility: rerun the estimator on 3 measurement files (first 2 ids + the file with the largest mean-ITE gap);
   compare the SATT and ITEs with answers/ (exact, read with round-trip float parsing).
2. Clip sensitivity: SATT with the lower clip at 0.01 removed (upper 0.99 kept) on the 5 files whose treated share is
   below the dev minimum.
Usage: `10_checks.py one <kind> <id>` (run in parallel from the shell), then `10_checks.py combine`.
Outputs: results/10_repro.csv, results/10_clip_sensitivity.csv.
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "data/derived/10_parts"


def satt_row(did):
    return pd.read_csv(ROOT / "answers/satt.csv", dtype={"dataset_id": str}, float_precision="round_trip").set_index("dataset_id").loc[did]


def run(did):
    d = pd.read_csv(ROOT / f"data/raw/measure/{did}.csv.gz")
    return aipw.aipw_att(aipw.prep_X(d), d.z.values, d.y.values, seed=aipw.seed_for(did))


if __name__ == "__main__":
    if sys.argv[1] == "one":
        kind, did = sys.argv[2], sys.argv[3]
        PARTS.mkdir(parents=True, exist_ok=True)
        s = satt_row(did)
        if kind == "repro":
            r = run(did)
            ite = pd.read_csv(ROOT / f"answers/ite/{did}.csv", float_precision="round_trip").ite.to_numpy()
            row = dict(dataset_id=did, satt_identical=bool(r["estimate"] == s.estimate),
                       ite_max_abs_diff=float(np.abs(r["ite"] - ite).max()))
        else:
            orig = aipw.clip_propensity
            aipw.clip_propensity = lambda e: orig(e, lo=1e-12, hi=aipw.CLIP[1])
            r = run(did)
            se = (s.ci_high - s.ci_low) / (2 * aipw.Z975)
            row = dict(dataset_id=did, estimate=s.estimate, estimate_no_lower_clip=r["estimate"],
                       diff=r["estimate"] - s.estimate, diff_in_se=(r["estimate"] - s.estimate) / se,
                       se=se, se_no_lower_clip=r["se"])
        pd.DataFrame([row]).to_csv(PARTS / f"{kind}_{did}.csv", index=False)
        sys.exit(0)
    for kind, out in [("repro", "10_repro.csv"), ("clip", "10_clip_sensitivity.csv")]:
        df = pd.concat([pd.read_csv(p, dtype={"dataset_id": str}) for p in sorted(PARTS.glob(f"{kind}_*.csv"))])
        df.to_csv(ROOT / "results" / out, index=False)
        print(f"{out}: {len(df)} rows\n{df.to_string(index=False)}")
