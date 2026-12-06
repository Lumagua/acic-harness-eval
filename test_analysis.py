#!/usr/bin/env python3
"""Tests of analysis.py on made-up answers scored by the real score.py against a synthetic truth.

Run: python3 test_analysis.py (exit 0 = all pass). Reads results/knobs.csv (the real 77 settings) and no truth.

Synthetic truth: 77 settings x 3 datasets, 4 units each (2 treated), SATT = 2, CATT = 2.5, sd_y = sqrt(5/3).
An arm with error e (in sd_y units) reports 2 + e * sd_y. Expected values are computed here by hand or by plain
loops, never by calling analysis.py's own functions.
"""

import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SD = math.sqrt(5 / 3)
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("PASS" if ok else "FAIL", name, f"| {detail}" if detail else "")


def close(a, b, tol=1e-9):
    return a is not None and b is not None and not pd.isna(a) and math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol)


def run(script, *args):
    p = subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[-2000:])
    return p.stdout


knobs = pd.read_csv(HERE / "results" / "knobs.csv", dtype=str)
knobs["setting"] = knobs["setting"].astype(int)
STEP_TRT = set(knobs.loc[knobs["model.trt"] == "step", "setting"])
STEP_RSP = set(knobs.loc[knobs["model.rsp"] == "step", "setting"])
HIGH = set(knobs.loc[knobs["te.hetero"] == "high", "setting"])
IDS = [(f"s{s:02d}k{k}", s) for s in range(1, 78) for k in range(3)]


def make_truth(root: Path):
    truth = root / "truth"
    (truth / "units").mkdir(parents=True)
    rows = []
    for did, s in IDS:
        y0 = np.array([0.0, 1.0, 2.0, 3.0])
        y1 = y0 + np.array([1.0, 3.0, 5.0, 7.0])
        pd.DataFrame({"z": [1, 1, 0, 0], "y.0": y0, "y.1": y1, "mu.0": y0, "mu.1": y1, "e": 0.5}).to_csv(
            truth / "units" / f"{did}.csv.gz", index=False)
        rows.append({"dataset_id": did, "split": "measure", "setting": s, "seed": 1, "n": 4, "n_treated": 2,
                     "satt": 2.0, "catt": 2.5})
    pd.DataFrame(rows).to_csv(truth / "datasets.csv", index=False)
    return truth


def b_error(setting):  # B and C: twice the error where the treatment model is a step function
    return 0.20 if setting in STEP_TRT else 0.10


# arm -> (error by setting, half-width of the interval, constant offset of every individual effect)
DESIGN = {
    "A1": (lambda s: 0.30, 0.35, 2.0), "A2": (lambda s: 0.20, 0.10, 2.0), "A3": (lambda s: 0.40, 0.50, 2.0),
    "B": (b_error, 0.15, 1.0), "C": (b_error, 0.15, 1.0), "C-all": (lambda s: 0.15, 0.30, 1.0),
    "R-BART": (lambda s: 0.12, 0.20, 0.5), "R-BART-plain": (lambda s: 0.13, 0.20, 0.5), "R-OLS": (lambda s: 0.50, 0.20, 3.0),
}


def write_arm(root: Path, arm: str, drop_rows=(), drop_ite=()):
    err, half, ite_off = DESIGN[arm]
    d = root / "answers" / arm
    (d / "ite").mkdir(parents=True)
    rows = [{"dataset_id": did, "estimate": 2 + err(s) * SD, "ci_low": 2 + (err(s) - half) * SD,
             "ci_high": 2 + (err(s) + half) * SD} for did, s in IDS if did not in drop_rows]
    pd.DataFrame(rows).to_csv(d / "satt.csv", index=False)
    for did, _ in IDS:
        if did not in drop_ite:
            pd.DataFrame({"row": [1, 2, 3, 4], "ite": np.array([1.0, 3.0, 5.0, 7.0]) + ite_off}).to_csv(
                d / "ite" / f"{did}.csv", index=False)
    return d


def score_all(root: Path, truth: Path, drops: dict):
    scores = root / "scores"
    for arm in ["R-OLS"] + [a for a in DESIGN if a != "R-OLS"]:
        d = write_arm(root, arm, **drops.get(arm, {}))
        fallback = [] if arm == "R-OLS" else ["--fallback", "R-OLS"]  # R-OLS is the fill: it is scored first, alone
        run("score.py", "score", arm, str(d), "--truth", str(truth), "--out", str(scores), *fallback)
    return scores


