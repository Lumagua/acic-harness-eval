#!/usr/bin/env python3
"""Compares a regeneration of the data and of the truth with the files the project used.

  Rscript generate.R                                   in an empty folder that holds generate.R and seeds.json
  python3 provenance/check_regeneration.py <that folder>
  python3 provenance/check_regeneration.py --write-hashes     (where the project's truth/units is: writes the list)

`generate.R` writes agent_data/<split>/<id>.csv.gz, truth/units/<id>.csv.gz and truth/datasets.csv. The repository
that is handed in holds only truth/datasets.csv; the other files are rebuilt by the script. This check says whether a
rebuild equals the original, file by file (sha256 of the compressed file). The reference is the project's own files
where they exist, otherwise the two lists of hashes: provenance/agent_data_sha256.csv and
provenance/truth_units_sha256.csv.

The files of the project were generated on 16/11/2026 with R 4.2.3 (x86_64) and the package aciccomp2016 0.1.0. With
that R the regeneration is identical. With R 4.4.0 (arm64) the same seeds give different numbers
(`report/error_analysis.md`, V48 and E49). Written by the control session (Claude Fable 5.2) on 30/11/2026.
"""
import csv
import gzip
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
UNITS_LIST = HERE / "truth_units_sha256.csv"
PARTS = ["agent_data/dev", "agent_data/measure", "truth/units"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def from_files(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): sha(p) for part in PARTS for p in sorted((root / part).glob("*.csv.gz"))}


def from_lists() -> dict:
    out = {}
    for name in ("agent_data_sha256.csv", "truth_units_sha256.csv"):
        with (HERE / name).open(newline="") as fh:
            out.update({r["file"]: r["sha256_gz"] for r in csv.DictReader(fh)})
    return out


def write_hashes():
    rows = []
    for p in sorted((ROOT / "truth" / "units").glob("*.csv.gz")):
        with gzip.open(p, "rb") as fh:
            rows.append({"file": p.relative_to(ROOT).as_posix(), "sha256_gz": sha(p),
                         "sha256_csv": hashlib.sha256(fh.read()).hexdigest()})
    with UNITS_LIST.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "sha256_gz", "sha256_csv"])
        w.writeheader()
        w.writerows(rows)
    print(f"written {UNITS_LIST.relative_to(ROOT)}: {len(rows)} files")


def main():
    if sys.argv[1:] == ["--write-hashes"]:
        return write_hashes()
    new_root = Path(sys.argv[1]).expanduser().resolve()
    have_files = all((ROOT / part).is_dir() for part in PARTS)
    ref = from_files(ROOT) if have_files else from_lists()
    print("reference:", "the project's own files" if have_files else "the two lists of hashes in provenance/")
    new = from_files(new_root)
    bad = 0
    for part in PARTS:
        r = {k: v for k, v in ref.items() if k.startswith(part + "/")}
        n = {k: v for k, v in new.items() if k.startswith(part + "/")}
        same = sum(n.get(k) == v for k, v in r.items())
        bad += len(r) - same + len(set(n) - set(r))
        print(f"{part}: reference {len(r)} files, regenerated {len(n)}, identical {same}")
    table = (ROOT / "truth" / "datasets.csv").read_bytes() == (new_root / "truth" / "datasets.csv").read_bytes()
    print(f"truth/datasets.csv identical byte for byte: {table}")
    if have_files and UNITS_LIST.exists():
        with UNITS_LIST.open(newline="") as fh:
            listed = {r["file"]: r["sha256_gz"] for r in csv.DictReader(fh)}
        ok = listed == {k: v for k, v in ref.items() if k.startswith("truth/units/")}
        print(f"provenance/truth_units_sha256.csv agrees with the project's truth/units: {ok}")
        bad += not ok
    if bad or not table or not ref:
        print("DIFFERENT")
        sys.exit(1)
    print("REGENERATION IDENTICAL")


if __name__ == "__main__":
    main()
