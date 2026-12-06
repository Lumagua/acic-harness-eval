"""Task 4 (spec decision 8): draw the 3 plant covariates once, with the global seed, without looking at y.

Eligible: non-categorical covariates with >= 10 distinct values (covariates are identical in every file, C002).
Output: results/03_plant_spec.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import aipw

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(sorted((ROOT / "data/raw/dev").glob("*.csv.gz"))[0], usecols=aipw.X_COLS)
eligible = [c for c in aipw.X_COLS if c not in aipw.CAT_COLS and d[c].nunique() >= 10]
print(f"eligible covariates: {len(eligible)} of {len(aipw.X_COLS)} (dropped: categorical or < 10 distinct values)")
rng = np.random.default_rng(aipw.GLOBAL_SEED)
a, b, c = rng.choice(eligible, size=3, replace=False).tolist()
spec = dict(seed=aipw.GLOBAL_SEED, eligible=eligible, a=a, b=b, c=c,
            shapes=["constant", "linear", "threshold", "propensity"], sizes=[0.25, 1.0])
(ROOT / "results/03_plant_spec.json").write_text(json.dumps(spec, indent=2))
print(dict(a=a, b=b, c=c))
