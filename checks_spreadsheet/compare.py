"""Compare the nine numbers of headline_recompute.xlsx with a plain-Python recomputation and with the scorer.

Reads the values Excel cached in the workbook (it must have been opened, recalculated and saved in Excel),
recomputes the same nine numbers from checks_spreadsheet/inputs/*.csv without the workbook, and reads the stored
values from scores/. Prints a table; exits 1 if any pair differs by more than 1e-9 (relative).

Run: python3 checks_spreadsheet/compare.py
"""
import csv
import json
import math
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INP = HERE / "inputs"
ARMS = ["B", "A1", "A2", "A3"]


def python_numbers():
    def rows(name):
        with open(INP / f"{name}.csv", newline="") as f:
            return list(csv.DictReader(f))
    truth = {r["dataset_id"]: float(r["satt"]) for r in rows("truth_datasets") if r["split"] == "measure"}
    sd = {r["dataset_id"]: float(r["sd_y"]) for r in rows("sd_y")}
    ans = {a: {r["dataset_id"]: r for r in rows(f"{a}_satt")} for a in ARMS}
    sq = {a: [] for a in ARMS}
    cov = {"B": [], "A1": []}
    d = []
    for i, s in truth.items():
        e = {a: ((float(ans[a][i]["estimate"]) - s) / sd[i]) ** 2 for a in ARMS}
        for a in ARMS:
            sq[a].append(e[a])
        d.append(e["B"] - (e["A1"] + e["A2"] + e["A3"]) / 3)
        for a in cov:
            cov[a].append(float(ans[a][i]["ci_low"]) <= s <= float(ans[a][i]["ci_high"]))
    n = len(d)
    out = {"rows": n, "headline": sum(d) / n, "share_B_better": sum(x < 0 for x in d) / n}
    for a in ARMS:
        out[f"rmse_{a}"] = math.sqrt(sum(sq[a]) / n)
    out["coverage_B"] = sum(cov["B"]) / n
    out["coverage_A1"] = sum(cov["A1"]) / n
    return out


def workbook_numbers():
    wb = openpyxl.load_workbook(HERE / "headline_recompute.xlsx", data_only=True)
    v = [wb["results"].cell(r, 2).value for r in range(2, 12)]
    keys = ["rows", "headline", "share_B_better", "rmse_B", "rmse_A1", "rmse_A2", "rmse_A3",
            "coverage_B", "coverage_A1"]
    out = dict(zip(keys, v))
    checks = [(wb["results"].cell(r, 1).value, wb["results"].cell(r, 2).value, wb["results"].cell(r, 3).value)
              for r in range(13, 21)]
    return out, checks


def stored_numbers():
    cmp = json.loads((ROOT / "scores" / "compare_B_vs_A1+A2+A3.json").read_text())
    b = json.loads((ROOT / "scores" / "B" / "summary.json").read_text())
    a1 = json.loads((ROOT / "scores" / "A1" / "summary.json").read_text())
    r = cmp["y_runs_rmse"]
    return {"headline": cmp["mean_diff_sq_error"], "share_B_better": cmp["share_x_better"],
            "rmse_B": b["rmse_answered"], "rmse_A1": r[0], "rmse_A2": r[1], "rmse_A3": r[2],
            "coverage_B": b["coverage_all"], "coverage_A1": a1["coverage_all"]}


def close(x, y):
    return x is not None and y is not None and abs(x - y) <= 1e-9 * max(1.0, abs(y))


def main():
    py = python_numbers()
    wbn, checks = workbook_numbers()
    st = stored_numbers()
    ok = True
    print(f"{'quantity':16} {'workbook (Excel)':>22} {'python':>22} {'stored':>22}  agree")
    for k in ["rows"] + list(st):
        s = st.get(k, py[k])
        agree = close(wbn[k], py[k]) and close(py[k], s)
        ok &= agree
        print(f"{k:16} {wbn[k]!s:>22} {py[k]!r:>22} {s!r:>22}  {'yes' if agree else 'NO'}")
    print("\njoin checks (workbook):")
    for name, val, exp in checks:
        good = val == exp
        ok &= good
        print(f"  {name}: {val} (expected {exp}) {'ok' if good else 'NO'}")
    print("\nALL AGREE" if ok else "\nDISAGREEMENT")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
