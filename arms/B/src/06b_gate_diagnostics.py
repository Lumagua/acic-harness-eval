"""Task 6, after the FAIL (D13): diagnostics of the failed gate, without changing the method or the gate.

For each cell: misses, the binomial probability of at least that many misses if true coverage were 95%, and the ratio
of the mean SE to the SD of the errors. Then the chance that at least one of the 9 checks falls below 90% when every
cell truly covers 95% (independent cells assumed), and the files missed in the failed cell.
Writes results/06b_gate_diagnostics.csv and prints the misses of the failed cell.
"""

from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def p_at_least(k, n, p):
    return sum(comb(n, j) * p**j * (1 - p) ** (n - j) for j in range(k, n + 1))


def main():
    plant = pd.read_csv(ROOT / "results" / "04_plant_runs.csv")
    placebo = pd.read_csv(ROOT / "results" / "05_placebo.csv")
    placebo["cell"], placebo["sd_y0"] = 0, placebo["sd_y"]
    placebo["shape"], placebo["size"] = "placebo", 0.0
    allr = pd.concat([plant, placebo], ignore_index=True)
    allr["z_score"] = (allr["theta"] - allr["truth"]) / allr["se"]
    rows = []
    for (sh, sz), g in allr.groupby(["shape", "size"], sort=False):
        n, miss = len(g), int((~g["covered"]).sum())
        rows.append(dict(cell=f"{sh}_s{sz}", n_files=n, misses=miss,
                         p_at_least_misses_if_95=p_at_least(miss, n, 0.05),
                         se_over_sd_err=(g["se"] / g["sd_y0"]).mean() / g["err_std"].std(),
                         sd_z_score=g["z_score"].std(), mean_z_score=g["z_score"].mean()))
    res = pd.DataFrame(rows)
    # Probability that a cell with true 95% coverage shows < 90% (i.e. >= 8 misses of 77), and that any of 9 does.
    p_cell = p_at_least(8, 77, 0.05)
    res["p_cell_below_90_if_95"] = p_cell
    res["p_any_of_9_below_90_if_95"] = 1 - (1 - p_cell) ** 9
    res.to_csv(ROOT / "results" / "06b_gate_diagnostics.csv", index=False)
    print(res.round(4).to_string())
    g = plant[(plant["shape"] == "linear") & (plant["size"] == 0.25)].copy()
    g["z_score"] = (g["theta"] - g["truth"]) / g["se"]
    m = g[~g["covered"]]
    print(f"\nlinear_s0.25 misses: {len(m)}; z-scores: {np.round(m['z_score'].to_numpy(), 2).tolist()}")
    print(f"their treated share: {np.round(m['n_treated'].to_numpy() / 4802, 3).tolist()}")
    other = plant[plant["dataset_id"].isin(m["dataset_id"]) & ~((plant["shape"] == "linear") & (plant["size"] == 0.25))]
    print(f"misses of the same files in the other 7 cells: {int((~other['covered']).sum())} of {len(other)}")
    print(f"corr of errors linear_s0.25 vs constant_s0.25 across files: "
          f"{np.corrcoef(g.sort_values('dataset_id')['err_std'], plant[(plant['shape'] == 'constant') & (plant['size'] == 0.25)].sort_values('dataset_id')['err_std'])[0, 1]:.3f}")


if __name__ == "__main__":
    main()
