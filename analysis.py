#!/usr/bin/env python3
"""Every table of the sealed analysis plan (analysis_plan/analysis_plan.md, commit 1d56e67), from the per-dataset scores.

  python3 analysis.py [--scores scores] [--knobs results/knobs.csv] [--inputs analysis_inputs] [--out results]

Reads scores/<arm>/datasets.csv, written by score.py, for the nine arms of the plan. It never reads truth/ itself:
the scores exist only after score.py has passed its lock. Section numbers below are the plan's.

Writes to <out>/:
  arm_summary.csv          sections 2 and 8: every arm and "A (mean of the three runs)"; CATT sensitivity; raw units
  comparisons.csv          sections 3 and 8: paired differences with the cluster bootstrap (B vs A is the confirmatory one)
  p4_contrasts.csv         section 4, P4: the three contrasts, pooled, without C, and arm by arm
  scenario_table.csv       section 6: arm x knob level
  scenario_ratios.csv      section 6: ratios between levels with at least about 30 settings on both sides
  knob_levels_pooled.csv   section 5: RMSE and PEHE by knob level on the pooled agent runs (the forecasters' knob rows)
  predictions_verdicts.csv section 4: P1-P12 (P7 from <out>/p7_search.json, written by p7_search.py)
  forecasts_check.csv      section 5: the agents' numeric forecasts (needs <inputs>/forecasts.csv)
  forecasts_summary.csv    section 5: per forecaster, the share of forecasts inside their 80% interval
  forecast_probabilities_check.csv  section 5: the outcome of each event a forecaster gave a probability for
                           (needs <inputs>/forecast_probabilities.csv)
  own_validation.csv       section 11: each harness arm's simulated checks next to its measured numbers
                           (needs <inputs>/own_validation.csv)
  sd_y.csv                 dataset_id, setting, sd_y (for the recomputation of the headline number)
  headline.json            the numbers the report leads with

Rules fixed by the plan and implemented here:
  - errors in outcome-SD units; RMSE = sqrt(mean error^2);
  - an unanswered dataset takes R-OLS's error in its place ("filled") wherever a number decides a prediction; the
    complete-pair version is written next to it;
  - "A (mean of the three runs)" = arithmetic mean of the three run-level numbers; spread S = max - min of their RMSEs;
  - in a paired comparison A's loss per dataset is the mean of its three runs' squared errors;
  - bootstrap: the 77 settings resampled whole, 10,000 replicates, seed 20261116, percentile interval.

Points the plan leaves to the implementation, fixed here before any score existed (notes.md, 24/11):
  - verdict labels are confirmed / refuted / not decidable; P3 alone can also be "not confirmed", for the case the
    plan describes in words (C worse than B by more than the spread: neither confirmed nor the stated refutation);
  - if R-OLS itself has no answer for a dataset the fill is missing: an RMSE that needs it is not reported and the
    predictions that rest on it are "not decidable"; a paired comparison leaves the dataset out and says how many;
  - the CATT sensitivity and the raw-unit numbers are over answered datasets (no fill): rmse_catt_answered;
  - ratios between knob levels pool the squared errors of the runs named in runs_pooled;
  - the human-context figures (baseline/agreed.csv) and the costs (costs/) are separate files, not joined here.
"""

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

import score

HERE = Path(__file__).resolve().parent
A_RUNS = ["A1", "A2", "A3"]
ARMS = A_RUNS + ["B", "C", "C-all", "R-BART", "R-BART-plain", "R-OLS"]
FILL_ARM = "R-OLS"
P4_RUNS = ["A1", "A2", "A3", "B", "C"]
REPS, SEED = 10000, 20261116
TIE = 0.0005  # "C beats B": an RMSE difference that is zero at three decimals is reported as a tie (plan, section 5)

