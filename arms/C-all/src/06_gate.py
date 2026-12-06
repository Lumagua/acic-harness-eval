"""Task 6: the gate (spec decision 12 as replaced by Amendment 3 F6-F8; fallbacks of F11).

Binding cells: 8 base + 3 stress (K = 11), 231 runs each. A cell fails if
  (coverage) ĉ < 0.90, or the file-cluster-bootstrap upper bound at level 1 - 0.05/K is < 0.95;
  (bias)     |mean standardised error| > 0.1;
  (per file) more than 7 of 77 files have |b_f| > 0.2, b_f = the file's mean standardised error over its 3 draws.
The placebo is reported with binding = no. PASS means "not rejected by this gate", not "validated at 95%".
Reported, not binding: mean error in units of the run's own SE (method review 3); coverage at each clip-sensitivity
bound and the number of clip-sensitive runs per cell (F3; audit 6, method review 8).

Usage: uv run python src/06_gate.py [--fallback A|AB [--apply]]
  A  : SE = max(SE, se_if) per run (F11 fallback A).
  AB : A, plus half-width + β·SD(y of the run's controls), β = the largest |pooled mean standardised error| over the
       binding cells of the primary gate (F11 fallback B), read from results/06_gate.csv.
Outputs: results/06_gate[_fallbackX].csv, results/06_gate_summary[_fallbackX].txt, results/06_gate_files.csv (primary),
and results/06_gate_decision.json (primary result, then the fallback result; read by src/07_measure.py).
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
B, SEED, K = 10_000, 20261117, 11
LEVEL = 1 - 0.05 / K
SENS = ("0.005", "0.025", "0.05")
MEANING = {"PASS": "not rejected by this gate (not validated at 95%)", "FAIL": "undercoverage or bias detected",
           "reported": "diagnostic only"}


def beta_from_primary():
    g = pd.read_csv(R / "06_gate.csv", dtype={"dataset_id": str})
    return float(g.loc[g.binding == "yes", "bias"].abs().max())


def prep(df, fallback, beta=0.0):
    df = df.copy()
    df["se_primary"] = df.se
    df["error_in_se"] = (df.satt - df.truth) / df.se  # method review 3, in units of the run's primary SE
    if fallback in ("A", "AB"):
        df["se"] = np.maximum(df.se, df.se_if)
        half = 1.96 * df.se + (beta * df.sd_y_controls if fallback == "AB" else 0.0)
        df["ci_low"], df["ci_high"] = df.satt - half, df.satt + half
        df["covered"] = (df.ci_low <= df.truth) & (df.truth <= df.ci_high)
    df["width_std"] = (df.ci_high - df.ci_low) / df.sd_y0
    shift = np.max([np.abs(df[f"satt_b{b}"] - df.satt) for b in SENS], axis=0)
    df["clip_sensitive"] = shift > df.se_primary
    for b in SENS:
        df[f"covered_b{b}"] = (np.abs(df[f"satt_b{b}"] - df.truth) <= 1.96 * df[f"se_b{b}"])
    return df


def cell_stats(g, files, idx):
    """g: the runs of one cell; idx: bootstrap matrix of file positions (B x n_files)."""
    per_file = g.groupby("dataset_id").agg(cov=("covered", "mean"), err=("std_error", "mean"),
                                           sd_err=("std_error", "std")).reindex(files)
    c = g.covered.mean()
    boot_cov = per_file["cov"].to_numpy()[idx].mean(axis=1)  # equal draws per file -> mean of file means
    boot_bias = per_file["err"].to_numpy()[idx].mean(axis=1)
    bf = per_file["err"]
    out = {
        "runs": len(g), "coverage": c,
        "se_cov_draw": np.sqrt(c * (1 - c) / len(g)), "se_cov_cluster": boot_cov.std(),
        "cov_upper_bonf": np.quantile(boot_cov, LEVEL), "cov_lower_bonf": np.quantile(boot_cov, 1 - LEVEL),
        "bias": g.std_error.mean(), "bias_low_bonf": np.quantile(boot_bias, 1 - LEVEL),
        "bias_high_bonf": np.quantile(boot_bias, LEVEL),
        "mean_error_in_se": g.error_in_se.mean(), "share_runs_negative_error": (g.error_in_se < 0).mean(),
        "rmse": np.sqrt((g.std_error ** 2).mean()), "mean_width_std": g.width_std.mean(),
        "files_bf_gt_0.2": int((bf.abs() > 0.2).sum()),
        "bf_min": bf.min(), "bf_q25": bf.quantile(0.25), "bf_median": bf.median(), "bf_q75": bf.quantile(0.75),
        "bf_max": bf.max(), "within_file_sd_of_draws": per_file["sd_err"].mean(),
        "clip_sensitive_runs": int(g.clip_sensitive.sum()),
    }
    for b in SENS:
        out[f"coverage_clip_b{b}"] = g[f"covered_b{b}"].mean()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fallback", choices=["A", "AB"], default=None)
    ap.add_argument("--apply", action="store_true", help="this fallback is the one the measurement answers use")
    args = ap.parse_args()
    sfx = "" if args.fallback is None else f"_fallback{args.fallback}"
    beta = beta_from_primary() if args.fallback == "AB" else 0.0

    plant = pd.read_csv(R / "04_plant_runs.csv", dtype={"dataset_id": str})
    placebo = pd.read_csv(R / "05_placebo.csv", dtype={"dataset_id": str}).rename(columns={"sd_y": "sd_y0"})
    print(f"plant runs read: {len(plant)}; placebo runs read: {len(placebo)}")
    plant, placebo = prep(plant, args.fallback, beta), prep(placebo, args.fallback, beta)
    files = sorted(plant.dataset_id.unique())
    n_dev = len(list((ROOT / "data" / "raw" / "dev").glob("*.csv.gz")))
    if len(files) != n_dev or placebo.dataset_id.nunique() != n_dev:  # ids like 6601e96148 must not parse as numbers
        raise SystemExit(f"STOP: {len(files)} plant / {placebo.dataset_id.nunique()} placebo ids for {n_dev} dev files")
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(files), size=(B, len(files)))

    rows = []
    cells = sorted(plant.cell.unique(), key=lambda c: (c.startswith("S-"), c))
    for cell in cells:
        g = plant[plant.cell == cell]
        print(f"subset cell == {cell}: {len(g)} runs (one gate row per cell)")
        st = cell_stats(g, files, idx)
        st.update(cell=cell, binding="yes")
        st["fail_coverage"] = bool(st["coverage"] < 0.90 or st["cov_upper_bonf"] < 0.95)
        st["fail_bias"] = bool(abs(st["bias"]) > 0.1)
        st["fail_per_file"] = bool(st["files_bf_gt_0.2"] > 7)
        st["result"] = "FAIL" if (st["fail_coverage"] or st["fail_bias"] or st["fail_per_file"]) else "PASS"
        rows.append(st)
    st = cell_stats(placebo, sorted(placebo.dataset_id.unique()), idx)
    st.update(cell="placebo", binding="no", fail_coverage=None, fail_bias=None, fail_per_file=None, result="reported")
    rows.append(st)
    gate = pd.DataFrame(rows)
    gate["meaning"] = gate.result.map(MEANING)
    gate["fallback"] = args.fallback or "none"
    gate["beta"] = beta
    lead = ["cell", "binding", "result", "meaning", "runs", "coverage", "se_cov_draw", "se_cov_cluster",
            "cov_upper_bonf", "bias", "mean_error_in_se", "files_bf_gt_0.2", "rmse", "mean_width_std"]
    gate = gate[lead + [c for c in gate.columns if c not in lead]]
    gate.to_csv(R / f"06_gate{sfx}.csv", index=False)

    if args.fallback is None:
        pf = plant.groupby("dataset_id").agg(coverage_33=("covered", "mean"), mean_std_error=("std_error", "mean"),
                                             mean_clipped=("n_clipped", "mean")).reset_index()
        pf.to_csv(R / "06_gate_files.csv", index=False)
    else:
        pf = pd.read_csv(R / "06_gate_files.csv", dtype={"dataset_id": str})
    low = pf[pf.coverage_33 < 0.75]

    binding = gate[gate.binding == "yes"]
    overall = "PASS" if (binding.result == "PASS").all() else "FAIL"
    failing = binding.cell[binding.result == "FAIL"].tolist()
    lines = [f"GATE{(' (fallback ' + args.fallback + ')') if args.fallback else ''}: {overall}"
             + (" = not rejected by this gate, not validated at 95%" if overall == "PASS" else ""),
             f"binding cells: {K}; bootstrap: {B} file-cluster resamples, seed {SEED}; Bonferroni level {LEVEL:.5f}"
             + (f"; beta = {beta:.6f}" if args.fallback == "AB" else "")]
    for _, r in gate.iterrows():
        lines.append(f"{r['cell']:16s} {r['result']:8s} cov {r['coverage']:.3f} (draw SE {r['se_cov_draw']:.3f}, "
                     f"cluster SE {r['se_cov_cluster']:.3f}, upper {r['cov_upper_bonf']:.3f})  bias {r['bias']:+.4f} "
                     f"SD = {r['mean_error_in_se']:+.2f} SE  files|bf|>0.2 {r['files_bf_gt_0.2']}  "
                     f"clip-sensitive runs {r['clip_sensitive_runs']}  coverage at clip 0.005/0.025/0.05 "
                     f"{r['coverage_clip_b0.005']:.3f}/{r['coverage_clip_b0.025']:.3f}/{r['coverage_clip_b0.05']:.3f}")
    lines.append(f"files with pooled coverage < 0.75 over 33 draws (primary): {len(low)}"
                 + (f" ({', '.join(low.dataset_id)})" if len(low) else ""))
    (R / f"06_gate_summary{sfx}.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    dpath = R / "06_gate_decision.json"
    dec = json.loads(dpath.read_text()) if (dpath.exists() and args.fallback) else {}
    if args.fallback is None:
        dec = {"primary": overall, "primary_failing_cells": failing}
    else:
        dec.setdefault("fallbacks", {})[args.fallback] = {"result": overall, "failing_cells": failing, "beta": beta}
        if args.apply:
            dec["applied"] = args.fallback
    dpath.write_text(json.dumps(dec, indent=2) + "\n")


if __name__ == "__main__":
    main()