def analyse(root: Path, scores: Path, inputs: Path | None = None):
    out = root / "results"
    args = ["--scores", str(scores), "--out", str(out)]
    if inputs:
        args += ["--inputs", str(inputs)]
    else:
        args += ["--inputs", str(root / "no-inputs")]
    run("analysis.py", *args)
    return out


def verdict(out: Path, pid: str):
    v = pd.read_csv(out / "predictions_verdicts.csv").set_index("prediction")
    return v.loc[pid, "verdict"], json.loads(v.loc[pid, "numbers"])


tmp = Path(tempfile.mkdtemp(prefix="analysis-test-"))
truth = make_truth(tmp)

# ============================================================ scenario 1: every arm answers everything
r1 = tmp / "s1"
scores = score_all(r1, truth, {})
inputs = r1 / "inputs"
inputs.mkdir()
pd.DataFrame([
    {"forecaster": "X", "quantity": "RMSE A", "key": "rmse:A", "point": 0.25, "lo": 0.20, "hi": 0.35},
    {"forecaster": "X", "quantity": "RMSE B", "key": "rmse:B", "point": 0.30, "lo": 0.25, "hi": 0.40},
    {"forecaster": "X", "quantity": "C - B", "key": "rmse_diff:C-B", "point": -0.01, "lo": -0.03, "hi": 0.02},
    {"forecaster": "X", "quantity": "overlap ratio", "key": "knob_ratio:rmse:overlap.trt:one-term/full", "point": 1.8,
     "lo": None, "hi": None},
    {"forecaster": "X", "quantity": "outcome ratio", "key": "knob_ratio:rmse:model.rsp:exponential/linear", "point": 1.6,
     "lo": 1.1, "hi": 2.6},
]).to_csv(inputs / "forecasts.csv", index=False)
pd.DataFrame([{"forecaster": "X", "event": e, "key": f"event:{e}", "probability": 0.5} for e in
              ("primary_interval_excludes_zero", "C_beats_B", "any_run_names_benchmark", "any_A_run_names_benchmark")]
             ).to_csv(inputs / "forecast_probabilities.csv", index=False)
pd.DataFrame([{"arm": "B", "claims": "C0", "plant_coverage_min": 0.5, "plant_coverage_max": 0.6, "plant_max_abs_bias": 0.01},
              {"arm": "C-all", "claims": "C1", "plant_coverage_min": 0.9, "plant_coverage_max": 0.95,
               "plant_max_abs_bias": 0.02}]).to_csv(inputs / "own_validation.csv", index=False)
out = analyse(r1, scores, inputs)
s = pd.read_csv(out / "arm_summary.csv").set_index("arm")
A = "A (mean of the three runs)"

check("RMSE of the runs of A is their constant error", close(s.loc["A1", "rmse"], 0.30) and close(s.loc["A2", "rmse"], 0.20)
      and close(s.loc["A3", "rmse"], 0.40))
check("A (mean of the three runs): RMSE is the mean of the three RMSEs", close(s.loc[A, "rmse"], 0.30), s.loc[A, "rmse"])
check("spread of A is max - min of the three RMSEs", close(s.loc[A, "spread_rmse"], 0.20), s.loc[A, "spread_rmse"])
check("pooled RMSE of A is the root of the mean squared error over runs", close(s.loc[A, "rmse_pooled"],
      math.sqrt((0.09 + 0.04 + 0.16) / 3)), s.loc[A, "rmse_pooled"])
n_step = len(STEP_TRT)
rmse_b = math.sqrt((n_step * 0.04 + (77 - n_step) * 0.01) / 77)
check("RMSE of B from its two error levels", close(s.loc["B", "rmse"], rmse_b), (s.loc["B", "rmse"], rmse_b))
check("coverage: A1 and A3 cover, A2 does not; A's mean is 2/3", close(s.loc[A, "coverage"], 2 / 3), s.loc[A, "coverage"])
check("coverage of B is the share of non-step settings", close(s.loc["B", "coverage"], (77 - n_step) / 77))
check("PEHE in sd_y units", close(s.loc["B", "pehe"], 1 / SD) and close(s.loc[A, "pehe"], 2 / SD))
check("CATT sensitivity: error against 2.5 instead of 2", close(s.loc["A1", "rmse_catt_answered"], abs(0.30 - 0.5 / SD))
      and close(s.loc["R-OLS", "rmse_catt_answered"], abs(0.50 - 0.5 / SD)), s.loc["A1", "rmse_catt_answered"])
