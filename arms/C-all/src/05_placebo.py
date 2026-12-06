"""Task 5b (spec decision 10; Amendment 1; Amendment 3 F6, A3.C item 6): the control-only placebo, 3 draws per dev file.

Keeps only the real controls with their real y, draws z* ~ Bernoulli(ẽ) from the RF propensity of the full file, and runs
the shared estimator. The true SATT is 0. A diagnostic, not binding (F6). Output: results/05_placebo.csv (231 rows).
"""

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import sys  # noqa: E402
import multiprocessing as mp  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from aipw import estimate, read_file, seed  # noqa: E402
from plant import SPEC, forests  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "data" / "raw" / "dev"
OUT = ROOT / "results" / "05_placebo.csv"


def run_file(path):
    ds = path.name.removesuffix(".csv.gz")
    d, covs, cats = read_file(path)
    _, _, e_tilde = forests(path)
    keep = d["z"].to_numpy() == 0
    dc = d[keep].reset_index(drop=True)
    log = [f"{ds}: kept {len(dc)} of {len(d)} rows (the real controls; treated dropped by design)"]
    ec = e_tilde[keep]
    y = dc["y"].to_numpy(float)
    rows = []
    for k in SPEC["draws"]:
        zs = (np.random.default_rng(seed("placebo", ds, "placebo", k)).random(len(dc)) < ec).astype(int)
        redrawn = False
        if min(zs.sum(), len(zs) - zs.sum()) < 50:
            zs = (np.random.default_rng(seed("placebo_redraw", ds, "placebo", k)).random(len(dc)) < ec).astype(int)
            redrawn = True
            log.append(f"{ds} draw {k}: redrawn (fewer than 50 fake treated or controls)")
        res, _ = estimate(dc[covs], zs, y, seed("est", ds, "placebo", k), cats)
        sd = float(y.std())
        if res["log"]:
            log.append(f"{ds} draw {k}: {res['log']}")
        res.update(dataset_id=ds, cell="placebo", draw=k, truth=0.0, sd_y=sd, sd_y_controls=float(y[zs == 0].std()),
                   std_error=res["satt"] / sd,
                   covered=bool(res["ci_low"] <= 0 <= res["ci_high"]), redrawn=redrawn, n_fake_treated=int(zs.sum()))
        rows.append(res)
    return pd.DataFrame(rows), log


def main():
    files = sorted(DEV.glob("*.csv.gz"))
    print(f"dev files: {len(files)}; placebo runs expected: {len(files) * len(SPEC['draws'])}", flush=True)
    with mp.get_context("spawn").Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox
        outs = list(ex.map(run_file, files))
    for _, log in outs:
        for line in log:
            print(line)
    df = pd.concat([o for o, _ in outs]).sort_values(["dataset_id", "draw"]).reset_index(drop=True)
    lead = ["dataset_id", "cell", "draw", "truth", "sd_y", "satt", "se", "ci_low", "ci_high", "std_error", "covered"]
    df = df[lead + [c for c in df.columns if c not in lead]]
    print(f"runs: {len(df)}; NaN in satt/se/ci: {int(df[['satt', 'se', 'ci_low', 'ci_high']].isna().sum().sum())}; "
          f"redrawn: {int(df.redrawn.sum())}; ladder levels: {df.level.value_counts().to_dict()}")
    df.to_csv(OUT, index=False)
    print(f"written {OUT.relative_to(ROOT)}: {len(df)} rows")


if __name__ == "__main__":
    main()
