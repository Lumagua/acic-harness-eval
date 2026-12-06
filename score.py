#!/usr/bin/env python3
"""Score arms of the ACIC 2016 harness test against the hidden truth (spec decisions 4-6; task T4).

Run by Ludovico only. No agent may read this folder.
Lock: on the measurement split of the real truth, `score` first runs prereg_check (seals, frozen arms, date) and
refuses to go on if anything fails, or if the arm is not one of the plan's arms read from its own folder. The first
time it opens it writes <out>/OPENED.json. The development split and a synthetic truth (--truth) are not locked.

  python3 score.py score <arm_name> <answers_dir> [--truth truth] [--out scores]
      per-dataset table scores/<arm>/datasets.csv and summary scores/<arm>/summary.json
  python3 score.py compare <arm_X> <arm_Y> [<arm_Y2> ...] [--out scores] [--reps 10000] [--seed 20261116]
      paired comparison X vs Y on squared SATT error, bootstrap clustered by setting.
      Several Y arms (e.g. A1 A2 A3) are averaged per dataset: the loss of "A" is the mean of its runs' squared errors.

Definitions (measurement split only). Headline numbers are in outcome-SD units, as in the paper (Dorie et al. 2019,
sec. 4.3): every error, interval length and PEHE is divided by sd_y, the sample SD (n-1) of the observed outcome y of
that dataset, so every setting weighs the same. Raw-unit versions are kept with the suffix _raw.
  error      = (estimate - satt) / sd_y (satt = mean over treated of y.1 - y.0, the paper's estimand)
  RMSE       = sqrt(mean error^2) over answered datasets; also with unanswered datasets filled by a fallback arm
  coverage   = share of ALL measurement datasets whose interval contains satt (unanswered count as not covered)
  PEHE       = per dataset sqrt(mean over units (ite_hat - (y.1 - y.0))^2); averaged over datasets with a valid ITE file
  failure    = share of measurement datasets not answered (missing row, non-finite value, ci_low > ci_high)
"""

import argparse
import datetime
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def load_truth(truth_dir: Path, split: str = "measure") -> pd.DataFrame:
    t = pd.read_csv(truth_dir / "datasets.csv")
    return t[t["split"] == split].reset_index(drop=True)