# (name, knob, levels on top, levels below); None below = every other level
P4_CONTRASTS = [
    ("treatment model: step vs the other levels", "model.trt", ["step"], None),
    ("outcome model: step vs the other levels", "model.rsp", ["step"], None),
    ("heterogeneity: high vs the other levels", "te.hetero", ["high"], None),
]
# Section 6: only where both sides have at least about 30 settings (notes.md, T3)
SCENARIO_CONTRASTS = [
    ("share treated: 0.65 vs 0.35", "root.trt", ["0.65"], ["0.35"]),
    ("overlap: one-term vs full", "overlap.trt", ["one-term"], ["full"]),
    ("treatment model: step vs linear and polynomial", "model.trt", ["step"], ["linear", "polynomial"]),
    ("outcome model: step vs linear and exponential", "model.rsp", ["step"], ["linear", "exponential"]),
    ("alignment: 0.25 vs 0.75", "alignment", ["0.25"], ["0.75"]),
    ("heterogeneity: high vs medium", "te.hetero", ["high"], ["med"]),
]
KNOBS = ["model.trt", "root.trt", "overlap.trt", "model.rsp", "alignment", "te.hetero"]


# ---------------------------------------------------------------- loading

def as_bool(s: pd.Series) -> pd.Series:
    return s if s.dtype == bool else s.astype(str).str.lower().eq("true")


def load_scores(scores_dir: Path) -> dict[str, pd.DataFrame]:
    """arm -> per-dataset table, same datasets in the same order, with squared errors and the R-OLS fill."""
    frames = {}
    for arm in ARMS:
        d = pd.read_csv(scores_dir / arm / "datasets.csv", dtype={"dataset_id": str})
        d = d.sort_values("dataset_id").reset_index(drop=True)
        for c in ("answered", "covered"):
            d[c] = as_bool(d[c])
        frames[arm] = d
    ref = frames[FILL_ARM]
    for arm, d in frames.items():
        if list(d["dataset_id"]) != list(ref["dataset_id"]) or list(d["setting"]) != list(ref["setting"]):
            raise SystemExit(f"{arm}: datasets or settings differ from {FILL_ARM}")
        d["sq"] = d["error"] ** 2
        d["err_fill"] = d["error"] if arm == FILL_ARM else d["error"].where(d["answered"], ref["error"])
        d["sq_fill"] = d["err_fill"] ** 2
        e_catt = (d["estimate"] - d["catt"]) / d["sd_y"]
        d["sq_catt"] = (e_catt ** 2).where(d["answered"])
        d["covered_catt"] = d["answered"] & (d["ci_low"] <= d["catt"]) & (d["catt"] <= d["ci_high"])
    return frames


def load_knobs(path: Path) -> pd.DataFrame:
    k = pd.read_csv(path, dtype=str)
    k["setting"] = k["setting"].astype(int)
    if len(k) != 77 or list(k.columns) != ["setting"] + KNOBS:
        raise SystemExit(f"{path}: expected 77 settings and the six knobs")
    return k


# ---------------------------------------------------------------- summaries

def root_mean(x: pd.Series):
    """sqrt of the mean; None if any value is missing (a number that cannot be computed is not reported)."""
    return float(np.sqrt(x.mean())) if len(x) and x.notna().all() else None


def run_summary(d: pd.DataFrame) -> dict:
    ans = d[d["answered"]]
    mean = lambda s: float(s.mean()) if s.notna().any() else None
    return {
        "n_datasets": int(len(d)),
        "n_answered": int(d["answered"].sum()),
        "failure_rate": float(1 - d["answered"].mean()),
        "rmse": root_mean(d["sq_fill"]),
        "rmse_answered": root_mean(ans["sq"]),
        "bias": mean(ans["error"]),
        "coverage": float(d["covered"].mean()),
        "ci_length": mean(ans["ci_length"]),
        "pehe": mean(d["pehe"]),
        "n_pehe": int(d["pehe"].notna().sum()),
        "rmse_catt_answered": root_mean(ans["sq_catt"]),
        "coverage_catt": float(d["covered_catt"].mean()),
        "rmse_raw": root_mean(ans["error_raw"] ** 2),
        "ci_length_raw": mean(ans["ci_length_raw"]),
        "pehe_raw": mean(d["pehe_raw"]),
    }


def mean_of_runs(rows: list[dict]) -> dict:
    """Arithmetic mean of run-level numbers; None if a run lacks the number."""
    out = {}
    for key in rows[0]:
        vals = [r[key] for r in rows]
        out[key] = None if any(v is None for v in vals) else float(np.mean(vals))
    return out


