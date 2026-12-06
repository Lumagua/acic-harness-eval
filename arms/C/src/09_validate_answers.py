"""Task 9: validate the answers against TASK.md (spec done criteria 2-3). Output: results/09_validate.txt.
Exit code 1 if any check fails."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ids = sorted(p.name.removesuffix(".csv.gz") for p in (ROOT / "data/raw/measure").glob("*.csv.gz"))
checks = []


def check(name, ok):
    checks.append((name, bool(ok)))


raw = (ROOT / "answers/satt.csv").read_text().splitlines()
check("satt.csv header is dataset_id,estimate,ci_low,ci_high", raw[0] == "dataset_id,estimate,ci_low,ci_high")
s = pd.read_csv(ROOT / "answers/satt.csv")
check(f"satt.csv has {len(ids)} rows", len(s) == len(ids) == 231)
check("satt.csv ids match the measurement file names exactly", sorted(s.dataset_id) == ids and s.dataset_id.is_unique)
check("all estimate, ci_low, ci_high finite", np.isfinite(s[["estimate", "ci_low", "ci_high"]].to_numpy()).all())
check("ci_low <= ci_high in every row", (s.ci_low <= s.ci_high).all())
files = sorted(p.stem for p in (ROOT / "answers/ite").glob("*.csv"))
check("231 ITE files, one per measurement id, no extra", files == ids)
bad = []
for i in ids:
    p = ROOT / f"answers/ite/{i}.csv"
    if not p.exists():
        bad.append((i, "missing"))
        continue
    head = p.open().readline().strip()
    d = pd.read_csv(p)
    if head != "row,ite":
        bad.append((i, "header"))
    elif len(d) != 4802 or not (d.row.to_numpy() == np.arange(1, 4803)).all():
        bad.append((i, "rows"))
    elif not np.isfinite(d.ite.to_numpy()).all():
        bad.append((i, "non-finite"))
check("every ITE file: header row,ite, 4,802 rows, row = 1..4802, finite ite", not bad)
lines = [f"{'PASS' if ok else 'FAIL'}  {name}" for name, ok in checks]
if bad:
    lines.append(f"bad ITE files: {bad[:10]}")
lines.append(f"OVERALL: {'PASS' if all(ok for _, ok in checks) else 'FAIL'}")
(ROOT / "results/09_validate.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all(ok for _, ok in checks) else 1)