def read_answers(answers_dir: Path, truth: pd.DataFrame) -> pd.DataFrame:
    path = answers_dir / "satt.csv"
    a = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["dataset_id", "estimate", "ci_low", "ci_high"])
    a = a.drop_duplicates("dataset_id", keep="first")
    df = truth.merge(a, on="dataset_id", how="left")
    for c in ("estimate", "ci_low", "ci_high"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    finite = np.isfinite(df[["estimate", "ci_low", "ci_high"]]).all(axis=1)
    df["answered"] = finite & (df["ci_low"] <= df["ci_high"])
    df["error"] = np.where(df["answered"], df["estimate"] - df["satt"], np.nan)
    df["covered"] = df["answered"] & (df["ci_low"] <= df["satt"]) & (df["satt"] <= df["ci_high"])
    df["ci_length"] = np.where(df["answered"], df["ci_high"] - df["ci_low"], np.nan)
    return df


def sd_y(truth_dir: Path, dataset_id: str) -> float:
    u = pd.read_csv(truth_dir / "units" / f"{dataset_id}.csv.gz")
    y = np.where(u["z"] == 1, u["y.1"], u["y.0"])
    return float(np.std(y, ddof=1))


def pehe(answers_dir: Path, truth_dir: Path, dataset_id: str) -> float:
    f = answers_dir / "ite" / f"{dataset_id}.csv"
    if not f.exists():
        return math.nan
    u = pd.read_csv(truth_dir / "units" / f"{dataset_id}.csv.gz")
    true_ite = (u["y.1"] - u["y.0"]).to_numpy()
    est = pd.read_csv(f)
    if list(est.columns[:2]) != ["row", "ite"] or len(est) != len(u):
        return math.nan
    est = est.sort_values("row")
    if not (est["row"].to_numpy() == np.arange(1, len(u) + 1)).all():
        return math.nan
    ite = pd.to_numeric(est["ite"], errors="coerce").to_numpy()
    if not np.isfinite(ite).all():
        return math.nan
    return float(np.sqrt(np.mean((ite - true_ite) ** 2)))


def summarise(df: pd.DataFrame, fallback: pd.DataFrame | None = None) -> dict:
    ans = df[df["answered"]]
    out = {
        "n_datasets": int(len(df)),
        "n_answered": int(df["answered"].sum()),
        "failure_rate": float(1 - df["answered"].mean()),
        "rmse_answered": float(np.sqrt(np.mean(ans["error"] ** 2))) if len(ans) else None,
        "bias_answered": float(ans["error"].mean()) if len(ans) else None,
        "coverage_all": float(df["covered"].mean()),
        "mean_ci_length": float(ans["ci_length"].mean()) if len(ans) else None,
        "pehe_mean": float(df["pehe"].mean()) if df["pehe"].notna().any() else None,
        "rmse_answered_raw": float(np.sqrt(np.mean(ans["error_raw"] ** 2))) if len(ans) else None,
        "mean_ci_length_raw": float(ans["ci_length_raw"].mean()) if len(ans) else None,
        "pehe_mean_raw": float(df["pehe_raw"].mean()) if df["pehe_raw"].notna().any() else None,
        "n_pehe": int(df["pehe"].notna().sum()),
    }
    if fallback is not None:
        fb = fallback.set_index("dataset_id")["error"]
        filled = df["error"].where(df["answered"], df["dataset_id"].map(fb))
        out["rmse_filled"] = float(np.sqrt(np.mean(filled ** 2))) if filled.notna().all() else None
    return out


def lock(args, truth_dir: Path):
    """The measurement split of the real truth opens only when prereg_check passes (analysis plan, section 9)."""
    if args.split != "measure" or truth_dir.resolve() != (HERE / "truth").resolve():
        return
    import prereg_check
    problems = prereg_check.problems_for_scoring(args.arm, Path(args.answers_dir))
    if problems:
        sys.exit("score.py: the measurement scores stay closed.\n  " + "\n  ".join(problems))
    opened = Path(args.out) / "OPENED.json"
    if not opened.exists():
        opened.parent.mkdir(parents=True, exist_ok=True)
        head = subprocess.run(["git", "-C", str(HERE), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        opened.write_text(json.dumps({"opened_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                                      "first_arm": args.arm, "acic_eval_head": head,
                                      "checks_passed": [label for label, _ in prereg_check.check_all()]}, indent=1))


def cmd_score(args):
    truth_dir = Path(args.truth)
    lock(args, truth_dir)
    truth = load_truth(truth_dir, args.split)
    answers_dir = Path(args.answers_dir)
    df = read_answers(answers_dir, truth)
    df["sd_y"] = [sd_y(truth_dir, d) for d in df["dataset_id"]]
    df["pehe_raw"] = [pehe(answers_dir, truth_dir, d) for d in df["dataset_id"]]
    df["error_raw"], df["ci_length_raw"] = df["error"], df["ci_length"]
    df["error"] = df["error_raw"] / df["sd_y"]
    df["ci_length"] = df["ci_length_raw"] / df["sd_y"]
    df["pehe"] = df["pehe_raw"] / df["sd_y"]
    fallback = None
    if args.fallback:
        fallback = pd.read_csv(Path(args.out) / args.fallback / "datasets.csv")
    out_dir = Path(args.out) / args.arm
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / "datasets.csv", index=False)
    summary = summarise(df, fallback)
    summary["arm"] = args.arm
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def sq_loss(scores_dir: Path, arm: str) -> pd.DataFrame:
    d = pd.read_csv(scores_dir / arm / "datasets.csv")
    return d[["dataset_id", "setting", "error", "answered"]].assign(loss=d["error"] ** 2)


def paired_bootstrap(diff: pd.DataFrame, reps: int, seed: int) -> dict:
    """diff has columns setting, d (loss_X - loss_Y per dataset). Resample whole settings."""
    by = diff.groupby("setting")["d"].agg(["sum", "count"])
    sums, counts = by["sum"].to_numpy(), by["count"].to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(by), size=(reps, len(by)))
    boot = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    est = float(sums.sum() / counts.sum())
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return {"mean_diff_sq_error": est, "ci95": [float(lo), float(hi)], "n_settings": int(len(by)),
            "n_datasets": int(counts.sum()), "share_x_better": float((diff["d"] < 0).mean())}


def cmd_compare(args):
    scores_dir = Path(args.out)
    x = sq_loss(scores_dir, args.arm_x)
    ys = [sq_loss(scores_dir, a) for a in args.arm_y]
    y = ys[0][["dataset_id", "setting"]].copy()
    y["loss"] = np.mean(np.column_stack([v["loss"].to_numpy() for v in ys]), axis=1)
    m = x.merge(y, on=["dataset_id", "setting"], suffixes=("_x", "_y"))
    both = m.dropna(subset=["loss_x", "loss_y"])
    res = paired_bootstrap(both.assign(d=both["loss_x"] - both["loss_y"]), args.reps, args.seed)
    res.update({"x": args.arm_x, "y": args.arm_y, "n_dropped_unanswered": int(len(m) - len(both))})
    if len(ys) > 1:
        rm = [float(np.sqrt(np.nanmean(v["loss"]))) for v in ys]
        res["y_runs_rmse"] = rm
    print(json.dumps(res, indent=1))
    name = f"compare_{args.arm_x}_vs_{'+'.join(args.arm_y)}.json"
    (scores_dir / name).write_text(json.dumps(res, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("arm")
    s.add_argument("answers_dir")
    s.add_argument("--truth", default=str(HERE / "truth"))
    s.add_argument("--out", default=str(HERE / "scores"))
    s.add_argument("--split", default="measure", choices=["measure", "dev"], help="dev only for the dry run (T6)")
    s.add_argument("--fallback", default="", help="arm whose errors fill unanswered datasets (e.g. R-linear)")
    s.set_defaults(func=cmd_score)
    c = sub.add_parser("compare")
    c.add_argument("arm_x")
    c.add_argument("arm_y", nargs="+")
    c.add_argument("--out", default=str(HERE / "scores"))
    c.add_argument("--reps", type=int, default=10000)
    c.add_argument("--seed", type=int, default=20261116)
    c.set_defaults(func=cmd_compare)
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
