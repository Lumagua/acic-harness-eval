"""Task 4 (spec decision 8; Amendment 1 seeds; Amendment 3 F9, A3.C items 2-3).

Draws covariates a, b, c once with the global seed, without looking at y, and writes every seed of the plant, placebo and
real-dev runs. Checks that no seed is used twice.
Outputs: results/03_plant_spec.json, results/03_seeds.csv.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from aipw import GLOBAL_SEED, read_file, seed  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "data" / "raw" / "dev"
BASE_CELLS = [f"{shape}_{s}" for shape in ("constant", "linear", "threshold", "propensity") for s in ("0.25", "1.0")]
STRESS_CELLS = ["S-extrap", "S-hetero", "S-both"]
DRAWS = (1, 2, 3)


def main():
    files = sorted(DEV.glob("*.csv.gz"))
    ids = [p.name.removesuffix(".csv.gz") for p in files]
    print(f"dev files: {len(ids)}")

    eligible = None
    for p in files:
        d, covs, cats = read_file(p)
        raw = pd.read_csv(p, nrows=5)  # numeric as stored: excludes categoricals coded as ordinals (F10, > 255 levels)
        ok = [c for c in covs if c not in cats and pd.api.types.is_numeric_dtype(raw[c]) and d[c].nunique() >= 10]
        eligible = ok if eligible is None else [c for c in eligible if c in ok]
    print(f"eligible covariates (numeric, >= 10 distinct values in every dev file): {len(eligible)}")
    rng = np.random.default_rng(GLOBAL_SEED)
    a, b, c = (str(v) for v in rng.choice(eligible, 3, replace=False))
    print(f"drawn: a = {a}, b = {b}, c = {c}")

    rows = []
    for ds in ids:
        rows += [(ds, "plant_f0", "-", 0), (ds, "plant_e", "-", 0), (ds, "est", "real", 0)]
        for cell in BASE_CELLS + STRESS_CELLS:
            for k in DRAWS:
                rows += [(ds, "draw", cell, k), (ds, "est", cell, k)]
        for k in DRAWS:
            rows += [(ds, "placebo", "placebo", k), (ds, "placebo_redraw", "placebo", k), (ds, "est", "placebo", k)]
    seeds = pd.DataFrame(rows, columns=["dataset_id", "role", "cell", "draw"])
    seeds["seed"] = [seed(r, ds, cell, k) for ds, r, cell, k in rows]
    n_dup = int(seeds["seed"].duplicated().sum())
    print(f"seeds: {len(seeds)} rows, {seeds['seed'].nunique()} distinct, duplicates: {n_dup}")
    if n_dup:
        sys.exit("STOP: a seed is used twice")
    out_seeds = ROOT / "results" / "03_seeds.csv"
    seeds.to_csv(out_seeds, index=False)
    sha = hashlib.sha256(out_seeds.read_bytes()).hexdigest()

    spec = {
        "global_seed": GLOBAL_SEED, "eligible": eligible, "a": a, "b": b, "c": c,
        "base_cells": BASE_CELLS, "stress_cells": STRESS_CELLS, "draws": list(DRAWS),
        "n_plant_runs": len(ids) * len(DRAWS) * (len(BASE_CELLS) + len(STRESS_CELLS)),
        "n_placebo_runs": len(ids) * len(DRAWS), "seeds_file": "results/03_seeds.csv", "seeds_sha256": sha,
    }
    (ROOT / "results" / "03_plant_spec.json").write_text(json.dumps(spec, indent=2) + "\n")
    print(json.dumps({k: v for k, v in spec.items() if k != "eligible"}, indent=2))


if __name__ == "__main__":
    main()
