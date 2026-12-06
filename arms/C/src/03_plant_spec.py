"""Task 4: draw the effect covariates a, b, c and every plant and placebo draw seed (spec decision 8, Amendment 1,
Amendment 3.2 items 4 and 6). Reads no outcome: only the eligibility list written by src/01_inspect.py (x only).

Output: results/03_plant_spec.json. Must be committed before src/04_dev_plant.py or src/05_placebo.py runs.
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SHAPES = ["constant", "linear", "threshold", "propensity"]
SIZES = [0.25, 1.0]
DRAWS = [1, 2, 3]
SEED_DRAW_GEN = 20261118

inspect = json.loads((ROOT / "results/01_inspect_dev.json").read_text())
eligible = sorted(inspect["eligible_effect_covariates"], key=lambda c: int(c.split("_")[1]))
rng = np.random.default_rng(aipw.GLOBAL_SEED)
a, b, c = (str(v) for v in rng.choice(eligible, 3, replace=False))
print(f"eligible covariates: {len(eligible)}; drawn a={a}, b={b}, c={c}")

ids = sorted(p.name.removesuffix(".csv.gz") for p in (ROOT / "data/raw/dev").glob("*.csv.gz"))
fseeds = {i: aipw.file_seed(i) for i in ids}
units = [(i, f"{shape}_{size}", d) for i in ids for shape in SHAPES for size in SIZES for d in DRAWS]
units += [(i, "placebo", d) for i in ids for d in DRAWS]
gen = np.random.default_rng(SEED_DRAW_GEN)
taken = set(fseeds.values())
seeds = []
while len(seeds) < len(units):
    s = int(gen.integers(0, 2**31 - 1))
    if s not in taken:
        taken.add(s)
        seeds.append(s)
draws = [dict(dataset_id=i, cell=cell, draw=d, seed=s) for (i, cell, d), s in zip(units, seeds)]
n_plant = sum(u["cell"] != "placebo" for u in draws)
n_placebo = len(draws) - n_plant
assert n_plant == 77 * 8 * 3 and n_placebo == 77 * 3, (n_plant, n_placebo)
assert len({u["seed"] for u in draws}) == len(draws) and not ({u["seed"] for u in draws} & set(fseeds.values()))
spec = dict(effect_covariates=dict(a=a, b=b, c=c), eligible=eligible, shapes=SHAPES, sizes=SIZES, draws=DRAWS,
            draw_seed_generator=SEED_DRAW_GEN, file_seeds=fseeds, draw_seeds=draws)
(ROOT / "results/03_plant_spec.json").write_text(json.dumps(spec, indent=1))
print(f"{len(ids)} files; {n_plant} plant draws + {n_placebo} placebo draws = {len(draws)} unique seeds, "
      f"none equal to a file seed")