def arm_summary(frames: dict) -> pd.DataFrame:
    rows = {arm: run_summary(d) for arm, d in frames.items()}
    a = mean_of_runs([rows[r] for r in A_RUNS])
    rmses = [rows[r]["rmse"] for r in A_RUNS]
    a["spread_rmse"] = None if any(v is None for v in rmses) else float(max(rmses) - min(rmses))
    pooled = pd.concat([frames[r]["sq_fill"] for r in A_RUNS], axis=1).mean(axis=1, skipna=False)
    a["rmse_pooled"] = root_mean(pooled)
    order = A_RUNS + ["A (mean of the three runs)", "B", "C", "C-all", "R-BART", "R-BART-plain", "R-OLS"]
    rows["A (mean of the three runs)"] = a
    return pd.DataFrame([{"arm": k, **rows[k]} for k in order])


# ---------------------------------------------------------------- paired comparisons

def loss(frames: dict, arms: list[str], col: str) -> pd.Series:
    """Per-dataset loss of an arm; for several runs, the mean of the runs' losses (missing if any run lacks it)."""
    return pd.concat([frames[a][col] for a in arms], axis=1).mean(axis=1, skipna=False)


def paired(frames: dict, label: str, x: list[str], y: list[str], col: str, version: str) -> dict:
    lx, ly = loss(frames, x, col), loss(frames, y, col)
    both = pd.DataFrame({"setting": frames[FILL_ARM]["setting"], "d": lx - ly}).dropna()
    out = {"comparison": label, "x": "+".join(x), "y": "+".join(y), "loss": col, "version": version,
           "n_datasets": int(len(both)), "n_dropped": int(len(lx) - len(both))}
    if both.empty:
        return {**out, "mean_diff": None, "ci_low": None, "ci_high": None, "share_x_better": None, "mean_x": None,
                "mean_y": None}
    b = score.paired_bootstrap(both, REPS, SEED)
    return {**out, "mean_diff": b["mean_diff_sq_error"], "ci_low": b["ci95"][0], "ci_high": b["ci95"][1],
            "share_x_better": b["share_x_better"],
            # means of the two losses on the datasets compared (for squared errors, their roots are pooled RMSEs)
            "mean_x": float(lx.loc[both.index].mean()), "mean_y": float(ly.loc[both.index].mean())}


def comparisons(frames: dict) -> pd.DataFrame:
    rows = []
    pairs = [("B vs A (confirmatory)", ["B"], A_RUNS), ("C vs B", ["C"], ["B"]), ("C-all vs C", ["C-all"], ["C"])]
    for ref in ("R-BART", "R-OLS"):
        pairs += [(f"A vs {ref}", A_RUNS, [ref]), (f"B vs {ref}", ["B"], [ref]), (f"C vs {ref}", ["C"], [ref]),
                  (f"C-all vs {ref}", ["C-all"], [ref])]
    for label, x, y in pairs:
        rows.append(paired(frames, label, x, y, "sq_fill", "filled with R-OLS"))
        rows.append(paired(frames, label, x, y, "sq", "complete pairs"))
    rows.append(paired(frames, "B vs A on PEHE (P8)", ["B"], A_RUNS, "pehe", "complete pairs"))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- knob contrasts

def level_masks(knobs: pd.DataFrame, knob: str, top: list[str], below: list[str] | None):
    v = knobs.set_index("setting")[knob]
    m_top = v.isin(top)
    m_below = ~m_top if below is None else v.isin(below)
    return m_top, m_below


