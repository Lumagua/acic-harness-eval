#!/usr/bin/env python3
"""Compare the two independent transcriptions of the paper's figures (spec decision 13; task T7).

  python3 baseline/compare.py baseline/claude_subagent.csv baseline/codex_sol.csv

Writes baseline/agreed.csv (mean of the two reads, where they agree within tolerance) and baseline/to_check.csv
(rows present in only one file, or reads that differ by more than the tolerance): Ludovico checks those on the PDF.
Tolerance: 0.02 absolute for bias, rmse, coverage and pehe; 0.01 absolute for interval_length (its axis runs 0-0.2).
Every value is a read from a plot: in the report they are context ("from figure"), not exact numbers.
"""

import re
import sys
from pathlib import Path

import pandas as pd

TOL = {"bias": 0.02, "rmse": 0.02, "coverage": 0.02, "pehe": 0.02, "interval_length": 0.01}


def key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def load(path: str) -> pd.DataFrame:
    d = pd.read_csv(path, dtype=str).fillna("")
    d["k"] = d["method"].map(key)
    d["v"] = pd.to_numeric(d["value"], errors="coerce")
    return d.drop_duplicates(["figure", "k", "metric"])


def main(a_path, b_path):
    a, b = load(a_path), load(b_path)
    m = a.merge(b, on=["figure", "k", "metric"], how="outer", suffixes=("_a", "_b"), indicator=True)
    m["tol"] = m["metric"].map(TOL).fillna(0.02)
    m["diff"] = (m["v_a"] - m["v_b"]).abs()
    ok = (m["_merge"] == "both") & (m["diff"] <= m["tol"])
    out = Path(a_path).parent
    agreed = m[ok].assign(method=m["method_a"], value=(m["v_a"] + m["v_b"]) / 2)
    agreed[["figure", "method", "metric", "value"]].to_csv(out / "agreed.csv", index=False)
    check = m[~ok][["figure", "method_a", "method_b", "metric", "value_a", "value_b", "diff", "note_a", "note_b",
                    "_merge"]]
    check.to_csv(out / "to_check.csv", index=False)
    print(f"rows: A {len(a)}, B {len(b)}; agreed {int(ok.sum())}; to check {len(check)} "
          f"(only in A {int((m['_merge'] == 'left_only').sum())}, only in B {int((m['_merge'] == 'right_only').sum())}, "
          f"differ {int(((m['_merge'] == 'both') & ~ok).sum())})")


if __name__ == "__main__":
    main(*sys.argv[1:3])
