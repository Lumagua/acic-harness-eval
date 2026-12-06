#!/usr/bin/env python3
"""Tests of posthoc_intervals.py on made-up values worked out by hand or by a plain loop.

  python3 test_posthoc_intervals.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_intervals as ph  # noqa: E402

results = []


def check(name, ok):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name)


# Settings named so that the order as text differs from the order as integers.
settings = ["10", "10", "2", "2", "2", "1"]
values = [1, 0, 1, 1, 0, 1]
sums, counts = ph.per_setting(settings, values)
check("sums and counts per setting, the settings ordered as integers",
      sums.tolist() == [1, 2, 1] and counts.tolist() == [1, 3, 2])

idx = np.array([[0, 0, 0], [2, 2, 2], [0, 1, 2], [1, 1, 2]])
point, boot = ph.replicates(sums, counts, idx)
by_hand = [1 / 1, 1 / 2, 4 / 6, 5 / 8]
check("point value and replicates equal the values worked out by hand",
      abs(point - 4 / 6) < 1e-12 and np.allclose(boot, by_hand))

# A plain loop over datasets gives the same replicates as the sums per setting.
rng = np.random.default_rng(1)
s = [str(int(k)) for k in rng.integers(1, 8, size=60)]
v = rng.random(60)
sums, counts = ph.per_setting(s, v)
names = sorted(set(s), key=int)
idx = rng.integers(0, len(names), size=(200, len(names)))
_, boot = ph.replicates(sums, counts, idx)
loop = []
for draw in idx:
    picked = [x for k in draw for x, name in zip(v, s) if name == names[k]]
    loop.append(sum(picked) / len(picked))
check("replicates equal a plain loop that re-reads the datasets of each drawn setting", np.allclose(boot, loop))

i = ph.interval(0.5, np.arange(0, 1001) / 1000)
check("the interval is the 2.5th to the 97.5th percentile",
      abs(i["ci_low"] - 0.025) < 1e-12 and abs(i["ci_high"] - 0.975) < 1e-12 and i["value"] == 0.5)

sums, counts = ph.per_setting(["1", "2", "3"], [1, 1, 1])
_, boot = ph.replicates(sums, counts, np.random.default_rng(0).integers(0, 3, size=(50, 3)))
check("an arm that covers every dataset has the interval 1 to 1", boot.min() == 1 and boot.max() == 1)

print(f"{sum(results)} of {len(results)} tests pass")
sys.exit(0 if all(results) else 1)
