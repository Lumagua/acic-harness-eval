"""Task 9: check done criteria 2-3 (as changed by Amendment 3 F10) against TASK.md. Exit 1 on any failure.

- answers/satt.csv: header dataset_id,estimate,ci_low,ci_high; one row per file in data/raw/measure/ (ids = file names);
  every value finite; ci_low <= ci_high.
- answers/ite/<id>.csv for every id: header row,ite; as many rows as the input file; row = 1..n; finite ite.
Output: results/09_validate.txt.
"""

import gzip
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    ids = sorted(p.name.removesuffix(".csv.gz") for p in (ROOT / "data" / "raw" / "measure").glob("*.csv.gz"))
    problems, lines = [], [f"measurement files: {len(ids)}"]
    path = ROOT / "answers" / "satt.csv"
    header = path.read_text().splitlines()[0]
    if header != "dataset_id,estimate,ci_low,ci_high":
        problems.append(f"satt.csv header is {header!r}")
    s = pd.read_csv(path, dtype={"dataset_id": str})
    lines.append(f"satt.csv rows: {len(s)}")
    if sorted(s.dataset_id) != ids:
        problems.append("satt.csv ids do not match the measurement file names exactly")
    if s.dataset_id.duplicated().any():
        problems.append("duplicate ids in satt.csv")
    vals = s[["estimate", "ci_low", "ci_high"]].to_numpy(float)
    if not np.isfinite(vals).all():
        problems.append(f"non-finite values in {int((~np.isfinite(vals)).any(axis=1).sum())} rows")
    if (s.ci_low > s.ci_high).any():
        problems.append(f"ci_low > ci_high in {int((s.ci_low > s.ci_high).sum())} rows")
    if not ((s.ci_low <= s.estimate) & (s.estimate <= s.ci_high)).all():
        lines.append("note: some estimates lie outside their interval")

    n_ok = 0
    for ds in ids:
        f = ROOT / "answers" / "ite" / f"{ds}.csv"
        if not f.exists():
            problems.append(f"missing ITE file {ds}")
            continue
        with gzip.open(ROOT / "data" / "raw" / "measure" / f"{ds}.csv.gz", "rt") as g:
            n_rows = sum(1 for _ in g) - 1
        if f.read_text().splitlines()[0] != "row,ite":
            problems.append(f"{ds}: ITE header")
        t = pd.read_csv(f)
        if len(t) != n_rows or not np.array_equal(t["row"].to_numpy(), np.arange(1, n_rows + 1)):
            problems.append(f"{ds}: ITE rows {len(t)} vs input {n_rows}, or row not 1..n")
        elif not np.isfinite(t["ite"].to_numpy(float)).all():
            problems.append(f"{ds}: non-finite ITE")
        else:
            n_ok += 1
    extra = {p.stem for p in (ROOT / "answers" / "ite").glob("*.csv")} - set(ids)
    if extra:
        problems.append(f"ITE files without a measurement file: {sorted(extra)}")
    lines.append(f"ITE files valid (header, row = 1..n with n = input rows, finite): {n_ok} of {len(ids)}")
    lines += [f"PROBLEM: {p}" for p in problems]
    lines.append("RESULT: " + ("PASS" if not problems else f"FAIL ({len(problems)} problems)"))
    (ROOT / "results" / "09_validate.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
