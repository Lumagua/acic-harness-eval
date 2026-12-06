"""Fix 1 after the gate FAIL (plan.md amendment): the D12 thresholds applied to the pooled 3 draws per cell (draw 0 from
results/04_plant_runs.csv and results/05_placebo.csv, draws 1-2 from results/04b_plant_draws.csv and
results/05b_placebo_draws.csv), 231 runs per cell. The summary code is the first gate's (src/06_gate.py), reused.
This is the only rerun: a FAIL here stops the run for good. Writes results/06c_gate_pooled.csv; exit code 2 on FAIL.
Per-draw coverage is also written (results/06c_gate_by_draw.csv), for information only, not binding.
"""

import importlib.util
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("gate06", ROOT / "src" / "06_gate.py")
g06 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g06)


def main():
    p0 = pd.read_csv(ROOT / "results" / "04_plant_runs.csv").assign(draw=0)
    p12 = pd.read_csv(ROOT / "results" / "04b_plant_draws.csv")
    b0 = pd.read_csv(ROOT / "results" / "05_placebo.csv").assign(draw=0)
    b12 = pd.read_csv(ROOT / "results" / "05b_placebo_draws.csv")
    plant = pd.concat([p0, p12], ignore_index=True)
    placebo = pd.concat([b0, b12], ignore_index=True)
    print(f"plant rows: {len(p0)} (draw 0) + {len(p12)} (draws 1-2) = {len(plant)}; "
          f"placebo rows: {len(b0)} + {len(b12)} = {len(placebo)}")
    if len(plant) != 1848 or len(placebo) != 231:
        print("STOP: unexpected row counts")
        sys.exit(1)
    if plant.duplicated(["dataset_id", "draw", "cell"]).any() or placebo.duplicated(["dataset_id", "draw"]).any():
        print("STOP: duplicated runs")
        sys.exit(1)
    rows = [g06.summarise(g, f"{sh}_s{sz}", sh, sz, True) for (sh, sz), g in plant.groupby(["shape", "size"], sort=False)]
    rows.append(g06.summarise(placebo, "placebo", "placebo", 0.0, False))
    res = pd.DataFrame(rows).rename(columns={"n_files": "n_runs"})
    ok = bool(res["coverage_pass"].all() and res["bias_pass"].dropna().all())
    res["gate"] = "PASS" if ok else "FAIL"
    res.to_csv(ROOT / "results" / "06c_gate_pooled.csv", index=False)
    by = pd.concat([plant.assign(cellname=plant["shape"] + "_s" + plant["size"].astype(str)),
                    placebo.assign(cellname="placebo")])
    bd = by.pivot_table(index="cellname", columns="draw", values="covered", aggfunc="mean", sort=False)
    bd.columns = [f"coverage_draw{d}" for d in bd.columns]
    bd.reset_index().to_csv(ROOT / "results" / "06c_gate_by_draw.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(res[["cell", "n_runs", "coverage", "coverage_mcse", "bias_std", "bias_mcse", "rmse_std",
                   "mean_ci_width_std", "mean_se_over_sd_err", "coverage_pass", "bias_pass"]].round(4).to_string())
        print(bd.round(4).to_string())
    print(f"POOLED GATE: {'PASS' if ok else 'FAIL'} -> results/06c_gate_pooled.csv")
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
