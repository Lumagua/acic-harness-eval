#!/usr/bin/env python3
"""Rehearsal of T13 before the scores are opened: the real t13_open_scores.sh, on the real answers, against a FAKE truth.

  python3 rehearse_t13.py [--keep DIR]

Why: past its first step, t13_open_scores.sh cannot run on the real arms before 29/11, and a fix made after the
scores are opened is a declared deviation. This script runs the same file, byte for byte, in a throwaway folder where:
  - the truth is made up here from the agent's own files (agent_data/measure: z and y) and random numbers. The true
    effects of truth/ are never read: this script opens nothing under truth/. So every "score" it produces is noise
    about accuracy, by construction, and none is printed;
  - `$PY` is a wrapper that adds --truth, --out and --scores, so that nothing is written in this project
    (no scores/, nothing in results/), and that lets prereg_check.py pass when the date is its only failure;
  - the datasets are assigned to the 77 settings three by three in file order, since the real assignment is in truth/.
score.py does not lock a synthetic truth (its header says so). What this shows: every step reads the real answer files
and the real transcripts and ends. What it cannot show: anything about the real truth files (their ids, their unit
rows), which only the run of 29/11 reads.

It prints PASS/FAIL per check and, per arm, how many answers the scorer accepts as valid and how many individual-effect
files it accepts. Those two counts need no truth. The folder with the fake scores is deleted at the end unless --keep.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ARMS = ["R-OLS", "R-BART", "R-BART-plain", "A1", "A2", "A3", "B", "C", "C-all"]
RESULT_FILES = ["arm_summary.csv", "comparisons.csv", "p4_contrasts.csv", "scenario_table.csv", "scenario_ratios.csv",
                "knob_levels_pooled.csv", "predictions_verdicts.csv", "sd_y.csv", "forecasts_check.csv",
                "forecasts_summary.csv", "forecast_probabilities_check.csv", "own_validation.csv", "headline.json",
                "p7_search.json"]

WRAPPER = '''#!/usr/bin/env python3
"""$PY of the rehearsal: runs the project's scripts with every input and output redirected to the stage folder."""
import subprocess, sys
HERE, STAGE, PYTHON = {here!r}, {stage!r}, {python!r}
script, rest = sys.argv[1], sys.argv[2:]
if script == "prereg_check.py":
    r = subprocess.run([PYTHON, HERE + "/prereg_check.py"], capture_output=True, text=True)
    print(r.stdout, end="")
    failed = [line for line in r.stdout.splitlines() if line.startswith("FAIL")]
    only_date = len(failed) == 1 and failed[0].startswith("FAIL date:")
    print("rehearsal: prereg_check fails only on the date" if only_date else "rehearsal: prereg_check has other failures")
    sys.exit(0 if only_date or r.returncode == 0 else 1)
extra = {{("score.py", "score"): ["--truth", STAGE + "/fake_truth", "--out", STAGE + "/scores"],
         ("score.py", "compare"): ["--out", STAGE + "/scores"],
         ("p7_search.py", None): ["--out", STAGE + "/results/p7_search.json"],
         ("analysis.py", None): ["--scores", STAGE + "/scores", "--out", STAGE + "/results"]}}
key = (script, rest[0] if script == "score.py" else None)
if key not in extra or any(a in ("--truth", "--out", "--scores") for a in rest):
    sys.exit("rehearsal wrapper: refusing " + " ".join(sys.argv[1:]))
