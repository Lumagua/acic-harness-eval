#!/usr/bin/env python3
"""Check the answers of a reference arm against the format of TASK.md. Reads the agent data, never the truth.

  python3 check_R_answers.py <answers_dir> [--data agent_data/measure]

Exit 0 if: satt.csv has the exact header, one row per data file, finite values and ci_low <= ci_high; and every
ite/<dataset_id>.csv has the header row,ite, rows 1..n for the n rows of the data file, and finite values.
Prints the sha256 of satt.csv and one sha256 over the ITE files (their own sha256 in id order), used by the freeze.
"""

import argparse
import gzip
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("answers_dir")
    p.add_argument("--data", default=str(HERE / "agent_data" / "measure"))
    args = p.parse_args()
    ans, data = Path(args.answers_dir), Path(args.data)
    if "truth" in data.resolve().parts:
        sys.exit("this check must not read the truth folder")
    ids = sorted(f.name[: -len(".csv.gz")] for f in data.glob("*.csv.gz"))
    problems = []

    satt = ans / "satt.csv"
    header = satt.read_text().splitlines()[0]
    if header != "dataset_id,estimate,ci_low,ci_high":
        problems.append(f"satt.csv header is {header!r}")
    a = pd.read_csv(satt, dtype={"dataset_id": str})
    if len(a) != len(ids) or sorted(a.dataset_id) != ids:
        problems.append(f"satt.csv has {len(a)} rows for {len(ids)} data files, or the ids differ")
    vals = a[["estimate", "ci_low", "ci_high"]].to_numpy(dtype=float)
    if not np.isfinite(vals).all():
        problems.append("non-finite values in satt.csv")
    if (a.ci_low > a.ci_high).any():
        problems.append(f"ci_low > ci_high in {int((a.ci_low > a.ci_high).sum())} rows")

    ite_hash = hashlib.sha256()
    for did in ids:
        f = ans / "ite" / f"{did}.csv"
        if not f.exists():
            problems.append(f"ite/{did}.csv missing")
            continue
        ite_hash.update(sha(f).encode())
        ite = pd.read_csv(f)
        with gzip.open(data / f"{did}.csv.gz", "rt") as g:
            n = sum(1 for _ in g) - 1
        if (list(ite.columns) != ["row", "ite"] or len(ite) != n
                or (ite["row"].to_numpy() != np.arange(1, n + 1)).any() or not np.isfinite(ite["ite"]).all()):
            problems.append(f"ite/{did}.csv: header, {len(ite)} rows for {n} units, row numbers or values")
    extra = {f.stem for f in (ans / "ite").glob("*.csv")} - set(ids)
    if extra:
        problems.append(f"{len(extra)} ITE files with no data file")

    print(f"{ans}: {len(a)} SATT rows, {len(ids)} data files")
    print(f"sha256 satt.csv  {sha(satt)}")
    print(f"sha256 ite files {ite_hash.hexdigest()}")
    for pr in problems:
        print("PROBLEM:", pr)
    print("FORMAT OK" if not problems else f"{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
