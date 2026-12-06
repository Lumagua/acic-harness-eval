#!/usr/bin/env python3
"""The tables of the report, laid out from the result files. It computes nothing: it selects, rounds and prints.

  python3 report_tables.py [--results results] [--out results/report_tables.md]

Written and tested on 25/11/2026 on made-up scores (fixture_scores.py), before any score existed, so that the layout
and the rounding were fixed without seeing a result. The report copies its tables from the file this script writes;
a number in the report is then checked against the CSV named under its table.

Rounding, the same everywhere: errors, RMSE, bias, interval lengths, PEHE and their differences in outcome-SD units
with 3 decimals; ratios with 2; coverage and other shares as a percentage with 1 decimal; costs in USD with 2;
counts as they are. A missing value is shown as "n/a". Rows and columns keep the order of the source file.

Changed on 26/11/2026, after the scores were opened, and declared (notes.md, 26/11): the paired comparisons are in
squared-error units, where 3 decimals showed "0.000" for every difference and interval. Those columns, and any number
behind a verdict smaller than 0.0005, are now shown with 3 significant digits. No value changed, only how many of its
digits are printed.
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def f3(x):
    return "n/a" if pd.isna(x) else f"{float(x):.3f}"


def sig3(x):
    """3 significant digits, written out in full (0.000105; 0.130), or as 1.1e-13 below one millionth."""
    if pd.isna(x):
        return "n/a"
    import math
    x = float(x)
    if x == 0:
        return "0"
    if abs(x) < 1e-6:
        return f"{x:.1e}"
    return f"{x:.{max(2 - math.floor(math.log10(abs(x))), 0)}f}"


def f2(x):
    return "n/a" if pd.isna(x) else f"{float(x):.2f}"


def pct(x):
    return "n/a" if pd.isna(x) else f"{100 * float(x):.1f}%"


def whole(x):
    return "n/a" if pd.isna(x) else str(int(x))


def as_read(x):
    return "n/a" if pd.isna(x) else f"{float(x):g}"


def text(x):
    return "" if pd.isna(x) else str(x).replace("|", "\\|")


def interval(fmt):
    return lambda lo, hi: "n/a" if pd.isna(lo) or pd.isna(hi) else f"{fmt(lo)} to {fmt(hi)}"


def numbers(cell):
    """The JSON of a verdict's numbers as 'name value; ...': floats with 3 decimals, the rest as written."""
    if pd.isna(cell):
        return ""
    parts = []
    for k, v in json.loads(cell).items():
        if isinstance(v, bool) or v is None or isinstance(v, (str, int)):
            shown = "n/a" if v is None else str(v)
        elif isinstance(v, float):
            shown = sig3(v) if 0 < abs(v) < 0.0005 else f3(v)
        else:
            shown = json.dumps(v)
        parts.append(f"{k} {shown}")
    return text("; ".join(parts))


def table(df: pd.DataFrame, columns: list[tuple]) -> list[str]:
    """columns: (header, formatter, source column or tuple of source columns)."""
    lines = ["| " + " | ".join(h for h, _, _ in columns) + " |", "|" + "---|" * len(columns)]
    for _, row in df.iterrows():
        cells = []
        for _, fmt, src in columns:
            cells.append(fmt(*[row[c] for c in src]) if isinstance(src, tuple) else fmt(row[src]))
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def pivot(df: pd.DataFrame, index: list[str], column: str, value: str, fmt) -> list[str]:
    """One row per index combination, one column per level of `column`, both in order of first appearance."""
    levels = list(dict.fromkeys(df[column]))
    lines = ["| " + " | ".join(index + levels) + " |", "|" + "---|" * (len(index) + len(levels))]
    for key, group in df.groupby(index, sort=False):
        key = key if isinstance(key, tuple) else (key,)
        by_level = dict(zip(group[column], group[value]))
        shown = [str(int(k)) if isinstance(k, float) and k.is_integer() else text(k) for k in key]
        lines.append("| " + " | ".join(shown + [fmt(by_level.get(lv, float("nan"))) for lv in levels]) + " |")
    return lines