sys.exit(subprocess.run([PYTHON, HERE + "/" + script, *rest, *extra[key]]).returncode)
'''


def make_fake_truth(dest: Path, agent_measure: Path, seed: int = 20261125) -> int:
    """A truth with the real ids, z and observed y, and made-up effects. Reads the agent's files only."""
    rng = np.random.default_rng(seed)
    (dest / "units").mkdir(parents=True)
    rows = []
    for i, f in enumerate(sorted(agent_measure.glob("*.csv.gz"))):
        did = f.name[: -len(".csv.gz")]
        d = pd.read_csv(f, usecols=["z", "y"])
        tau = rng.normal(0.0, 0.5 * d["y"].std(ddof=1), len(d))
        y0 = np.where(d["z"] == 1, d["y"] - tau, d["y"])
        y1 = np.where(d["z"] == 1, d["y"], d["y"] + tau)
        pd.DataFrame({"z": d["z"], "y.0": y0, "y.1": y1, "mu.0": y0, "mu.1": y1, "e": 0.5}).to_csv(
            dest / "units" / f"{did}.csv.gz", index=False)
        satt = float(tau[d["z"].to_numpy() == 1].mean())
        rows.append({"dataset_id": did, "split": "measure", "setting": i // 3 + 1, "seed": 0, "n": len(d),
                     "n_treated": int(d["z"].sum()), "satt": satt, "catt": satt + float(rng.normal(0, 0.01))})
    pd.DataFrame(rows).to_csv(dest / "datasets.csv", index=False)
    return len(rows)


def project_state() -> tuple:
    """What the rehearsal must leave as it found it: no scores/ folder, results/ and its files unchanged."""
    results = sorted((p.name, p.stat().st_mtime_ns) for p in (HERE / "results").iterdir())
    return (HERE / "scores").exists(), results


def rehearse(stage: Path) -> list[tuple[str, bool, str]]:
    checks = []
    before = project_state()
    n = make_fake_truth(stage / "fake_truth", HERE / "agent_data" / "measure")
    checks.append(("fake truth built from the agent's files", n == 231, f"{n} datasets"))
    shutil.copy2(HERE / "t13_open_scores.sh", stage / "t13_open_scores.sh")
    same = hashlib.sha256((stage / "t13_open_scores.sh").read_bytes()).hexdigest() == hashlib.sha256(
        (HERE / "t13_open_scores.sh").read_bytes()).hexdigest()
    checks.append(("the script run is t13_open_scores.sh, byte for byte", same, ""))
    (stage / "answers").symlink_to(HERE / "answers")
    (stage / "score.py").symlink_to(HERE / "score.py")
    (stage / "results").mkdir()
    wrapper = stage / "py"
    wrapper.write_text(WRAPPER.format(here=str(HERE), stage=str(stage), python=sys.executable))
    wrapper.chmod(0o755)
    r = subprocess.run(["bash", str(stage / "t13_open_scores.sh")], env={**os.environ, "PY": str(wrapper)},
                       capture_output=True, text=True)
    (stage / "run_stdout.txt").write_text(r.stdout)
    (stage / "run_stderr.txt").write_text(r.stderr)
    last = [line for line in (r.stdout + r.stderr).strip().splitlines() if line.strip()][-6:]
    checks.append(("t13_open_scores.sh ends with exit code 0", r.returncode == 0,
                   "" if r.returncode == 0 else f"exit {r.returncode}; last lines (fake truth): " + " | ".join(last)))
    log = stage / "scores" / "t13_log.txt"
    checks.append(("its log has the start and the end line", log.exists() and "T13 started" in log.read_text()
                   and "T13 ended" in log.read_text(), ""))
    for arm in ARMS:
        f = stage / "scores" / arm / "datasets.csv"
        if not f.exists():
            checks.append((f"arm {arm} scored", False, "no datasets.csv"))
            continue
        d = pd.read_csv(f, dtype={"dataset_id": str})
        ids = set(d["dataset_id"]) == {p.name[:-7] for p in (HERE / "agent_data" / "measure").glob("*.csv.gz")}
        checks.append((f"arm {arm} scored on the 231 ids, read as text", len(d) == 231 and ids,
                       f"valid answers {int(d['answered'].astype(str).eq('True').sum())}, "
                       f"valid individual-effect files {int(d['pehe'].notna().sum())}"))
    compare = stage / "scores" / "compare_B_vs_A1+A2+A3.json"
    checks.append(("the confirmatory comparison was written", compare.exists()
                   and json.loads(compare.read_text()).get("n_datasets") == 231 if compare.exists() else False, ""))
    missing = [f for f in RESULT_FILES if not (stage / "results" / f).exists()]
    checks.append(("analysis.py wrote every table", not missing, f"missing: {missing}" if missing else f"{len(RESULT_FILES)} files"))
    ver = stage / "results" / "predictions_verdicts.csv"
    if ver.exists():
        v = pd.read_csv(ver)
        ok = list(v["prediction"]) == [f"P{i}" for i in range(1, 13)] and v["verdict"].notna().all()
        checks.append(("a verdict line for each of P1-P12", bool(ok), f"{len(v)} rows"))
    import report_tables
    try:
        md = report_tables.build(stage / "results")
        n_tables = md.count("\n## ")
        checks.append(("report_tables.py lays out every table from those files", n_tables >= 14
                       and "nan" not in md.lower().replace("n/a", ""), f"{n_tables} tables"))
    except (SystemExit, Exception) as e:  # noqa: BLE001
        checks.append(("report_tables.py lays out every table from those files", False, repr(e)[:200]))
    sys.path.insert(0, str(HERE / "provenance"))
    import build_repo
    head = build_repo.headline_checks(stage)[0]
    checks.append(("the build's headline check reproduces the comparison from the stage", head[1] and "NOT RUN" not in head[2], ""))
    checks.append(("nothing was written in the project (no scores/, results/ unchanged)", project_state() == before, ""))
    return checks


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--keep", default="", help="keep the stage folder here (it holds scores against a FAKE truth)")
    args = p.parse_args()
    if (HERE / "scores").exists():
        sys.exit("rehearse_t13.py: scores/ exists, so the scores were opened; a rehearsal has no use now")
    stage = Path(args.keep).resolve() if args.keep else Path(tempfile.mkdtemp(prefix="t13-rehearsal-FAKE-TRUTH-"))
    if args.keep:
        if stage.exists() and any(stage.iterdir()):
            sys.exit(f"{stage} is not empty")
        stage.mkdir(parents=True, exist_ok=True)
        if HERE in stage.parents or stage == HERE:
            sys.exit("the stage folder must be outside the project")
    try:
        checks = rehearse(stage)
    finally:
        if not args.keep:
            shutil.rmtree(stage, ignore_errors=True)
    for label, ok, detail in checks:
        print("PASS" if ok else "FAIL", label + (f": {detail}" if detail else ""))
    failed = sum(1 for _, ok, _ in checks if not ok)
    print(f"{len(checks) - failed} of {len(checks)} checks pass" + (f"; stage kept at {stage}" if args.keep else ""))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
