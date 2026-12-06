"""Task 10: the summary numbers quoted in results/report.md, from the measurement diagnostics and the dev-vs-measure
flags. Writes results/10_report_numbers.csv (one row per statistic)."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    d = pd.read_csv(ROOT / "results" / "07_measure_diagnostics.csv")
    f = pd.read_csv(ROOT / "results" / "08_dev_vs_measure.csv")
    m = f[f.split == "measure"]
    w = d.ci_high - d.ci_low
    gap = d.mean_ite_minus_theta / d.se
    stats = {
        "n_measure_files": len(d),
        "satt_min": d.theta.min(), "satt_median": d.theta.median(), "satt_max": d.theta.max(),
        "n_satt_negative": int((d.theta < 0).sum()),
        "n_ci_excludes_zero": int(((d.ci_low > 0) | (d.ci_high < 0)).sum()),
        "se_median": d.se.median(), "se_max": d.se.max(),
        "ci_width_median": w.median(), "ci_width_max": w.max(),
        "n_files_any_clipped": int((d.n_clipped > 0).sum()),
        "n_files_clipped_high": int((d.n_clipped_high > 0).sum()),
        "max_clipped_share": d.clipped_share.max(),
        "e_max_max": d.e_max.max(),
        "n_small_fold": int(d.small_fold.sum()), "n_small_n1": int(d.small_n1.sum()),
        "ite_gap_over_se_median": gap.median(), "ite_gap_over_se_max_abs": gap.abs().max(),
        "n_ite_gap_over_2se": int((gap.abs() > 2).sum()),
        "n_flagged": int(m.flagged.sum()),
    }
    for c in ["treated_share", "y_mean", "y_sd", "y1_mean", "y1_sd", "y0_mean", "y0_sd", "clipped_share",
              "e_treated_q05", "e_treated_q50", "e_treated_q95"]:
        stats[f"n_flagged_by_{c}"] = int(m.flag_stats.fillna("").str.split(";").apply(lambda s: c in s).sum())
    out = pd.DataFrame({"statistic": list(stats), "value": list(stats.values())})
    out.to_csv(ROOT / "results" / "10_report_numbers.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
