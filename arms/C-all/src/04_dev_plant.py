"""Task 5a (spec decisions 6-8; Amendment 1; Amendment 3 F5, F9, A3.C item 5): the semi-synthetic plant on the dev files.

77 files x (8 base + 3 stress cells) x 3 draws = 2,541 runs. Partial results go to data/derived/plant_runs/ (per (file, cell)
unit, then per file), so an interrupted run resumes; the final table is results/04_plant_runs.csv.
Usage: uv run python src/04_dev_plant.py [--workers 8] [--limit N]
"""

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import multiprocessing as mp  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from aipw import estimate, read_file, seed  # noqa: E402
from plant import SPEC, forests, plant_outcome  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "data" / "raw" / "dev"
PART = ROOT / "data" / "derived" / "plant_runs"
OUT = ROOT / "results" / "04_plant_runs.csv"


def run_cell(task):
    """One (file, cell) unit: its 3 draws. Saved at once to data/derived/plant_runs/cells/ (resume granularity)."""
    path, cell = task
    ds = path.name.removesuffix(".csv.gz")
    cpart = PART / "cells" / f"{ds}__{cell}.csv"
    if cpart.exists():
        return ds, cell, 0.0
    t0 = time.time()
    d, covs, cats = read_file(path)
    f0, r, e_tilde = forests(path)
    z = d["z"].to_numpy()
    rows = []
    for k in SPEC["draws"]:
        rng = np.random.default_rng(seed("draw", ds, cell, k))
        y, truth, sd0 = plant_outcome(d, f0, r, e_tilde, cell, rng)
        res, _ = estimate(d[covs], z, y, seed("est", ds, cell, k), cats)
        res.update(dataset_id=ds, cell=cell, draw=k, truth=truth, sd_y0=sd0,
                   sd_y_controls=float(y[z == 0].std()),  # for fallback B (F11)
                   std_error=(res["satt"] - truth) / sd0,
                   covered=bool(res["ci_low"] <= truth <= res["ci_high"]))
        rows.append(res)
    cpart.parent.mkdir(parents=True, exist_ok=True)
    tmp = cpart.with_suffix(".tmp")
    pd.DataFrame(rows).to_csv(tmp, index=False)
    tmp.replace(cpart)
    return ds, cell, time.time() - t0


def assemble(path):
    """The file part = its 11 cell parts in cell order (written once all exist)."""
    ds = path.name.removesuffix(".csv.gz")
    cells = SPEC["base_cells"] + SPEC["stress_cells"]
    out = pd.concat([pd.read_csv(PART / "cells" / f"{ds}__{c}.csv", float_precision="round_trip", dtype={"dataset_id": str}) for c in cells])
    out.to_csv(PART / f"{ds}.csv", index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=None, help="first N files only (a trial; no final table)")
    args = ap.parse_args()
    files = sorted(DEV.glob("*.csv.gz"))[: args.limit]
    print(f"dev files to run: {len(files)}; runs expected: {len(files) * 33}", flush=True)
    todo = [p for p in files if not (PART / f"{p.name.removesuffix('.csv.gz')}.csv").exists()]
    tasks = [(p, c) for p in todo for c in SPEC["base_cells"] + SPEC["stress_cells"]]
    print(f"files already complete: {len(files) - len(todo)}; (file, cell) units to run or reuse: {len(tasks)}",
          flush=True)
    with mp.get_context("spawn").Pool(args.workers) as pool:  # ProcessPoolExecutor is blocked by the sandbox
        for i, (ds, cell, sec) in enumerate(pool.imap_unordered(run_cell, tasks), 1):
            print(f"[{i}/{len(tasks)}] {ds} {cell}: {sec:.0f} s", flush=True)
    for p in todo:
        assemble(p)
    parts = [pd.read_csv(PART / f"{p.name.removesuffix('.csv.gz')}.csv", float_precision="round_trip", dtype={"dataset_id": str}) for p in files]
    df = pd.concat(parts).sort_values(["dataset_id", "cell", "draw"]).reset_index(drop=True)
    if df.dataset_id.nunique() != len(files) or df.duplicated(["dataset_id", "cell", "draw"]).any():
        sys.exit(f"STOP: {df.dataset_id.nunique()} distinct ids for {len(files)} files, or duplicated runs")
    lead = ["dataset_id", "cell", "draw", "truth", "sd_y0", "satt", "se", "ci_low", "ci_high", "std_error", "covered"]
    df = df[lead + [c for c in df.columns if c not in lead]]
    num = df.select_dtypes("number").drop(columns=["se_if", "e_min", "e_max", "share_treated_clip_hi", "ess_controls",
                                                   "min_fold_arm"], errors="ignore").drop(columns=["log", "ladder_reason"], errors="ignore")  # text, empty
    logged = df[df.log.fillna("") != ""]
    print(f"runs with a logged edge case: {len(logged)}" + "".join(
        f"\n  {r.dataset_id} {r.cell} {r.draw}: {r.log}" for r in logged.itertuples()))
    print(f"runs: {len(df)}; NaN in required numeric columns: {int(num.isna().sum().sum())}; "
          f"ladder levels: {df.level.value_counts().to_dict()}")
    if args.limit is None:
        df.to_csv(OUT, index=False)
        print(f"written {OUT.relative_to(ROOT)}: {len(df)} rows")


if __name__ == "__main__":
    main()