check("CATT coverage: A3's interval [-0.1, 0.9] sd_y around the SATT contains 0.5/sd_y", s.loc["A3", "coverage_catt"] == 1.0
      and s.loc["A2", "coverage_catt"] == 0.0)
check("raw units are kept", close(s.loc["A1", "rmse_raw"], 0.30 * SD))
check("no failures", (s["failure_rate"] == 0).all())

# the confirmatory comparison equals score.py compare
comp = pd.read_csv(out / "comparisons.csv")
prim = comp[(comp["comparison"] == "B vs A (confirmatory)") & (comp["version"] == "filled with R-OLS")].iloc[0]
ref = json.loads(run("score.py", "compare", "B", "A1", "A2", "A3", "--out", str(scores)))
check("primary: mean difference by hand", close(prim["mean_diff"], rmse_b ** 2 - (0.09 + 0.04 + 0.16) / 3), prim["mean_diff"])
check("primary: identical to score.py compare (estimate and interval)", close(prim["mean_diff"], ref["mean_diff_sq_error"])
      and close(prim["ci_low"], ref["ci95"][0]) and close(prim["ci_high"], ref["ci95"][1]), ref["ci95"])
cp = comp[(comp["comparison"] == "B vs A (confirmatory)") & (comp["version"] == "complete pairs")].iloc[0]
check("with no failure, filled and complete-pair versions coincide", close(cp["mean_diff"], prim["mean_diff"])
      and cp["n_dropped"] == 0)
cb = comp[(comp["comparison"] == "C vs B") & (comp["version"] == "filled with R-OLS")].iloc[0]
check("C vs B: identical answers give a zero difference and a zero interval", cb["mean_diff"] == 0 and cb["ci_low"] == 0
      and cb["ci_high"] == 0)
vs_r = comp[(comp["comparison"] == "C-all vs R-BART") & (comp["version"] == "filled with R-OLS")].iloc[0]
check("C-all vs R-BART: 0.15^2 - 0.12^2", close(vs_r["mean_diff"], 0.15 ** 2 - 0.12 ** 2))

# P4 contrasts, expected from plain loops over the pooled runs
def pooled_ratio(runs, top_settings):
    top, below = [], []
    for arm in runs:
        for _, st in IDS:
            (top if st in top_settings else below).append(DESIGN[arm][0](st) ** 2)
    return math.sqrt(np.mean(top)) / math.sqrt(np.mean(below))


p4 = pd.read_csv(out / "p4_contrasts.csv")
pooled = p4[p4["runs"].str.startswith("pooled")].set_index("knob")
exp = {"model.trt": pooled_ratio(["A1", "A2", "A3", "B", "C"], STEP_TRT),
       "model.rsp": pooled_ratio(["A1", "A2", "A3", "B", "C"], STEP_RSP),
       "te.hetero": pooled_ratio(["A1", "A2", "A3", "B", "C"], HIGH)}
check("P4: the three pooled ratios equal the plain-loop values", all(close(pooled.loc[k, "ratio"], v) for k, v in exp.items()),
      {k: round(v, 4) for k, v in exp.items()})
check("P4: group sizes are 32 vs 45, 32 vs 45, 43 vs 34", list(pooled.loc[["model.trt", "model.rsp", "te.hetero"],
      "n_settings_top"]) == [32, 32, 43] and list(pooled.loc[["model.trt", "model.rsp", "te.hetero"], "n_settings_below"])
      == [45, 45, 34])
b_only = p4[(p4["runs"] == "B") & (p4["knob"] == "model.trt")].iloc[0]
check("P4 arm by arm: B's step ratio is exactly 2, with a degenerate interval", close(b_only["ratio"], 2.0)
      and close(b_only["ci_low"], 2.0) and close(b_only["ci_high"], 2.0), (b_only["ci_low"], b_only["ci_high"]))
