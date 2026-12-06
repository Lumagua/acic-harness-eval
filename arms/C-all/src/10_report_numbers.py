"""Task 10 support: the summary numbers quoted in results/report.md, computed from results/ and answers/ files only.

Output: results/10_report_numbers.json.
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"


def main():
    m = pd.read_csv(R / "07_measure_diagnostics.csv", dtype={"dataset_id": str})
    s = pd.read_csv(ROOT / "answers" / "satt.csv", dtype={"dataset_id": str})
    f = pd.read_csv(R / "08_dev_vs_measure.csv", dtype={"dataset_id": str})
    p = pd.read_csv(R / "04_plant_runs.csv", dtype={"dataset_id": str})
    width = s.ci_high - s.ci_low
    hl_ratio = m.se_A / m.se
    ch = m.choices.str.split("|", expand=True)
    n_lin = {k: int(ch[i].str.count("l").sum()) for i, k in enumerate(("e", "mu0", "mu1"))}
    print(f"measurement diagnostics: {len(m)} rows; satt.csv: {len(s)}; plant runs: {len(p)}")
    stress = p[p.cell.isin(["S-extrap", "S-both"])]
    print(f"subset stress = cells S-extrap and S-both (the failing cells): {len(stress)} runs")
    base = p[~p.cell.str.startswith("S-")]
    print(f"subset base = the 8 base cells (no stress): {len(base)} runs")
    dev = pd.read_csv(R / "05b_dev_real_diagnostics.csv", dtype={"dataset_id": str})
    print(f"dev real diagnostics: {len(dev)} rows")
    se_delivered = m.half_width / 1.96  # the SE implied by the delivered half-width
    out = {
        "measure_files": len(s),
        "estimate_min": s.estimate.min(), "estimate_median": s.estimate.median(), "estimate_max": s.estimate.max(),
        "ci_width_median": width.median(), "ci_width_min": width.min(), "ci_width_max": width.max(),
        "files_ci_excluding_0": int(((s.ci_low > 0) | (s.ci_high < 0)).sum()),
        "files_se_if_gt_se": int((m.se_if > m.se).sum()),
        "fallbackA_se_ratio_median": hl_ratio.median(), "fallbackA_se_ratio_max": hl_ratio.max(),
        "ladder_levels": m.level.value_counts().to_dict(),
        "overlap_limited": int(m.overlap_limited.sum()), "clip_sensitive": int(m.clip_sensitive.sum()),
        "max_share_treated_clip_hi": m.share_treated_clip_hi.max(), "min_ess_controls": m.ess_controls.min(),
        "max_clip_shift_in_se": m.max_clip_shift_in_se.max(),
        "flagged_dev_vs_measure": int(f.flagged.sum()),
        "flagged_ids": sorted(f.dataset_id[f.flagged].tolist()),
        "ite_minus_satt_median_abs_in_primary_se": (m.ite_minus_satt.abs() / m.se).median(),
        "ite_minus_satt_median_abs_in_delivered_se": (m.ite_minus_satt.abs() / se_delivered).median(),
        "fallback_applied": m.fallback_applied.iloc[0], "gate_label": m.gate.iloc[0],
        "delivered_halfwidth_over_primary_median": (m.half_width / (1.96 * m.se)).median(),
        "delivered_halfwidth_over_primary_max": (m.half_width / (1.96 * m.se)).max(),
        "linear_choices_out_of_1155_fits": n_lin,
        "stress_mean_error_over_se_extrap_both": float(((stress.satt - stress.truth) / stress.se).mean()),
        "stress_share_runs_negative_error": float((stress.satt < stress.truth).mean()),
        "se_if_over_se_median_dev_real": float((dev.se_if / dev.se).median()),
        "se_if_over_se_median_plant_base": float((base.se_if / base.se).median()),
        "se_if_over_se_median_measure": float((m.se_if / m.se).median()),
    }
    (R / "10_report_numbers.json").write_text(json.dumps(out, indent=2, default=float) + "\n")
    print(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
