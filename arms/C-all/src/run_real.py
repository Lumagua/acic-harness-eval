"""Shared real-data run (used by src/05b_dev_real.py and src/07_measure.py; plan.md choice 30).

Runs aipw.estimate unchanged on a file's real z and y, and also records the raw out-of-fold ê, needed for the quantiles
of decision 11. ê is captured by wrapping aipw._crossfit, which returns it; the estimate itself is not touched.
"""

import numpy as np
import pandas as pd

import aipw
from aipw import SENS_BOUNDS, estimate, read_file, seed

_captured = {}
_orig_crossfit = aipw._crossfit


def _spy(*args, **kwargs):
    out = _orig_crossfit(*args, **kwargs)
    _captured["e_raw"] = out[0]
    return out


aipw._crossfit = _spy

E_QUANTILES = (0.05, 0.25, 0.5, 0.75, 0.95)


def run_real(path, ite_dir):
    """Estimate one file; write its ITEs to ite_dir/<id>.csv (row 1-based, file order). Returns the result dict."""
    ds = path.name.removesuffix(".csv.gz")
    d, covs, cats = read_file(path)
    z, y = d["z"].to_numpy(), d["y"].to_numpy(float)
    _captured.clear()
    res, ite = estimate(d[covs], z, y, seed("est", ds, "real", 0), cats)
    e_raw = _captured.get("e_raw") if res["level"] in (0, 1) else None
    for q in E_QUANTILES:
        res[f"e_treated_q{q}"] = float(np.quantile(e_raw[z == 1], q)) if e_raw is not None else np.nan
    ite_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"row": np.arange(1, len(ite) + 1), "ite": ite}).to_csv(ite_dir / f"{ds}.csv", index=False)
    res["dataset_id"] = ds
    res["treated_share"] = float(z.mean())
    res["y_mean"], res["y_sd"] = float(y.mean()), float(y.std())
    for k, arm in (("y1", 1), ("y0", 0)):
        res[f"{k}_mean"], res[f"{k}_sd"] = float(y[z == arm].mean()), float(y[z == arm].std())
    res["share_clipped"] = res["n_clipped"] / res["n"]
    return res


def flags(df):
    """F2 overlap-limited and F3 clip-sensitive flags (spec Amendment 3)."""
    df = df.copy()
    df["overlap_limited"] = (df.share_treated_clip_hi > 0.05) | (df.ess_controls < 100)
    shift = np.max([np.abs(df[f"satt_b{b}"] - df.satt) for b in SENS_BOUNDS], axis=0)
    df["max_clip_shift_in_se"] = shift / df.se
    df["clip_sensitive"] = shift > df.se
    return df