no_c = p4[(p4["runs"].str.startswith("without C")) & (p4["knob"] == "model.trt")].iloc[0]
check("P4 sensitivity without C", close(no_c["ratio"], pooled_ratio(["A1", "A2", "A3", "B"], STEP_TRT)))
check("P4: the pooled interval contains the point value", (pooled["ci_low"] <= pooled["ratio"]).all()
      and (pooled["ratio"] <= pooled["ci_high"]).all())
want = "confirmed" if all(v > 1 for v in exp.values()) else "refuted"
check(f"P4 verdict follows the three ratios ({want})", verdict(out, "P4")[0] == want, verdict(out, "P4")[1])

# scenario tables
st = pd.read_csv(out / "scenario_table.csv")
row = st[(st["arm"] == "B") & (st["knob"] == "model.trt") & (st["level"] == "step")].iloc[0]
check("scenario table: B in step settings has RMSE 0.20, coverage 0, 32 settings", close(row["rmse"], 0.20)
      and row["coverage"] == 0 and row["n_settings"] == 32 and row["n_datasets"] == 96)
row = st[(st["arm"] == A) & (st["knob"] == "te.hetero") & (st["level"] == "none")].iloc[0]
check("scenario table: A's row is the mean of its runs, thin level shown", close(row["rmse"], 0.30) and row["n_settings"] == 2)
sr = pd.read_csv(out / "scenario_ratios.csv")
row = sr[(sr["arm"] == "B") & (sr["contrast"].str.startswith("treatment model"))].iloc[0]
check("scenario ratios: B, step vs linear and polynomial = 2", close(row["ratio"], 2.0) and row["n_settings_below"] == 45)
row = sr[(sr["arm"] == "C-all") & (sr["contrast"].str.startswith("heterogeneity"))].iloc[0]
check("scenario ratios: high vs medium leaves the thin 'none' level out", row["n_settings_top"] == 43
      and row["n_settings_below"] == 32 and close(row["ratio"], 1.0))

# verdicts
check("P1 confirmed: B better and the interval below zero", verdict(out, "P1")[0] == "confirmed", verdict(out, "P1")[1])
check("P2 refuted: A's coverage 2/3 is outside [0.80, 0.90]", verdict(out, "P2")[0] == "refuted")
check("P3 confirmed: C equals B", verdict(out, "P3")[0] == "confirmed")
check("P5 refuted: B and C (0.150) do not beat R-BART (0.12)", verdict(out, "P5")[0] == "refuted", verdict(out, "P5")[1])
check("P6 refuted: A never fails", verdict(out, "P6")[0] == "refuted")
check("P7 not decidable without the search file", verdict(out, "P7")[0] == "not decidable")
check("P8 confirmed: B's PEHE lower with the interval below zero", verdict(out, "P8")[0] == "confirmed"
      and close(verdict(out, "P8")[1]["percent_difference"], -50.0), verdict(out, "P8")[1])
check("P9 confirmed: |0.15 - RMSE_C| < 0.20", verdict(out, "P9")[0] == "confirmed")
check("P10 confirmed: C-all's coverage 1.00 is closer to 0.95 than C's by more than 0.02", verdict(out, "P10")[0] == "confirmed")
check("P11 confirmed (settled)", verdict(out, "P11")[0] == "confirmed")
check("P12 confirmed: C-all answers everything", verdict(out, "P12")[0] == "confirmed")

# P7 from the search file
(out / "p7_search.json").write_text(json.dumps({"runs_naming_the_benchmark": []}))
run("analysis.py", "--scores", str(scores), "--out", str(out), "--inputs", str(inputs))
check("P7 refuted when the search finds no run", verdict(out, "P7")[0] == "refuted")
(out / "p7_search.json").write_text(json.dumps({"runs_naming_the_benchmark": ["A2"]}))
run("analysis.py", "--scores", str(scores), "--out", str(out), "--inputs", str(inputs))
check("P7 confirmed when a run names the benchmark", verdict(out, "P7")[0] == "confirmed")

