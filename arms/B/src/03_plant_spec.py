"""Task 4 (D8): draw once, with the global seed and without looking at y, the 3 numeric covariates (a, b, c) used by the
linear and threshold effect shapes. Writes results/03_plant_spec.json, committed before any plant run."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aipw import CATS, GLOBAL_SEED, XCOLS  # noqa: E402

OUT = ROOT / "results" / "03_plant_spec.json"


def main():
    # The covariates are identical in all 308 files (results/01_inspect.csv); read them from the first dev file.
    first = sorted((ROOT / "data" / "raw" / "dev").glob("*.csv.gz"))[0]
    X = pd.read_csv(first, usecols=XCOLS)  # y and z are not read
    numeric = [c for c in XCOLS if c not in CATS]
    n_distinct = X[numeric].nunique()
    eligible = [c for c in numeric if n_distinct[c] >= 10]
    print(f"numeric covariates: {len(numeric)}; with >= 10 distinct values (eligible): {len(eligible)}")
    rng = np.random.default_rng(GLOBAL_SEED)
    a, b, c = (str(v) for v in rng.choice(eligible, size=3, replace=False))
    spec = dict(
        seed=GLOBAL_SEED, read_from=first.name, eligible=eligible, a=a, b=b, c=c,
        distinct_values={k: int(n_distinct[k]) for k in (a, b, c)},
        shapes={
            "constant": "g = 0",
            "linear": "g = std(a) + std(b) + std(c), std over all units of the file",
            "threshold": "g = 1[a > median(a)], median over all units",
            "propensity": "g = logit(clip(e_rf(x), 0.01, 0.99)), e_rf = out-of-bag RandomForestClassifier on the full file",
        },
        effect="tau(x) = s * SD(y0) * (1 + 0.5 * gtilde(x)), gtilde = g standardised over the treated (0 if SD is 0)",
        sizes=[0.25, 1.0],
    )
    OUT.write_text(json.dumps(spec, indent=2) + "\n")
    print(f"drawn: a={a}, b={b}, c={c} -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
