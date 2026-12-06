"""Task 8 (spec decision 11): flag measurement files whose conditions fall outside the range of the 77 dev files.

Dev-side features come from a plain estimator run on the real dev files (the placebo and plant use synthetic y), so
src/08 first needs results/08_dev_real.csv: the estimator on the real dev data, made here with the same code.
Features compared: treated share, y mean/SD overall and by arm, share of clipped e, quantiles of e among the treated.
Output: results/08_dev_vs_measure.csv (one row per measurement file, with the features that are out of range).
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "data/derived/08_dev_parts"
FEATURES = ["treated_share", "y_mean", "y_sd", "y_mean_t", "y_mean_c", "y_sd_t", "y_sd_c", "clip_share",
            "e_t_q50", "e_t_q90", "e_t_q99"]


def dev_one(path):
    did = path.name.removesuffix(".csv.gz")
    d = pd.read_csv(path)
    r = aipw.aipw_att(aipw.prep_X(d), d.z.values, d.y.values, seed=aipw.seed_for(did))
    row = dict(dataset_id=did, **{k: v for k, v in r.items() if k != "ite"},
               treated_share=d.z.mean(), y_mean=d.y.mean(), y_sd=d.y.std(),
               y_mean_t=d.y[d.z == 1].mean(), y_mean_c=d.y[d.z == 0].mean(),
               y_sd_t=d.y[d.z == 1].std(), y_sd_c=d.y[d.z == 0].std())
    pd.DataFrame([row]).to_csv(PARTS / f"{did}.csv", index=False)


if __name__ == "__main__":
    files = sorted((ROOT / "data/raw/dev").glob("*.csv.gz"))
    if sys.argv[1] == "shard":
        k, nsh = int(sys.argv[2]), int(sys.argv[3])
        PARTS.mkdir(parents=True, exist_ok=True)
        for f in files[k::nsh]:
            dev_one(f)
        sys.exit(0)
    dev = pd.concat([pd.read_csv(PARTS / f"{f.name.removesuffix('.csv.gz')}.csv", dtype={"dataset_id": str})
                     for f in files], ignore_index=True)
    dev.to_csv(ROOT / "results/08_dev_real.csv", index=False)
    meas = pd.read_csv(ROOT / "results/07_measure_diagnostics.csv", dtype={"dataset_id": str})
    print(f"dev rows: {len(dev)}; measurement rows: {len(meas)}")
    for df in (dev, meas):
        df["clip_share"] = df.n_clip / df.n
    lo, hi = dev[FEATURES].min(), dev[FEATURES].max()
    out = meas[["dataset_id"] + FEATURES].copy()
    out["out_of_range"] = [";".join(f for f in FEATURES if not lo[f] <= r[f] <= hi[f]) for _, r in meas.iterrows()]
    out["flagged"] = out.out_of_range != ""
    out.to_csv(ROOT / "results/08_dev_vs_measure.csv", index=False)
    print(f"flagged measurement files: {int(out.flagged.sum())} of {len(out)}")
    print(out.out_of_range.str.split(";").explode().loc[lambda s: s != ""].value_counts().to_string())
