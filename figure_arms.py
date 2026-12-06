#!/usr/bin/env python3
"""Figure 1 of `report/analysis.md`: RMSE and coverage of each arm, with their 95% intervals.

  python3 figure_arms.py            writes results/figure_arms.png

Reads only `results/posthoc_intervals.csv` (written by `posthoc_intervals.py`; the intervals are one arm at a time and
were added after the scores, `report/error_analysis.md`, E48). It computes nothing: it draws the values and intervals
of that file for A1, A2, A3, B and C (identical, one row), C-all and R-BART. R-OLS is off the scale; R-BART-plain and
the mean of A's runs are not drawn.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SRC = HERE / "results" / "posthoc_intervals.csv"
OUT = HERE / "results" / "figure_arms.png"
ROWS = [("A1", "A1"), ("A2", "A2"), ("A3", "A3"), ("B", "B and C"), ("C-all", "C-all"), ("R-BART", "R-BART")]


def main() -> None:
    with open(SRC, newline="", encoding="utf-8") as f:
        data = {r["arm"]: r for r in csv.DictReader(f)}
    labels = [lab for _, lab in ROWS]
    ys = list(range(len(ROWS)))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), dpi=150, sharey=True)
    panels = [
        (axes[0], "rmse", "RMSE (outcome-SD units)", None),
        (axes[1], "coverage", "Coverage of the 95% interval", 0.95),
    ]
    for ax, key, xlabel, ref in panels:
        for y, (arm, _) in zip(ys, ROWS):
            r = data[arm]
            v, lo, hi = float(r[key]), float(r[key + "_ci_low"]), float(r[key + "_ci_high"])
            ax.errorbar(v, y, xerr=[[v - lo], [hi - v]], fmt="o", color="#1f4e79", ecolor="#1f4e79",
                        capsize=3, markersize=5, linewidth=1.5)
        if ref is not None:
            ax.axvline(ref, color="#b03030", linestyle="--", linewidth=1.2, label="95%")
            ax.legend(loc="lower left", frameon=False, fontsize=9)
        ax.set_xlabel(xlabel)
        ax.set_yticks(ys)
        ax.set_yticklabels(labels)
        ax.set_ylim(-0.6, len(ROWS) - 0.4)
        ax.grid(axis="x", color="#dddddd", linewidth=0.8)
        ax.set_axisbelow(True)
    axes[0].set_xlim(left=0)
    fig.tight_layout()
    fig.savefig(OUT, format="png", dpi=150, metadata={"Software": "matplotlib"})


if __name__ == "__main__":
    main()
