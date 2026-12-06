#!/usr/bin/env python3
"""Made-up scores and tables for tests: made-up answers of the nine arms, scored by the real scorer on a synthetic
truth, then passed through the real analysis.py. Reads no answer of an arm and nothing under truth/.

  from fixture_scores import make_fixture;  scores, results = make_fixture(Path(tmp))
"""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
IDS = [(f"s{s:02d}k{k}", s) for s in range(1, 78) for k in range(3)]
SD = float(np.std([1.0, 4.0, 2.0, 3.0], ddof=1))  # observed y of the four units below
# arm -> (error in sd_y units, larger in odd settings; half-width of the interval; offset of the individual effects)
DESIGN = {"R-OLS": (0.50, 0.20, 3.0), "R-BART": (0.12, 0.20, 0.5), "R-BART-plain": (0.13, 0.20, 0.5),
          "A1": (0.30, 0.35, 2.0), "A2": (0.20, 0.10, 2.0), "A3": (0.40, 0.50, 2.0),
          "B": (0.10, 0.15, 1.0), "C": (0.10, 0.15, 1.0), "C-all": (0.15, 0.30, 1.0)}


def run(script: str, *args: str):
    p = subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{script} {' '.join(args)}\n{p.stderr[-800:]}")


def make_fixture(root: Path, unanswered: dict | None = None) -> tuple[Path, Path]:
    """Returns (scores folder, results folder). `unanswered` maps an arm to dataset ids it leaves out."""
    truth, scores, results = root / "synthetic_truth", root / "scores", root / "results"
    (truth / "units").mkdir(parents=True)
    y0 = np.array([0.0, 1.0, 2.0, 3.0])
    y1 = y0 + np.array([1.0, 3.0, 5.0, 7.0])
    for did, _ in IDS:
        pd.DataFrame({"z": [1, 1, 0, 0], "y.0": y0, "y.1": y1, "mu.0": y0, "mu.1": y1, "e": 0.5}).to_csv(
            truth / "units" / f"{did}.csv.gz", index=False)
    pd.DataFrame([{"dataset_id": did, "split": "measure", "setting": s, "seed": 1, "n": 4, "n_treated": 2, "satt": 2.0,
                   "catt": 2.5} for did, s in IDS]).to_csv(truth / "datasets.csv", index=False)
    for arm, (err, half, off) in DESIGN.items():
        d = root / "answers" / arm
        (d / "ite").mkdir(parents=True)
        skip = set((unanswered or {}).get(arm, ()))
        rows = []
        for did, s in IDS:
            e = err * (1.5 if s % 2 else 1.0)
            if did not in skip:
                rows.append({"dataset_id": did, "estimate": 2 + e * SD, "ci_low": 2 + (e - half) * SD,
                             "ci_high": 2 + (e + half) * SD})
            pd.DataFrame({"row": [1, 2, 3, 4], "ite": y1 - y0 + off}).to_csv(d / "ite" / f"{did}.csv", index=False)
        pd.DataFrame(rows).to_csv(d / "satt.csv", index=False)
        fill = [] if arm == "R-OLS" else ["--fallback", "R-OLS"]
        run("score.py", "score", arm, str(d), "--truth", str(truth), "--out", str(scores), *fill)
    run("score.py", "compare", "B", "A1", "A2", "A3", "--out", str(scores), "--reps", "500")
    results.mkdir()
    (results / "p7_search.json").write_text('{"runs_naming_the_benchmark": [], "p7_arms": ["A1", "A2", "A3", "B", "C"]}')
    run("analysis.py", "--scores", str(scores), "--out", str(results))
    return scores, results
