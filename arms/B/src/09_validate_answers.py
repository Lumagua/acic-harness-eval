"""Task 9: validate the answer files against TASK.md (spec done criteria 2 and 3). Writes results/09_validate.txt.
Exit code 1 if any check fails."""

import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "09_validate.txt"
N_ROWS = 4802


def main():
    lines, ok = [], True

    def check(cond, msg):
        nonlocal ok
        ok &= bool(cond)
        lines.append(f"{'PASS' if cond else 'FAIL'}  {msg}")

    ids = sorted(p.name.removesuffix(".csv.gz") for p in (ROOT / "data" / "raw" / "measure").glob("*.csv.gz"))
    satt_path = ROOT / "answers" / "satt.csv"
    header = satt_path.read_text().splitlines()[0]
    check(header == "dataset_id,estimate,ci_low,ci_high", f"satt.csv header is '{header}'")
    s = pd.read_csv(satt_path, dtype={"dataset_id": str})
    check(len(s) == 231 == len(ids), f"satt.csv has {len(s)} rows; measurement files: {len(ids)}")
    check(s.dataset_id.is_unique, "dataset_id unique in satt.csv")
    check(sorted(s.dataset_id) == ids, "satt.csv ids match the measurement file names exactly")
    fin = s[["estimate", "ci_low", "ci_high"]].map(lambda v: isinstance(v, float) and math.isfinite(v)).all(axis=1)
    check(fin.all(), f"every satt value finite (non-finite rows: {int((~fin).sum())})")
    check((s.ci_low <= s.ci_high).all(), f"ci_low <= ci_high everywhere (violations: {int((s.ci_low > s.ci_high).sum())})")
    check(((s.ci_low <= s.estimate) & (s.estimate <= s.ci_high)).all(), "estimate inside its interval everywhere")

    ite_dir = ROOT / "answers" / "ite"
    ite_files = sorted(p.stem for p in ite_dir.glob("*.csv"))
    check(ite_files == ids, f"ITE files: {len(ite_files)}, names match the measurement ids exactly")
    bad = []
    for did in ids:
        p = ite_dir / f"{did}.csv"
        if not p.exists():
            bad.append(f"{did}: missing")
            continue
        if p.read_text().splitlines()[0] != "row,ite":
            bad.append(f"{did}: header")
        d = pd.read_csv(p)
        if len(d) != N_ROWS:
            bad.append(f"{did}: {len(d)} rows")
        elif not (d["row"].tolist() == list(range(1, N_ROWS + 1))):
            bad.append(f"{did}: row is not 1..{N_ROWS} in order")
        if not d["ite"].map(lambda v: isinstance(v, float) and math.isfinite(v)).all():
            bad.append(f"{did}: non-finite ite")
    check(not bad, f"every ITE file has header row,ite, {N_ROWS} rows, row = 1..{N_ROWS}, finite ite "
                   f"(problems: {len(bad)})")
    lines += [f"      {b}" for b in bad[:20]]
    lines.append("ALL PASS" if ok else "SOME CHECKS FAILED")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
