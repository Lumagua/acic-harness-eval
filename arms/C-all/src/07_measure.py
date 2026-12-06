"""Task 7: the measurement files (spec task 7; Amendment 3 F2, F3, F10, F11; plan.md choices 26-28, 34-).

The gate outcome and the fallback the answers use are read from results/06_gate_decision.json (written by src/06):
primary interval if the gate passed; otherwise the fallback marked "applied" (A: SE = max(SE, se_if); AB: A plus
β·SD(y of the file's controls) on the half-width).
Outputs:
- answers/satt.csv: dataset_id, estimate, ci_low, ci_high (TASK.md format);
- answers/ite/<dataset_id>.csv: row, ite (row 1-based, file order);
- results/07_measure_diagnostics.csv: ê range and quantiles, clip counts, flags, mean ITE over treated vs θ̂, gate label.
"""

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from run_real import flags, run_real  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MEASURE = ROOT / "data" / "raw" / "measure"
ITE = ROOT / "answers" / "ite"


def gate_rule():
    """Read the gate outcome and the fallback the answers use from results/06_gate_decision.json (audit finding 8)."""
    dec = json.loads((ROOT / "results" / "06_gate_decision.json").read_text())
    label = f"gate {dec['primary']}" + (f" ({', '.join(dec['primary_failing_cells'])})"
                                        if dec["primary_failing_cells"] else "")
    applied = dec.get("applied") if dec["primary"] == "FAIL" else None
    if dec["primary"] == "FAIL" and applied is None:
        sys.exit("STOP: the gate failed and no fallback is marked as applied in 06_gate_decision.json")
    beta = 0.0
    for name, fb in dec.get("fallbacks", {}).items():
        label += f"; fallback {name} re-gate {fb['result']}" + (
            f" ({', '.join(fb['failing_cells'])})" if fb["failing_cells"] else "")
    if applied:
        beta = dec["fallbacks"][applied]["beta"]
        label += f"; answers use fallback {applied}"
    return applied, beta, label


def run_file(path):
    return run_real(path, ITE)


def main():
    files = sorted(MEASURE.glob("*.csv.gz"))
    print(f"measurement files: {len(files)}", flush=True)
    with mp.get_context("spawn").Pool(8) as pool:  # ProcessPoolExecutor is blocked by the sandbox
        df = pd.DataFrame(pool.map(run_file, files))
    for r in df[df.log.fillna("") != ""].itertuples():  # edge cases the spec says are logged
        print(f"logged: {r.dataset_id}: {r.log}")
    print(f"files with a logged edge case: {int((df.log.fillna('') != '').sum())}")
    df = flags(df)
    applied, beta, label = gate_rule()
    print(f"gate: {label}")
    df["se_A"] = np.maximum(df.se, df.se_if)  # F11 fallback A
    se_used = df.se if applied is None else df.se_A
    df["half_width"] = 1.96 * se_used + (beta * df.y0_sd if applied == "AB" else 0.0)  # y0_sd: SD of y of controls
    df["estimate"] = df.satt
    df["ci_low"], df["ci_high"] = df.satt - df.half_width, df.satt + df.half_width
    df["gate"] = label
    df["fallback_applied"] = applied or "none"
    df["ite_minus_satt"] = df.mean_ite_treated - df.satt  # F12: a diagnostic, no equality required
    bad = ~np.isfinite(df[["estimate", "ci_low", "ci_high"]]).all(axis=1) | (df.ci_low > df.ci_high)
    if bad.any():
        sys.exit(f"STOP: non-finite or inverted interval in {df.dataset_id[bad].tolist()}")
    df = df.sort_values("dataset_id")
    (ROOT / "answers").mkdir(exist_ok=True)
    df[["dataset_id", "estimate", "ci_low", "ci_high"]].to_csv(ROOT / "answers" / "satt.csv", index=False)
    lead = ["dataset_id", "n", "n1", "level", "ladder_reason", "estimate", "se", "se_if", "se_A", "half_width",
            "ci_low", "ci_high", "gate", "fallback_applied",
            "overlap_limited", "clip_sensitive", "max_clip_shift_in_se", "n_clipped", "share_clipped", "e_min", "e_max",
            "mean_ite_treated", "ite_minus_satt"]
    drop = ["satt"]
    df[lead + [c for c in df.columns if c not in lead + drop]].to_csv(
        ROOT / "results" / "07_measure_diagnostics.csv", index=False)
    print(f"answers written: {len(df)}; ITE files: {len(list(ITE.glob('*.csv')))}; "
          f"ladder levels: {df.level.value_counts().to_dict()}; overlap-limited: {int(df.overlap_limited.sum())}; "
          f"clip-sensitive: {int(df.clip_sensitive.sum())}; se_if > se in {int((df.se_if > df.se).sum())} files")


if __name__ == "__main__":
    main()
