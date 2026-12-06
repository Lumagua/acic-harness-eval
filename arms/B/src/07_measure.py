"""Task 7: run the shared estimator (src/aipw.py) on the 231 measurement files.

Writes answers/satt.csv (dataset_id,estimate,ci_low,ci_high), answers/ite/<dataset_id>.csv (row,ite; row 1-based in
file order), results/07_measure_diagnostics.csv and results/07_hashes.txt (SHA-256 of every answer file, for the
byte-for-byte rerun check). Refuses to run unless the pooled gate results/06c_gate_pooled.csv says PASS (D13 and the plan.md amendment). Stops on any non-finite answer.
"""

import hashlib
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from aipw import aipw_att, file_seed, prepare_X, summary_row  # noqa: E402

ANS = ROOT / "answers"
ITE = ANS / "ite"
FMT = "%.10g"


def run_file(path):
    did = path.name.removesuffix(".csv.gz")
    df = pd.read_csv(path)
    r = aipw_att(prepare_X(df), df["z"], df["y"], file_seed(did))
    ite = pd.DataFrame({"row": np.arange(1, len(df) + 1), "ite": r["ite"]})
    ite.to_csv(ITE / f"{did}.csv", index=False, float_format=FMT)
    row = dict(dataset_id=did, **summary_row(r))
    row["clipped_share"] = row["n_clipped"] / row["n"]
    row["mean_ite_minus_theta"] = row["mean_ite_treated"] - row["theta"]
    return row


def main():
    gate = pd.read_csv(ROOT / "results" / "06c_gate_pooled.csv")
    if not (gate["gate"] == "PASS").all():
        print("STOP: results/06c_gate_pooled.csv is not PASS; the measurement files are not run (D13).")
        sys.exit(2)
    ITE.mkdir(parents=True, exist_ok=True)
    files = sorted((ROOT / "data" / "raw" / "measure").glob("*.csv.gz"))
    print(f"measurement files: {len(files)}")
    with Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox (os.sysconf)
        diag = pd.DataFrame(ex.map(run_file, files)).sort_values("dataset_id").reset_index(drop=True)
    bad = diag[~np.isfinite(diag[["theta", "ci_low", "ci_high"]]).all(axis=1) | (diag.ci_low > diag.ci_high)]
    if len(bad):
        print("STOP: invalid answers for", list(bad.dataset_id))
        sys.exit(1)
    satt = diag[["dataset_id", "theta", "ci_low", "ci_high"]].rename(columns={"theta": "estimate"})
    satt.to_csv(ANS / "satt.csv", index=False, float_format=FMT)
    diag.to_csv(ROOT / "results" / "07_measure_diagnostics.csv", index=False)
    hashes = [f"{hashlib.sha256((ANS / 'satt.csv').read_bytes()).hexdigest()}  answers/satt.csv"]
    hashes += [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  answers/ite/{p.name}" for p in sorted(ITE.glob("*.csv"))]
    (ROOT / "results" / "07_hashes.txt").write_text("\n".join(hashes) + "\n")
    print(f"rows in answers/satt.csv: {len(satt)}; ITE files: {len(list(ITE.glob('*.csv')))}")
    print(f"files with any ê clipped: {int((diag.n_clipped > 0).sum())}; small folds: {int(diag.small_fold.sum())}; "
          f"n1 < 200: {int(diag.small_n1.sum())}")
    print(f"max |mean ITE over treated - θ̂|: {diag.mean_ite_minus_theta.abs().max():.4f}")


if __name__ == "__main__":
    main()