def ratio_with_bootstrap(frames: dict, arms: list[str], knobs: pd.DataFrame, knob: str, top, below) -> dict:
    """Ratio of the pooled RMSE between two groups of settings, with the cluster bootstrap by setting.

    The squared errors (filled) of every dataset of every run are pooled with equal weight, then the square root is
    taken. For several runs this is the RMSE pooled over the runs, not the mean of the runs' RMSEs, so for A it is not
    the ratio of two cells of scenario_table.csv. A replicate in which one side has no dataset is dropped and counted.
    """
    col = "sq_fill"
    long = pd.concat([frames[a][["setting", col]] for a in arms])
    per = long.groupby("setting")[col].agg(total=lambda s: s.sum(min_count=1), count="count")
    per = per.reindex(sorted(knobs["setting"]))
    m_top, m_below = level_masks(knobs, knob, top, below)
    m_top, m_below = m_top.reindex(per.index).to_numpy(), m_below.reindex(per.index).to_numpy()
    total, count = per["total"].fillna(0).to_numpy(), per["count"].fillna(0).to_numpy()

    def stat(t, c):
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.sqrt(t / c)

    point = float(stat((total * m_top).sum(), (count * m_top).sum()) / stat((total * m_below).sum(), (count * m_below).sum()))
    idx = np.random.default_rng(SEED).integers(0, len(per), size=(REPS, len(per)))
    boot = stat((total * m_top)[idx].sum(1), (count * m_top)[idx].sum(1)) / \
        stat((total * m_below)[idx].sum(1), (count * m_below)[idx].sum(1))
    ok = np.isfinite(boot)
    lo, hi = (np.quantile(boot[ok], [0.025, 0.975]) if ok.any() else (np.nan, np.nan))
    n_missing = int(long[col].isna().sum())
    return {"runs_pooled": "+".join(arms), "knob": knob, "top": "+".join(top),
            "below": "all other levels" if below is None else "+".join(below),
            "n_settings_top": int(m_top.sum()), "n_settings_below": int(m_below.sum()),
            "value_top": float(stat((total * m_top).sum(), (count * m_top).sum())),
            "value_below": float(stat((total * m_below).sum(), (count * m_below).sum())),
            # a squared error is missing only if R-OLS could not fill it: then the ratio is not reported
            "ratio": point if math.isfinite(point) and n_missing == 0 else None,
            "ci_low": float(lo), "ci_high": float(hi), "replicates_dropped": int((~ok).sum()), "values_missing": n_missing}


