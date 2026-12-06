"""Task 9: check the answers against TASK.md (spec done criteria 2-3). Output: results/09_validate.txt. Exit 1 on failure."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
problems, notes = [], []
ids = sorted(f.name.removesuffix(".csv.gz") for f in (ROOT / "data/raw/measure").glob("*.csv.gz"))
header = (ROOT / "answers/satt.csv").read_text().splitlines()[0]
if header != "dataset_id,estimate,ci_low,ci_high":
    problems.append(f"satt.csv header is {header!r}")
s = pd.read_csv(ROOT / "answers/satt.csv", dtype={"dataset_id": str})
if sorted(s.dataset_id) != ids:
    problems.append("satt.csv ids differ from data/raw/measure file names")
if s.dataset_id.duplicated().any():
    problems.append("duplicate ids in satt.csv")
vals = s[["estimate", "ci_low", "ci_high"]].to_numpy(dtype=float)
if not np.isfinite(vals).all():
    problems.append("non-finite values in satt.csv")
if (s.ci_low > s.ci_high).any():
    problems.append("ci_low > ci_high in satt.csv")
if not ((s.ci_low <= s.estimate) & (s.estimate <= s.ci_high)).all():
    problems.append("an estimate is outside its interval")
notes.append(f"satt.csv: {len(s)} rows for {len(ids)} measurement files")

n_ite = 0
for i in ids:
    p = ROOT / "answers/ite" / f"{i}.csv"
    if not p.exists():
        problems.append(f"missing ite file {i}")
        continue
    if p.read_text().splitlines()[0] != "row,ite":
        problems.append(f"{i}: bad ite header")
    t = pd.read_csv(p)
    if len(t) != 4802 or not (t.row.to_numpy() == np.arange(1, 4803)).all():
        problems.append(f"{i}: ite rows are not 1..4802 in order")
    if not np.isfinite(t.ite.to_numpy(dtype=float)).all():
        problems.append(f"{i}: non-finite ite")
    n_ite += 1
extra = set(f.stem for f in (ROOT / "answers/ite").glob("*.csv")) - set(ids)
if extra:
    problems.append(f"{len(extra)} ite files for unknown ids")
notes.append(f"ite files checked: {n_ite}")

report = "\n".join(notes + [f"PROBLEM: {p}" for p in problems] + ["RESULT: " + ("FAIL" if problems else "PASS")])
(ROOT / "results/09_validate.txt").write_text(report + "\n")
print(report)
sys.exit(1 if problems else 0)
