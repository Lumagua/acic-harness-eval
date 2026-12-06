"""Task 5b: control-only placebo on the 77 dev files (spec decision 10, Amendment 1, Amendment 3.2 item 7).

Output: results/05_placebo.csv, one row per file x draw (expected 231); the true SATT is 0.
Usage: uv run python src/05_placebo.py [n_jobs]
"""

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from multiprocessing import Pool

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aipw  # noqa: E402
import plant  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MIN_FAKE = 50


def run_file(dataset_id, draws, s_f):
    df = plant.load(dataset_id)
    _, _, e_tilde = plant.fit_plant(df, s_f)  # ẽ fitted on the full file
    ctrl = (df.z == 0).to_numpy()
    dc = df[ctrl].reset_index(drop=True)
    e_c = e_tilde[ctrl]
    x = aipw.prepare_x(df)[ctrl].reset_index(drop=True)  # categories fixed from the full file
    rows = []
    for u in draws:
        rng = np.random.default_rng(u["seed"])
        zs = (rng.random(len(dc)) < e_c).astype(int)
        redrawn = False
        if zs.sum() < MIN_FAKE or (len(zs) - zs.sum()) < MIN_FAKE:
            zs = (rng.random(len(dc)) < e_c).astype(int)
            redrawn = True
        res = aipw.estimate(x, zs, dc.y.to_numpy(), u["seed"])
        rows.append(dict(dataset_id=dataset_id, cell="placebo", draw=u["draw"], seed=u["seed"], truth=0.0,
                         sd_y0=float(dc.y.std(ddof=0)), redrawn=redrawn, **aipw.summary(res)))
    return rows


def main(n_jobs):
    spec = plant.load_spec()
    by_file = {}
    for u in spec["draw_seeds"]:
        if u["cell"] == "placebo":
            by_file.setdefault(u["dataset_id"], []).append(u)
    print(f"placebo: {len(by_file)} files, {sum(map(len, by_file.values()))} draws; rows kept per file = real controls")
    t0 = time.time()
    with Pool(n_jobs) as pool:  # stdlib pool: the sandbox blocks the sysconf call of joblib/loky
        out = pool.starmap(run_file, [(i, d, spec["file_seeds"][i]) for i, d in sorted(by_file.items())])
    df = pd.DataFrame([r for rows in out for r in rows])
    df["err_std"] = df.satt / df.sd_y0
    df["covered"] = (df.ci_low <= 0) & (0 <= df.ci_high)
    df.to_csv(ROOT / "results/05_placebo.csv", index=False)
    print(f"wrote {len(df)} rows in {time.time() - t0:.0f} s; controls per file {df.n.min()}-{df.n.max()}; "
          f"fake treated {df.n1.min()}-{df.n1.max()}; redraws: {int(df.redrawn.sum())}; "
          f"NaN in key columns: {int(df[['satt', 'se', 'ci_low', 'ci_high']].isna().sum().sum())}")
    assert len(df) == 231, len(df)
    assert np.isfinite(df[["satt", "se", "ci_low", "ci_high"]].to_numpy()).all()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
