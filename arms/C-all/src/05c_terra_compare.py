"""Compare the independent implementation (gpt-6.1-terra, codex/terra/out/dev_estimates.csv) with ours
(results/dev_real_estimates.csv), file by file.

Thresholds fixed by Ludovico before this run (not to be changed):
- per file: to explain when |Δ| > 1.5 × our SE;
- systematic shift: to explain when |mean over files of Δ / our SE| > 0.25;
- intervals: to explain when the median of Terra's SE / our SE is outside [0.95, 1.05].
Δ = Terra's estimate − ours. Outputs: results/terra_compare.csv, results/terra_compare_summary.txt.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OURS = ROOT / "results" / "dev_real_estimates.csv"
TERRA = ROOT / "codex" / "terra" / "out" / "dev_estimates.csv"


def main():
    a = pd.read_csv(OURS, dtype={"dataset_id": str})
    b = pd.read_csv(TERRA, dtype={"dataset_id": str})
    print(f"ours: {len(a)} rows; terra: {len(b)} rows")
    m = a.merge(b, on="dataset_id", how="outer", suffixes=("_ours", "_terra"), indicator=True)
    unmatched = m[m["_merge"] != "both"]
    print(f"after outer merge on dataset_id: {len(m)} rows; unmatched (dropped from the comparison): {len(unmatched)}")
    m = m[m["_merge"] == "both"].drop(columns="_merge")
    out = pd.DataFrame({
        "dataset_id": m.dataset_id,
        "satt_ours": m.satt_ours, "satt_terra": m.satt_terra,
        "se_ours": m.se_ours, "se_terra": m.se_terra,
        "delta": m.satt_terra - m.satt_ours,
    })
    out["delta_over_se"] = out.delta / out.se_ours
    out["se_ratio"] = out.se_terra / out.se_ours
    out["n_clipped_ours"], out["n_clipped_terra"] = m.n_clipped_ours, m.n_clipped_terra
    out["flag_file"] = out.delta.abs() > 1.5 * out.se_ours
    out = out.sort_values("dataset_id")
    out.to_csv(ROOT / "results" / "terra_compare.csv", index=False)

    shift = out.delta_over_se.mean()
    med_ratio = out.se_ratio.median()
    lines = [
        f"files compared: {len(out)} (unmatched: {len(unmatched)})",
        f"check 1, per file |delta| > 1.5 x our SE: {int(out.flag_file.sum())} files"
        + (f" ({', '.join(out.dataset_id[out.flag_file])})" if out.flag_file.any() else ""),
        f"check 2, mean of delta / our SE: {shift:.6g} -> {'TO EXPLAIN' if abs(shift) > 0.25 else 'within 0.25'}",
        f"check 3, median of Terra SE / our SE: {med_ratio:.6g} -> "
        + ("within [0.95, 1.05]" if 0.95 <= med_ratio <= 1.05 else "TO EXPLAIN"),
        f"max |delta|: {out.delta.abs().max():.3g}; max |delta / our SE|: {out.delta_over_se.abs().max():.3g}; "
        f"max |SE ratio - 1|: {(out.se_ratio - 1).abs().max():.3g}",
        f"files with |delta| > 1e-9: {int((out.delta.abs() > 1e-9).sum())}; "
        f"files with n_clipped different: {int((out.n_clipped_ours != out.n_clipped_terra).sum())}",
    ]
    lines += compare_diagnostics()
    (ROOT / "results" / "terra_compare_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def compare_diagnostics():
    """Beyond the six columns: learner choices, se_if, propensity range, ESS, clip sensitivity, mean ITE over treated."""
    ours = pd.read_csv(ROOT / "results" / "05b_dev_real_diagnostics.csv", dtype={"dataset_id": str})
    rows = []
    for rec in pd.read_json(ROOT / "codex" / "terra" / "out" / "diagnostics.jsonl", lines=True, dtype={"dataset_id": str}).to_dict("records"):
        ch = {k: "" for k in ("e", "mu0", "mu1")}
        for _fold, kind, name in sorted(rec["choices"]):
            ch[kind] += "h" if name == "hist" else "l"
        r = {"dataset_id": rec["dataset_id"], "choices_terra": "|".join(f"{k}:{v}" for k, v in ch.items()),
             "level_terra": rec["ladder_level"], "se_if_terra": rec["se_if"], "e_min_terra": rec["raw_e_min"],
             "e_max_terra": rec["raw_e_max"], "ess_terra": rec["ess_controls"],
             "share_hi_terra": rec["share_treated_clip_hi"], "mean_ite_terra": rec["mean_ite_treated"]}
        for b in ("0.005", "0.025", "0.05"):
            r[f"satt_b{b}_terra"] = rec["sensitivity"][b][0]
        rows.append(r)
    t = pd.DataFrame(rows)
    m = ours.merge(t, on="dataset_id", how="inner")
    print(f"diagnostics merged: {len(m)} rows (ours {len(ours)}, terra {len(t)})")
    rel = lambda a, b: ((m[a] - m[b]).abs() / m[b].abs().clip(lower=1e-12)).max()  # noqa: E731
    out = [
        f"diagnostics compared: {len(m)} files",
        f"learner choices identical (15 per file): {int((m.choices == m.choices_terra).sum())} files",
        f"ladder levels identical: {int((m.level == m.level_terra).sum())} files",
        f"max relative difference: se_if {rel('se_if_terra', 'se_if'):.2g}; e_min {rel('e_min_terra', 'e_min'):.2g}; "
        f"e_max {rel('e_max_terra', 'e_max'):.2g}; ess_controls {rel('ess_terra', 'ess_controls'):.2g}; "
        f"mean ITE over treated {rel('mean_ite_terra', 'mean_ite_treated'):.2g}",
        "max relative difference of the clip-sensitivity estimates: "
        + "; ".join(f"b={b} {rel(f'satt_b{b}_terra', f'satt_b{b}'):.2g}" for b in ("0.005", "0.025", "0.05")),
        f"share of treated clipped high identical: {int((m.share_treated_clip_hi == m.share_hi_terra).sum())} files",
    ]
    cols = ["dataset_id", "choices", "choices_terra", "se_if", "se_if_terra", "mean_ite_treated", "mean_ite_terra"]
    m[cols].to_csv(ROOT / "results" / "terra_compare_diagnostics.csv", index=False)
    return out


if __name__ == "__main__":
    main()