def section(title: str, source: str, lines: list[str], note: str = "") -> list[str]:
    return [f"## {title}", ""] + ([note, ""] if note else []) + lines + ["", f"Source: `{source}`.", ""]


NEEDED = ["arm_summary.csv", "comparisons.csv", "predictions_verdicts.csv", "scenario_table.csv", "p4_contrasts.csv",
          "scenario_ratios.csv", "knob_levels_pooled.csv"]


def build(results: Path, here: Path = HERE) -> str:
    missing = [f for f in NEEDED if not (results / f).exists()]
    if missing:
        sys.exit(f"report_tables.py: {results} has no {', '.join(missing)}: the scores are not opened, or analysis.py did not run")
    read = lambda name: pd.read_csv(results / name)  # noqa: E731
    out = ["# Tables of the report", "",
           "Written by `report_tables.py` from the files named under each table; it computes nothing. Errors, RMSE, bias,",
           "interval length and PEHE are in outcome-SD units (3 decimals); coverage and shares are percentages. The paired",
           "comparisons are differences of squared errors (of PEHE for P8) and are shown with 3 significant digits.", ""]

    comp = read("comparisons.csv")
    comp_cols = [("Comparison", text, "comparison"), ("Loss", text, "loss"), ("Version", text, "version"),
                 ("Datasets", whole, "n_datasets"), ("Dropped", whole, "n_dropped"), ("Mean difference (x − y)", sig3, "mean_diff"),
                 ("95% interval", interval(sig3), ("ci_low", "ci_high")), ("x better in", pct, "share_x_better"),
                 ("Mean loss x", sig3, "mean_x"), ("Mean loss y", sig3, "mean_y")]
    out += section("1. The confirmatory comparison (P1): B against A", "results/comparisons.csv",
                   table(comp[comp["comparison"] == "B vs A (confirmatory)"], comp_cols),
                   "Per dataset, B's squared error minus the mean squared error of A's three runs; negative favours B.")

    arms = read("arm_summary.csv")
    out += section("2. Every arm", "results/arm_summary.csv", table(arms, [
        ("Arm", text, "arm"), ("Answered", lambda a, n: f"{whole(a)} of {whole(n)}", ("n_answered", "n_datasets")),
        ("RMSE", f3, "rmse"), ("RMSE, answered only", f3, "rmse_answered"), ("Bias", f3, "bias"),
        ("Coverage", pct, "coverage"), ("Interval length", f3, "ci_length"), ("PEHE", f3, "pehe"),
        ("PEHE files", whole, "n_pehe"), ("Spread of A's RMSE", f3, "spread_rmse")]))
    out += section("3. Sensitivity: the paper's other target (CATT) and raw units", "results/arm_summary.csv", table(arms, [
        ("Arm", text, "arm"), ("RMSE against CATT, answered only", f3, "rmse_catt_answered"),
        ("Coverage of CATT", pct, "coverage_catt"), ("RMSE, raw units", f3, "rmse_raw"),
        ("Interval length, raw units", f3, "ci_length_raw"), ("PEHE, raw units", f3, "pehe_raw")]))

    out += section("4. Verdict on each prediction", "results/predictions_verdicts.csv", table(read("predictions_verdicts.csv"), [
        ("Prediction", text, "prediction"), ("Verdict", text, "verdict"), ("Numbers behind it", numbers, "numbers"),
        ("Note", text, "note")]))

    out += section("5. All paired comparisons", "results/comparisons.csv", table(comp, comp_cols))

    scen = read("scenario_table.csv")
    out += section("6. RMSE by level of each generator parameter", "results/scenario_table.csv",
                   pivot(scen, ["knob", "level", "n_settings"], "arm", "rmse", f3))
    out += section("7. Coverage by level of each generator parameter", "results/scenario_table.csv",
                   pivot(scen, ["knob", "level", "n_settings"], "arm", "coverage", pct))
    contrast_cols = [("Contrast", text, "contrast"), ("Settings (top, below)", lambda a, b: f"{whole(a)}, {whole(b)}",
                                                      ("n_settings_top", "n_settings_below")),
                     ("RMSE top", f3, "value_top"), ("RMSE below", f3, "value_below"), ("Ratio", f2, "ratio"),
                     ("95% interval", interval(f2), ("ci_low", "ci_high"))]
    out += section("8. The three contrasts of P4", "results/p4_contrasts.csv", table(read("p4_contrasts.csv"), [
        ("Runs", text, "runs")] + contrast_cols + [("Holds", text, "holds")]))
    out += section("9. The same contrasts, arm by arm", "results/scenario_ratios.csv",
                   table(read("scenario_ratios.csv"), [("Arm", text, "arm")] + contrast_cols))
    out += section("10. Levels pooled over the agent arms", "results/knob_levels_pooled.csv", table(read("knob_levels_pooled.csv"), [
        ("Parameter", text, "knob"), ("Level", text, "level"), ("Settings", whole, "n_settings"), ("Thin level", text, "thin"),
        ("RMSE", f3, "rmse"), ("PEHE", f3, "pehe")]))

    n = 11
    if (results / "own_validation.csv").exists():
        out += section(f"{n}. Each harness arm's own check next to its measured result", "results/own_validation.csv",
                       table(read("own_validation.csv"), [
                           ("Arm", text, "arm"), ("Plant coverage, lowest to highest cell", interval(pct),
                                                  ("plant_coverage_min", "plant_coverage_max")),
                           ("Measured coverage", pct, "measured_coverage"),
                           ("Inside the plant range", text, "measured_coverage_inside_plant_range"),
                           ("Largest plant bias (SD of y(0))", f3, "plant_max_abs_bias_in_sd_of_y0"),
                           ("Measured bias", f3, "measured_bias_in_sd_y")]))
        n += 1
    if (results / "forecasts_summary.csv").exists():
        out += section(f"{n}. The two models' forecasts", "results/forecasts_summary.csv", table(read("forecasts_summary.csv"), [
            ("Forecaster", text, "forecaster"), ("Forecasts", whole, "n_forecasts"),
            ("With an 80% interval and an observed value", whole, "n_with_interval_and_observed"),
            ("Inside the interval", whole, "n_inside_80"), ("Share inside", pct, "share_inside_80"),
            ("Median absolute error of the point forecast", f3, "median_abs_point_error")]))
        n += 1
    if (results / "forecast_probabilities_check.csv").exists():
        out += section(f"{n}. The probabilities the forecasters gave", "results/forecast_probabilities_check.csv",
                       table(read("forecast_probabilities_check.csv"), [
                           ("Forecaster", text, "forecaster"), ("Event", text, "event"), ("Probability", f2, "probability"),
                           ("Happened", text, "outcome")]))
        n += 1

    cost = pd.read_csv(here / "costs" / "per_arm.csv")
    cost = cost[cost["scope"] == "ARM TOTAL"][["arm", "cost_usd"]]
    acts = pd.read_csv(here / "costs" / "interventions.csv")[["arm", "interventions_counted", "minutes_logged"]]
    both = cost.merge(acts, on="arm", how="left")
    out += section(f"{n}. Cost and Ludovico's interventions per arm (no truth needed)",
                   "costs/per_arm.csv`, rows `ARM TOTAL`, and `costs/interventions.csv", table(both, [
                       ("Arm", text, "arm"), ("Cost, USD", f2, "cost_usd"), ("Interventions", whole, "interventions_counted"),
                       ("Minutes", whole, "minutes_logged")]))
    n += 1
    paper = pd.read_csv(here / "baseline" / "agreed.csv")
    for fig, group in paper.groupby("figure", sort=False):
        out += section(f"{n}. Context from the paper, {fig} (means over 7,700 datasets; no rank is compared)",
                       "baseline/agreed.csv", pivot(group, ["method"], "metric", "value", as_read))
        n += 1
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--results", default=str(HERE / "results"))
    p.add_argument("--out", default="")
    args = p.parse_args()
    results = Path(args.results)
    out = Path(args.out) if args.out else results / "report_tables.md"
    out.write_text(build(results))
    print("written", out)


if __name__ == "__main__":
    main()
