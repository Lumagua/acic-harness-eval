"""How much does the frozen estimator of arm B move when only its random seed changes? (T11, TOLERANCE of
prompts/arm_C_build2.md, 18/11.)

Runs B's `src/aipw.py` at tag b-freeze, read-only, on the 77 development files of the agent data, with K seeds per file
(the D14 file seed plus k * 1000). It uses no truth: only the estimate and the SE. Two correct implementations of the
same spec differ at least by this much, because their folds and boosting draws differ.

  ~/acic-arms/B/.venv/bin/python calibrate_tolerance.py [K]   ->  calibration/seed_spread.csv and a summary
"""

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

B_SRC = Path.home() / "acic-arms" / "B" / "src"
sys.path.insert(0, str(B_SRC))
from aipw import aipw_att, file_seed, prepare_X  # noqa: E402

HERE = Path(__file__).resolve().parent
DEV = HERE / "agent_data" / "dev"
OUT = HERE / "calibration"


def run(args):
    path, k = args
    did = path.name.removesuffix(".csv.gz")
    df = pd.read_csv(path)
    r = aipw_att(prepare_X(df), df["z"], df["y"], file_seed(did) + 1000 * k)
    return {"dataset_id": did, "k": k, "theta": r["theta"], "se": r["se"], "sd_y": float(df["y"].std())}


def main():
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    files = sorted(DEV.glob("*.csv.gz"))
    with Pool() as pool:
        rows = pool.map(run, [(f, k) for f in files for k in range(K)])
    OUT.mkdir(exist_ok=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "seed_spread.csv", index=False)
    g = d.groupby("dataset_id")
    per = pd.DataFrame({"sd_theta": g["theta"].std(), "se": g["se"].mean(), "sd_y": g["sd_y"].first()})
    per["sd_over_se"] = per["sd_theta"] / per["se"]
    per["sd_over_sdy"] = per["sd_theta"] / per["sd_y"]
    # Difference between two independent runs: all pairs of seeds within a file.
    pairs = []
    for did, x in g:
        t = x["theta"].to_numpy()
        se = x["se"].mean()
        sdy = x["sd_y"].iloc[0]
        for i in range(len(t)):
            for j in range(i + 1, len(t)):
                pairs.append({"dataset_id": did, "abs_diff": abs(t[i] - t[j]), "diff_over_se": abs(t[i] - t[j]) / se,
                              "diff_over_sdy": abs(t[i] - t[j]) / sdy})
    pairs = pd.DataFrame(pairs)
    pairs.to_csv(OUT / "seed_pairs.csv", index=False)
    q = [0.5, 0.9, 0.95, 0.99, 1.0]
    summary = pd.DataFrame({
        "per_file_sd_over_se": per["sd_over_se"].quantile(q),
        "pair_diff_over_se": pairs["diff_over_se"].quantile(q),
        "pair_diff_over_sdy": pairs["diff_over_sdy"].quantile(q),
    })
    summary.index = [f"q{int(x * 100)}" for x in q]
    summary.to_csv(OUT / "summary.csv")
    print(f"{len(files)} files x {K} seeds, {len(pairs)} pairs")
    print(summary.round(3).to_string())


if __name__ == "__main__":
    main()
