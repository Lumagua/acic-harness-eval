"""Task 7: the shared estimator on the 231 measurement files (spec decisions 1-5, 14; Amendments 3.1-3.4). Run only
after the gate passed (results/06_gate.csv, OVERALL = PASS).

Outputs: answers/satt.csv (dataset_id,estimate,ci_low,ci_high), answers/ite/<dataset_id>.csv (row,ite: conditional-mean
effect predictions, A3.4), results/07_measure_diagnostics.csv (ê range, clip counts, overlap label, fallbacks, mean ITE
over the treated vs θ̂: a diagnostic with no equality requirement).
Usage: uv run python src/07_measure.py [n_jobs]
"""

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def run_file(path):
    did = path.name.removesuffix(".csv.gz")
    df = pd.read_csv(path)
    assert df.shape == (4802, 60), (did, df.shape)
    try:
        res = aipw.estimate(aipw.prepare_x(df), df.z, df.y, aipw.file_seed(did))
    except ValueError as err:  # A3.3: SATT not identified (n1 = 0 or n0 = 0); no value is invented
        return dict(dataset_id=did, unanswered_reason=str(err)), None
    ite = pd.DataFrame({"row": np.arange(1, len(df) + 1), "ite": res["ite"]})
    return dict(dataset_id=did, file_seed=aipw.file_seed(did), unanswered_reason="", **aipw.summary(res)), ite


def main(n_jobs):
    gate = pd.read_csv(ROOT / "results/06_gate.csv")
    if gate.loc[gate.cell == "OVERALL", "result"].item() != "PASS":
        sys.exit("STOP: the gate did not pass (decision 13); measurement files are not run")
    files = sorted((ROOT / "data/raw/measure").glob("*.csv.gz"))
    print(f"measurement run: {len(files)} files")
    with Pool(n_jobs) as pool:  # stdlib pool: the sandbox blocks the sysconf call of joblib/loky
        out = pool.map(run_file, files)
    (ROOT / "answers/ite").mkdir(parents=True, exist_ok=True)
    for diag, ite in out:
        if ite is not None:
            ite.to_csv(ROOT / f"answers/ite/{diag['dataset_id']}.csv", index=False)
    diag = pd.DataFrame([d for d, _ in out])
    diag["gap_ite_minus_satt"] = diag.mean_ite_treated - diag.satt
    diag.to_csv(ROOT / "results/07_measure_diagnostics.csv", index=False)
    ans = diag[diag.unanswered_reason == ""]
    print(f"answered: {len(ans)}; unanswered: {len(diag) - len(ans)} "
          f"{list(diag.loc[diag.unanswered_reason != '', 'dataset_id'])}")
    vals = ans[["satt", "ci_low", "ci_high"]].to_numpy()
    if not np.isfinite(vals).all() or (ans.ci_low > ans.ci_high).any():
        sys.exit("STOP: non-finite value or ci_low > ci_high (edge case of the spec)")
    ans.rename(columns={"satt": "estimate"})[["dataset_id", "estimate", "ci_low", "ci_high"]].to_csv(
        ROOT / "answers/satt.csv", index=False)
    print(f"wrote answers/satt.csv ({len(ans)} rows) and {len(ans)} ITE files")
    print(f"edge cases: files with n1 < 200: {int((ans.n1 < 200).sum())}; held-out fold arm < 20: "
          f"{int((ans.min_fold_arm < 20).sum())}; fallbacks: {int(ans.n_fallback.sum())}; SE = 0: {int((ans.se == 0).sum())}; "
          f"files with clipping: {int((ans.n_clipped > 0).sum())}; limited_overlap: {int(ans.limited_overlap.sum())}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