def p4_contrasts(frames: dict, knobs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    sets = [("pooled A1, A2, A3, B, C (decides P4)", P4_RUNS), ("without C (sensitivity)", ["A1", "A2", "A3", "B"]),
            ("A (three runs pooled)", A_RUNS), ("A1", ["A1"]), ("A2", ["A2"]), ("A3", ["A3"]), ("B", ["B"]), ("C", ["C"])]
    for set_name, arms in sets:
        for name, knob, top, below in P4_CONTRASTS:
            r = ratio_with_bootstrap(frames, arms, knobs, knob, top, below)
            rows.append({"runs": set_name, "contrast": name, **r, "holds": None if r["ratio"] is None else bool(r["ratio"] > 1)})
    return pd.DataFrame(rows)


def scenario_tables(frames: dict, knobs: pd.DataFrame, summary_arms: list[str]):
    """Section 6: arm x knob level, and the ratios between levels that are thick enough."""
    by_setting = knobs.set_index("setting")
    rows = []
    for arm in summary_arms:
        runs = A_RUNS if arm == "A (mean of the three runs)" else [arm]
        for knob in KNOBS:
            for level in sorted(by_setting[knob].unique()):
                settings = set(by_setting.index[by_setting[knob] == level])
                per_run = [run_summary(frames[r][frames[r]["setting"].isin(settings)]) for r in runs]
                s = mean_of_runs(per_run)
                rows.append({"arm": arm, "knob": knob, "level": level, "n_settings": len(settings),
                             "n_datasets": s["n_datasets"], "rmse": s["rmse"], "bias": s["bias"],
                             "coverage": s["coverage"], "ci_length": s["ci_length"], "pehe": s["pehe"]})
    table = pd.DataFrame(rows)
    ratios = []
    for arm in summary_arms:
        runs = A_RUNS if arm == "A (mean of the three runs)" else [arm]
        for name, knob, top, below in SCENARIO_CONTRASTS:
            ratios.append({"arm": arm, "contrast": name, **ratio_with_bootstrap(frames, runs, knobs, knob, top, below)})
    return table, pd.DataFrame(ratios)


def knob_levels_pooled(frames: dict, knobs: pd.DataFrame) -> pd.DataFrame:
    """RMSE and PEHE by knob level on the pooled agent runs of P4 (unadjusted), for the forecasters' knob rows."""
    long = pd.concat([frames[a][["setting", "sq_fill", "pehe"]] for a in P4_RUNS]).merge(knobs, on="setting")
    rows = []
    for knob in KNOBS:
        for level, g in long.groupby(knob):
            rows.append({"knob": knob, "level": level, "n_settings": int(g["setting"].nunique()),
                         "thin": bool(g["setting"].nunique() < 30), "rmse": root_mean(g["sq_fill"]),
                         "pehe": float(g["pehe"].mean()) if g["pehe"].notna().any() else None})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- predictions

def verdicts(summary: pd.DataFrame, comp: pd.DataFrame, p4: pd.DataFrame, p7_file: Path) -> pd.DataFrame:
    s = summary.set_index("arm")
    a = s.loc["A (mean of the three runs)"]
    get = lambda arm, key: None if pd.isna(s.loc[arm, key]) else float(s.loc[arm, key])
    spread = None if pd.isna(a["spread_rmse"]) else float(a["spread_rmse"])
    rows = []

    def add(pid, numbers: dict, verdict: str, note: str = ""):
        rows.append({"prediction": pid, "numbers": json.dumps(numbers), "verdict": verdict, "note": note})

    def undecidable(pid, numbers):
        add(pid, numbers, "not decidable", "a number that decides it could not be computed")

    def interval_below_zero(row):
        return row["mean_diff"] < 0 and row["ci_high"] < 0

    # P1
    r = comp[(comp["comparison"] == "B vs A (confirmatory)") & (comp["version"] == "filled with R-OLS")].iloc[0]
    root = lambda v: None if pd.isna(v) else math.sqrt(v)
    dropped = lambda row: (f"{int(row['n_dropped'])} datasets left out of the comparison: no value to compare"
                           if row["n_dropped"] else "")
    n = {"mean_diff": r["mean_diff"], "ci_low": r["ci_low"], "ci_high": r["ci_high"], "n_datasets": int(r["n_datasets"]),
         "n_dropped": int(r["n_dropped"]), "pooled_rmse_B": root(r["mean_x"]), "pooled_rmse_A": root(r["mean_y"])}
    undecidable("P1", n) if pd.isna(r["mean_diff"]) else add("P1", n, "confirmed" if interval_below_zero(r) else "refuted",
                                                             dropped(r))
    # P2
    cov = float(a["coverage"])
    add("P2", {"coverage_A": cov}, "confirmed" if 0.80 <= cov <= 0.90 else "refuted")

    # P3 and P9: |difference in RMSE| < S
    def small_difference(pid, new, old, asymmetric):
        rn, ro = get(new, "rmse"), get(old, "rmse")
        n = {f"rmse_{new}": rn, f"rmse_{old}": ro, "spread_A": spread, "difference": None if None in (rn, ro) else rn - ro}
        if None in (rn, ro, spread):
            return undecidable(pid, n)
        if abs(rn - ro) < spread:
            return add(pid, n, "confirmed")
        if asymmetric and rn > ro:
            return add(pid, n, "not confirmed", "small-difference condition not met; the stated refutation condition "
                       f"({new} improves) not met")
        add(pid, n, "refuted")

    small_difference("P3", "C", "B", asymmetric=True)
    # P4
    pooled = p4[p4["runs"].str.startswith("pooled")]
    n = {row["contrast"]: row["ratio"] for _, row in pooled.iterrows()}
    if pooled["holds"].isna().any():
        undecidable("P4", n)
    else:
        add("P4", n, "confirmed" if pooled["holds"].astype(bool).all() else "refuted")
    # P5
    rb, rc, rr = get("B", "rmse"), get("C", "rmse"), get("R-BART", "rmse")
    n = {"rmse_B": rb, "rmse_C": rc, "rmse_R-BART": rr}
    undecidable("P5", n) if None in (rb, rc, rr) else add("P5", n, "confirmed" if min(rb, rc) < rr else "refuted")
    # P6
    f = float(a["failure_rate"])
    add("P6", {"failure_rate_A": f}, "confirmed" if 0 < f < 0.05 else "refuted")
    # P7: decided by the transcript search (p7_search.py), which needs no truth
    if p7_file.exists():
        p7 = json.loads(p7_file.read_text())
        add("P7", {"runs_naming_the_benchmark": p7["runs_naming_the_benchmark"]},
            "confirmed" if p7["runs_naming_the_benchmark"] else "refuted", "from " + p7_file.name)
    else:
        add("P7", {}, "not decidable", f"{p7_file.name} not found: run the transcript search")
    # P8
    r = comp[comp["comparison"] == "B vs A on PEHE (P8)"].iloc[0]
    pb, pa = (None if pd.isna(r[k]) else float(r[k]) for k in ("mean_x", "mean_y"))  # on the datasets compared
    n = {"mean_diff": r["mean_diff"], "ci_low": r["ci_low"], "ci_high": r["ci_high"], "n_datasets": int(r["n_datasets"]),
         "n_dropped": int(r["n_dropped"]), "pehe_B": pb, "pehe_A": pa,
         "percent_difference": None if None in (pb, pa) else 100 * (pb - pa) / pa}
    undecidable("P8", n) if pd.isna(r["mean_diff"]) else add("P8", n, "confirmed" if interval_below_zero(r) else "refuted",
                                                             dropped(r))
    # P9
    small_difference("P9", "C-all", "C", asymmetric=False)
    # P10
    dc, dca = abs(get("C", "coverage") - 0.95), abs(get("C-all", "coverage") - 0.95)
    add("P10", {"coverage_C": get("C", "coverage"), "coverage_C-all": get("C-all", "coverage"), "dist_C": dc,
                "dist_C-all": dca}, "confirmed" if dc - dca > 0.02 else "refuted")
    # P11, P12
    add("P11", {}, "confirmed", "settled without the truth: the gate failed in build 2 (notes.md)")
    fc = get("C-all", "failure_rate")
    add("P12", {"failure_rate_C-all": fc}, "confirmed" if fc == 0 else "refuted")
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- forecasts and the arms' own validation

def observed_quantities(summary: pd.DataFrame, comp: pd.DataFrame, pooled_levels: pd.DataFrame) -> dict:
    """The observed value of every quantity a forecaster gave a number for, keyed as in <inputs>/forecasts.csv."""
    s = summary.set_index("arm")
    name = {"A": "A (mean of the three runs)"}
    obs = {}
    for arm in ("A", "B", "C", "R-BART", "R-OLS"):
        row = s.loc[name.get(arm, arm)]
        for key in ("rmse", "coverage", "failure_rate", "pehe", "ci_length"):
            obs[f"{key}:{arm}"] = None if pd.isna(row[key]) else float(row[key])
    r = comp[(comp["comparison"] == "B vs A (confirmatory)") & (comp["version"] == "filled with R-OLS")].iloc[0]
    obs["mse_diff:B-A"] = None if pd.isna(r["mean_diff"]) else float(r["mean_diff"])
    for key in ("rmse", "pehe"):
        c, b = obs[f"{key}:C"], obs[f"{key}:B"]
        obs[f"{key}_diff:C-B"] = None if None in (c, b) else c - b
    lv = pooled_levels.set_index(["knob", "level"])

    def level_ratio(col, knob, top, below):
        t, b = lv.loc[(knob, top), col], lv.loc[(knob, below), col]
        return None if pd.isna(t) or pd.isna(b) or b == 0 else float(t / b)

    obs["knob_ratio:rmse:overlap.trt:one-term/full"] = level_ratio("rmse", "overlap.trt", "one-term", "full")
    obs["knob_ratio:rmse:model.rsp:exponential/linear"] = level_ratio("rmse", "model.rsp", "exponential", "linear")
    obs["knob_ratio:pehe:te.hetero:high/none"] = level_ratio("pehe", "te.hetero", "high", "none")
    return obs


def forecasts_check(path: Path, obs: dict, pooled_levels: pd.DataFrame) -> pd.DataFrame:
    """Each numeric forecast next to the observed value: point error, inside the 80% interval or not."""
    f = pd.read_csv(path)
    f["observed"] = [obs.get(k) for k in f["key"]]
    unknown = sorted(set(f["key"]) - set(obs))
    if unknown:
        raise SystemExit(f"{path}: keys with no observed quantity: {unknown}")
    f["point_error"] = f["observed"] - f["point"]
    has_interval = f["lo"].notna() & f["hi"].notna() & f["observed"].notna()
    f["inside_80"] = np.where(has_interval, (f["lo"] <= f["observed"]) & (f["observed"] <= f["hi"]), None)
    thin = {(r["knob"], r["level"]) for _, r in pooled_levels.iterrows() if r["thin"]}

    def uses_thin_level(key: str) -> bool:  # knob_ratio:<metric>:<knob>:<top>/<below>
        if not key.startswith("knob_ratio:"):
            return False
        _, _, knob, levels = key.split(":")
        return any((knob, level) in thin for level in levels.split("/"))

    f["uses_thin_level"] = [uses_thin_level(k) for k in f["key"]]
    return f


def forecasts_summary(fc: pd.DataFrame) -> pd.DataFrame:
    """Per forecaster: how many numeric forecasts fall inside their 80% interval (compared with 80%, without a test)."""
    rows = []
    for who, g in fc.groupby("forecaster"):
        judged = g[g["inside_80"].notna()]
        inside = int(judged["inside_80"].astype(str).eq("True").sum())
        rows.append({"forecaster": who, "n_forecasts": int(len(g)), "n_with_interval_and_observed": int(len(judged)),
                     "n_inside_80": inside, "share_inside_80": inside / len(judged) if len(judged) else None,
                     "nominal": 0.80, "median_abs_point_error": float(g["point_error"].abs().median())})
    return pd.DataFrame(rows)


def event_outcomes(summary: pd.DataFrame, comp: pd.DataFrame, p7_file: Path) -> dict:
    """The outcome of every event a forecaster gave a probability for. One outcome does not judge a probability."""
    s = summary.set_index("arm")
    r = comp[(comp["comparison"] == "B vs A (confirmatory)") & (comp["version"] == "filled with R-OLS")].iloc[0]
    out = {"event:primary_interval_excludes_zero":
           None if pd.isna(r["mean_diff"]) else ("yes" if r["ci_high"] < 0 or r["ci_low"] > 0 else "no")}
    c, b = s.loc["C", "rmse"], s.loc["B", "rmse"]
    if pd.isna(c) or pd.isna(b):
        out["event:C_beats_B"] = None
    else:  # a difference of zero up to rounding is a tie (plan, section 5): zero at three decimals
        out["event:C_beats_B"] = "tie" if abs(c - b) < TIE else ("yes" if c < b else "no")
    if p7_file.exists():
        named = json.loads(p7_file.read_text())["runs_naming_the_benchmark"]
        out["event:any_run_names_benchmark"] = "yes" if named else "no"
        out["event:any_A_run_names_benchmark"] = "yes" if set(named) & set(A_RUNS) else "no"
    else:
        out["event:any_run_names_benchmark"] = out["event:any_A_run_names_benchmark"] = None
    return out


def probabilities_check(path: Path, outcomes: dict) -> pd.DataFrame:
    f = pd.read_csv(path)
    unknown = sorted(set(f["key"]) - set(outcomes))
    if unknown:
        raise SystemExit(f"{path}: events with no outcome: {unknown}")
    f["outcome"] = [outcomes[k] for k in f["key"]]
    return f


def own_validation(path: Path, summary: pd.DataFrame) -> pd.DataFrame:
    """Section 11: what each harness arm's simulated checks reported, next to what was measured. No verdict."""
    v = pd.read_csv(path)
    s = summary.set_index("arm")
    v = v.rename(columns={"plant_max_abs_bias": "plant_max_abs_bias_in_sd_of_y0"})
    v["measured_coverage"] = [float(s.loc[a, "coverage"]) for a in v["arm"]]
    v["measured_coverage_inside_plant_range"] = (v["plant_coverage_min"] <= v["measured_coverage"]) & \
        (v["measured_coverage"] <= v["plant_coverage_max"])
    bias = [None if pd.isna(s.loc[a, "bias"]) else float(s.loc[a, "bias"]) for a in v["arm"]]
    v["measured_bias_in_sd_y"] = bias
    v["measured_abs_bias_in_sd_y"] = [None if b is None else abs(b) for b in bias]
    return v


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scores", default=str(HERE / "scores"))
    p.add_argument("--knobs", default=str(HERE / "results" / "knobs.csv"))
    p.add_argument("--inputs", default=str(HERE / "analysis_inputs"))
    p.add_argument("--out", default=str(HERE / "results"))
    args = p.parse_args()
    out, inputs = Path(args.out), Path(args.inputs)
    out.mkdir(parents=True, exist_ok=True)

    frames = load_scores(Path(args.scores))
    knobs = load_knobs(Path(args.knobs))
    if not set(frames[FILL_ARM]["setting"]) <= set(knobs["setting"]):
        raise SystemExit("a dataset has a setting that is not in the knobs table")

    summary = arm_summary(frames)
    comp = comparisons(frames)
    p4 = p4_contrasts(frames, knobs)
    summary_arms = ["A (mean of the three runs)", "B", "C", "C-all", "R-BART", "R-OLS"]
    table, ratios = scenario_tables(frames, knobs, summary_arms)
    pooled_levels = knob_levels_pooled(frames, knobs)
    ver = verdicts(summary, comp, p4, out / "p7_search.json")

    summary.to_csv(out / "arm_summary.csv", index=False)
    comp.to_csv(out / "comparisons.csv", index=False)
    p4.to_csv(out / "p4_contrasts.csv", index=False)
    table.to_csv(out / "scenario_table.csv", index=False)
    ratios.to_csv(out / "scenario_ratios.csv", index=False)
    pooled_levels.to_csv(out / "knob_levels_pooled.csv", index=False)
    ver.to_csv(out / "predictions_verdicts.csv", index=False)
    frames[FILL_ARM][["dataset_id", "setting", "sd_y"]].to_csv(out / "sd_y.csv", index=False)
    written = ["arm_summary", "comparisons", "p4_contrasts", "scenario_table", "scenario_ratios", "knob_levels_pooled",
               "predictions_verdicts", "sd_y"]
    if (inputs / "forecasts.csv").exists():
        obs = observed_quantities(summary, comp, pooled_levels)
        fc = forecasts_check(inputs / "forecasts.csv", obs, pooled_levels)
        fc.to_csv(out / "forecasts_check.csv", index=False)
        forecasts_summary(fc).to_csv(out / "forecasts_summary.csv", index=False)
        written += ["forecasts_check", "forecasts_summary"]
    outcomes = event_outcomes(summary, comp, out / "p7_search.json")
    if (inputs / "forecast_probabilities.csv").exists():
        probabilities_check(inputs / "forecast_probabilities.csv", outcomes).to_csv(
            out / "forecast_probabilities_check.csv", index=False)
        written.append("forecast_probabilities_check")
    if (inputs / "own_validation.csv").exists():
        own_validation(inputs / "own_validation.csv", summary).to_csv(out / "own_validation.csv", index=False)
        written.append("own_validation")

    s = summary.set_index("arm")
    primary = comp[(comp["comparison"] == "B vs A (confirmatory)") & (comp["version"] == "filled with R-OLS")].iloc[0]
    cb = frames["C"]["estimate"] - frames["B"]["estimate"]
    headline = {
        "rmse": {a: (None if pd.isna(s.loc[a, "rmse"]) else float(s.loc[a, "rmse"])) for a in s.index},
        "coverage": {a: float(s.loc[a, "coverage"]) for a in s.index},
        "primary_B_vs_A": {k: (None if pd.isna(primary[k]) else float(primary[k]))
                           for k in ("mean_diff", "ci_low", "ci_high", "share_x_better")},
        "spread_rmse_A": None if pd.isna(s.loc["A (mean of the three runs)", "spread_rmse"])
        else float(s.loc["A (mean of the three runs)", "spread_rmse"]),
        "max_abs_difference_C_vs_B_answers": None if cb.isna().all() else float(cb.abs().max()),
        "C_beats_B": outcomes["event:C_beats_B"],
        "verdicts": dict(zip(ver["prediction"], ver["verdict"])),
    }
    (out / "headline.json").write_text(json.dumps(headline, indent=1))
    print(json.dumps(headline, indent=1))
    print("written to", out, ":", ", ".join(written), "and headline.json")


if __name__ == "__main__":
    main()