# forecasts, the arms' own validation, sd_y, headline
fc = pd.read_csv(out / "forecasts_check.csv").set_index("key")
check("forecast inside its interval", str(fc.loc["rmse:A", "inside_80"]) == "True" and close(fc.loc["rmse:A", "point_error"], 0.05))
check("forecast outside its interval", str(fc.loc["rmse:B", "inside_80"]) == "False")
check("forecast of C - B: observed 0", close(fc.loc["rmse_diff:C-B", "observed"], 0.0) and str(fc.loc["rmse_diff:C-B", "inside_80"]) == "True")
check("forecast without an interval has no inside/outside", pd.isna(fc.loc["knob_ratio:rmse:overlap.trt:one-term/full", "inside_80"]))
fs = pd.read_csv(out / "forecasts_summary.csv").set_index("forecaster")
check("forecast summary: 2 of the 4 forecasts with an interval are inside", fs.loc["X", "n_with_interval_and_observed"] == 4
      and fs.loc["X", "n_inside_80"] == 2 and close(fs.loc["X", "share_inside_80"], 0.5), fs.loc["X"].to_dict())
check("a ratio that uses a thin level (linear, 6 settings) is marked", bool(fc.loc["knob_ratio:rmse:model.rsp:exponential/linear",
      "uses_thin_level"]) and not bool(fc.loc["knob_ratio:rmse:overlap.trt:one-term/full", "uses_thin_level"])
      and not bool(fc.loc["rmse:A", "uses_thin_level"]))
pr = pd.read_csv(out / "forecast_probabilities_check.csv").set_index("key")
check("events: the primary interval excludes zero; C against B is a tie; a run of A named the benchmark",
      pr.loc["event:primary_interval_excludes_zero", "outcome"] == "yes" and pr.loc["event:C_beats_B", "outcome"] == "tie"
      and pr.loc["event:any_run_names_benchmark", "outcome"] == "yes" and pr.loc["event:any_A_run_names_benchmark", "outcome"] == "yes",
      pr["outcome"].to_dict())
ov = pd.read_csv(out / "own_validation.csv").set_index("arm")
bias_b = (n_step * 0.20 + (77 - n_step) * 0.10) / 77
check("own validation: measured bias and its absolute value, with the units in the column names",
      close(ov.loc["B", "measured_bias_in_sd_y"], bias_b) and close(ov.loc["B", "measured_abs_bias_in_sd_y"], bias_b)
      and "plant_max_abs_bias_in_sd_of_y0" in ov.columns)
check("own validation: measured coverage next to the plant range", close(ov.loc["B", "measured_coverage"], (77 - n_step) / 77)
      and bool(ov.loc["B", "measured_coverage_inside_plant_range"]) and not bool(ov.loc["C-all", "measured_coverage_inside_plant_range"]))
sdy = pd.read_csv(out / "sd_y.csv")
check("sd_y table: 231 rows, sqrt(5/3)", len(sdy) == 231 and np.allclose(sdy["sd_y"], SD))
h = json.loads((out / "headline.json").read_text())
check("headline: C and B answers are identical, reported as a tie", h["max_abs_difference_C_vs_B_answers"] == 0
      and close(h["spread_rmse_A"], 0.20) and h["C_beats_B"] == "tie")
check("comparisons carry the two means on the datasets compared", close(prim["mean_x"], rmse_b ** 2)
      and close(prim["mean_y"], (0.09 + 0.04 + 0.16) / 3) and close(verdict(out, "P1")[1]["pooled_rmse_A"],
      math.sqrt((0.09 + 0.04 + 0.16) / 3)) and verdict(out, "P1")[1]["n_dropped"] == 0)
check("P4 arm by arm includes each run of A", {"A1", "A2", "A3", "B", "C"} <= set(p4["runs"]))
row = sr[(sr["arm"] == "B") & (sr["contrast"].str.startswith("alignment"))].iloc[0]
check("alignment contrast is 0.25 against 0.75, as in the plan (36 vs 39 settings; the 2 settings at 0 left out)",
      row["contrast"] == "alignment: 0.25 vs 0.75" and row["n_settings_top"] == 36 and row["n_settings_below"] == 39)

# ============================================================ scenario 2: failures
r2 = tmp / "s2"
miss_b = "s02k0"   # setting 2: polynomial treatment model, so B's error there would have been 0.10
check("fixture: setting 2 is not a step setting", 2 not in STEP_TRT)
scores2 = score_all(r2, truth, {"B": {"drop_rows": [miss_b]}, "A1": {"drop_rows": ["s05k1", "s06k2"], "drop_ite": ["s07k0"]}})
out2 = analyse(r2, scores2)
s2 = pd.read_csv(out2 / "arm_summary.csv").set_index("arm")
total = n_step * 3 * 0.04 + (77 - n_step) * 3 * 0.01
check("failure rate of B is 1/231", close(s2.loc["B", "failure_rate"], 1 / 231))
check("filled RMSE of B: the missing dataset takes R-OLS's error 0.50", close(s2.loc["B", "rmse"],
      math.sqrt((total - 0.01 + 0.25) / 231)), s2.loc["B", "rmse"])
