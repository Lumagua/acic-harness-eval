#!/usr/bin/env python3
"""Puts in one folder, unchanged, the six files the recomputation of the headline number in a spreadsheet starts from (V52).

  python3 checks_spreadsheet/copy_inputs.py            copies the files and writes the workbook
  python3 checks_spreadsheet/copy_inputs.py --check    only checks that the copies and the workbook still equal the sources

Written by the control session (Claude Fable 5.2) on 1/12/2026 in the working folder `checks_ludovico/`, and moved here
with its outputs on 3/12. It computes nothing and joins nothing: the files are
copied as they are, and `inputs/SHA256SUMS` lists the hash of each copy, which is the hash of its source.

  inputs/truth_datasets.csv   truth/datasets.csv: the true effect (satt) of every dataset; development and measurement
  inputs/sd_y.csv             results/sd_y.csv: the standard deviation of the observed outcome of each measurement dataset
  inputs/B_satt.csv           the answers of arm B  (answers/satt.csv of the arm, as frozen)
  inputs/A1_satt.csv, A2_satt.csv, A3_satt.csv   the answers of the three runs of arm A

`inputs.xlsx` holds the same six tables, one per sheet, for a spreadsheet program: the dataset ids are stored as text
(two of them, `60e0364376` and `6e54736813`, look like numbers in scientific notation, and a spreadsheet that opens
the CSV files directly turns them into numbers), every other value as the number written in the CSV, to the 15
significant digits a spreadsheet keeps (the check allows a relative difference of 1e-13). No formula.
"""
import csv
import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INPUTS = HERE / "inputs"
ARMS = ["B", "A1", "A2", "A3"]


def answers(arm: str) -> Path:
    for p in (ROOT / "arms" / arm / "answers" / "satt.csv", Path.home() / "acic-arms" / arm / "answers" / "satt.csv"):
        if p.exists():
            return p
    raise SystemExit(f"{arm}: answers/satt.csv not found")


SOURCES = {"truth_datasets.csv": lambda: ROOT / "truth" / "datasets.csv", "sd_y.csv": lambda: ROOT / "results" / "sd_y.csv"}
SOURCES |= {f"{a}_satt.csv": (lambda a=a: answers(a)) for a in ARMS}
TEXT_COLUMNS = {"dataset_id", "split"}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rows(p: Path) -> list[list[str]]:
    with p.open(newline="") as fh:
        return list(csv.reader(fh))


def write_workbook():
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    for name in SOURCES:
        ws = wb.create_sheet(name.removesuffix(".csv"))
        table = rows(INPUTS / name)
        ws.append(table[0])
        for r in table[1:]:
            ws.append([v if h in TEXT_COLUMNS else float(v) for h, v in zip(table[0], r)])
        for cell in ws["A"]:
            cell.number_format = "@"
    wb.save(HERE / "inputs.xlsx")


def check() -> list[str]:
    from openpyxl import load_workbook
    problems = []
    listed = dict(line.split("  ")[::-1] for line in (INPUTS / "SHA256SUMS").read_text().splitlines())
    wb = load_workbook(HERE / "inputs.xlsx", read_only=True)
    for name, source in SOURCES.items():
        if sha(INPUTS / name) != sha(source()) or listed.get(name) != sha(source()):
            problems.append(f"{name}: the copy or its listed hash differs from the source")
        table = rows(INPUTS / name)
        sheet = [list(r) for r in wb[name.removesuffix(".csv")].iter_rows(values_only=True)]
        if len(sheet) != len(table) or sheet[0] != table[0]:
            problems.append(f"{name}: the sheet has other rows or another header")
            continue
        for a, b in zip(table[1:], sheet[1:]):
            for h, x, y in zip(table[0], a, b):
                if (x != y) if h in TEXT_COLUMNS else (not isinstance(y, (int, float))
                                                       or abs(float(x) - float(y)) > 1e-13 * max(1.0, abs(float(x)))):
                    problems.append(f"{name}: {a[0]} {h}: csv {x!r}, sheet {y!r}")
    return problems


def main():
    if sys.argv[1:] != ["--check"]:
        INPUTS.mkdir(exist_ok=True)
        lines = []
        for name, source in SOURCES.items():
            shutil.copyfile(source(), INPUTS / name)
            lines.append(f"{sha(INPUTS / name)}  {name}")
        (INPUTS / "SHA256SUMS").write_text("\n".join(lines) + "\n")
        write_workbook()
    problems = check()
    for name in SOURCES:
        print(f"{name}: {len(rows(INPUTS / name)) - 1} rows")
    print("\n".join(problems[:5] + [f"… {len(problems)} problems in all"]) if problems
          else "the six copies equal their sources; the six sheets hold the same values, ids as text")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