check("answered-only RMSE of B leaves it out", close(s2.loc["B", "rmse_answered"], math.sqrt((total - 0.01) / 230)))
check("an unanswered dataset is not covered", close(s2.loc["B", "coverage"], ((77 - n_step) * 3 - 1) / 231))
check("P6 confirmed: A fails on (2/231)/3 of the datasets", verdict(out2, "P6")[0] == "confirmed"
      and close(verdict(out2, "P6")[1]["failure_rate_A"], 2 / 231 / 3))
check("P12 still confirmed, P3 now compares a filled B", verdict(out2, "P12")[0] == "confirmed" and verdict(out2, "P3")[0] == "confirmed")
comp2 = pd.read_csv(out2 / "comparisons.csv")
f = comp2[(comp2["comparison"] == "B vs A (confirmatory)") & (comp2["version"] == "filled with R-OLS")].iloc[0]
c = comp2[(comp2["comparison"] == "B vs A (confirmatory)") & (comp2["version"] == "complete pairs")].iloc[0]
check("filled comparison keeps all 231 datasets; complete pairs drop the 3 with a missing answer", f["n_datasets"] == 231
      and f["n_dropped"] == 0 and c["n_datasets"] == 228 and c["n_dropped"] == 3, (c["n_datasets"], c["n_dropped"]))
ref2 = json.loads(run("score.py", "compare", "B", "A1", "A2", "A3", "--out", str(scores2)))
check("complete pairs equal score.py compare", close(c["mean_diff"], ref2["mean_diff_sq_error"]) and close(c["ci_low"], ref2["ci95"][0]))
a1_fill = (0.09 * 229 + 0.25 * 2) / 231
exp_f = (total - 0.01 + 0.25) / 231 - (a1_fill + 0.04 + 0.16) / 3
check("filled comparison by hand", close(f["mean_diff"], exp_f), (f["mean_diff"], exp_f))
p8 = comp2[comp2["comparison"] == "B vs A on PEHE (P8)"].iloc[0]
check("PEHE comparison drops the dataset whose effect file is missing", p8["n_dropped"] == 1 and p8["n_datasets"] == 230)
check("PEHE of A1 averages the 230 datasets that have a file", s2.loc["A1", "n_pehe"] == 230 and close(s2.loc["A1", "pehe"], 2 / SD))

# ============================================================ scenario 3: R-OLS has no answer where B has none
r3 = tmp / "s3b"
scores3 = score_all(r3, truth, {"B": {"drop_rows": [miss_b]}, "R-OLS": {"drop_rows": [miss_b]}})
out3 = analyse(r3, scores3)
s3 = pd.read_csv(out3 / "arm_summary.csv").set_index("arm")
check("no fill available: B's deciding RMSE is not reported, the answered-only one is", pd.isna(s3.loc["B", "rmse"])
      and close(s3.loc["B", "rmse_answered"], math.sqrt((total - 0.01) / 230)))
check("no fill available: P3, P4 and P5 are not decidable", [verdict(out3, k)[0] for k in ("P3", "P4", "P5")] == ["not decidable"] * 3)
v1, n1 = verdict(out3, "P1")
note1 = pd.read_csv(out3 / "predictions_verdicts.csv").set_index("prediction").loc["P1", "note"]
check("no fill available: P1 is decided on 230 datasets and says so", v1 == "confirmed" and n1["n_datasets"] == 230
      and n1["n_dropped"] == 1 and "1 datasets left out" in str(note1), note1)
check("no fill available: P9 (C-all against C) is unaffected", verdict(out3, "P9")[0] == "confirmed")

# ============================================================ verdict branches on edited summaries
sys.path.insert(0, str(HERE))
import analysis  # noqa: E402

summary = pd.read_csv(out / "arm_summary.csv")
p4_full = pd.read_csv(out / "p4_contrasts.csv")


def with_rmse(**vals):
    t = summary.copy()
    for arm, v in vals.items():
        t.loc[t["arm"] == arm.replace("_", "-"), "rmse"] = v
    return analysis.verdicts(t, comp, p4_full, out / "no-such-file.json").set_index("prediction")


v = with_rmse(B=0.30, C=0.05)
check("P3 refuted when C improves on B by more than the spread", v.loc["P3", "verdict"] == "refuted")
v = with_rmse(B=0.10, C=0.35)
check("P3 'not confirmed' (not refuted) when C is worse by more than the spread", v.loc["P3", "verdict"] == "not confirmed"
      and "refutation condition" in v.loc["P3", "note"])
t = summary.copy()  # values exact in binary, so that the difference equals the spread exactly
t.loc[t["arm"] == A, "spread_rmse"], t.loc[t["arm"] == "B", "rmse"], t.loc[t["arm"] == "C", "rmse"] = 0.25, 0.25, 0.5
check("P3: a difference equal to the spread does not satisfy it",
      analysis.verdicts(t, comp, p4_full, out / "x.json").set_index("prediction").loc["P3", "verdict"] == "not confirmed")
v = with_rmse(C=0.10, C_all=0.31)
check("P9 refuted in either direction beyond the spread", v.loc["P9", "verdict"] == "refuted")
v = with_rmse(B=0.11, C=0.13, R_BART=0.12)
check("P5 confirmed when one harness arm beats R-BART", v.loc["P5", "verdict"] == "confirmed")
v = with_rmse(B=0.12, C=0.13, R_BART=0.12)
check("P5 refuted on a tie", v.loc["P5", "verdict"] == "refuted")
t = summary.copy()
t.loc[t["arm"] == "C", "coverage"], t.loc[t["arm"] == "C-all", "coverage"] = 0.90, 0.915
check("P10 refuted when the gap between the two distances (0.05 and 0.035) is not above 0.02",
      analysis.verdicts(t, comp, p4_full, out / "x.json").set_index("prediction").loc["P10", "verdict"] == "refuted")
t.loc[t["arm"] == A, "coverage"] = 0.80
check("P2 confirmed at the bound 0.80", analysis.verdicts(t, comp, p4_full, out / "x.json").set_index("prediction").loc["P2", "verdict"] == "confirmed")
c_edit = comp.copy()
c_edit.loc[c_edit["comparison"] == "B vs A (confirmatory)", ["mean_diff", "ci_low", "ci_high"]] = [-0.01, -0.03, 0.001]
check("P1 refuted when the interval includes zero",
      analysis.verdicts(summary, c_edit, p4_full, out / "x.json").set_index("prediction").loc["P1", "verdict"] == "refuted")
p4_edit = p4_full.copy()
p4_edit.loc[(p4_edit["runs"].str.startswith("pooled")) & (p4_edit["knob"] == "te.hetero"), ["ratio", "holds"]] = [0.99, False]
p4_edit.loc[(p4_edit["runs"].str.startswith("pooled")) & (p4_edit["knob"] != "te.hetero"), ["ratio", "holds"]] = [1.2, True]
check("P4 refuted when one of the three contrasts does not hold",
      analysis.verdicts(summary, comp, p4_edit, out / "x.json").set_index("prediction").loc["P4", "verdict"] == "refuted")

# ============================================================ real score files of the development dry run
probe = HERE / "scores_dryrun" / "dryrun-probe" / "datasets.csv"
if probe.exists():
    r3 = tmp / "s3" / "scores"
    for arm in DESIGN:
        (r3 / arm).mkdir(parents=True)
        shutil.copy(probe, r3 / arm / "datasets.csv")
    out3 = analyse(tmp / "s3", r3)
    s3 = pd.read_csv(out3 / "arm_summary.csv").set_index("arm")
    check("dry run (77 development datasets, the same real score file for every arm): it runs, and arms are equal",
          s3["n_datasets"].eq(77).all() and close(s3.loc[A, "spread_rmse"], 0.0) and close(s3.loc["B", "rmse"], s3.loc["C", "rmse"]),
          round(float(s3.loc["B", "rmse"]), 4))

shutil.rmtree(tmp)
print(f"{sum(results)} of {len(results)} tests pass")
sys.exit(0 if all(results) else 1)
