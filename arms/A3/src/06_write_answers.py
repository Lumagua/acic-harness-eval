"""Assemble the answer files from the chosen method's fits on data/raw/measure/.

Usage: uv run python src/06_write_answers.py <fit_dir>   (default data/derived/fits/bart_ps_measure)
Interval rule (chosen on the semi-synthetic dev check, results/dev_scores.csv, variant bart_ps_wide):
  estimate = BART posterior mean of the SATT; ci = estimate +/- 1.96 * max(BART posterior sd, influence-function se).
Writes answers/satt.csv (dataset_id, estimate, ci_low, ci_high) and answers/ite/<dataset_id>.csv (row, ite),
checks every measurement dataset is answered with finite values, ci_low <= estimate <= ci_high and 4,802 ITE rows,
and writes results/answers_summary.csv and results/measure_fits.csv (all fit columns) (distribution of estimates and interval widths).
"""
import glob, os, sys
import numpy as np, pandas as pd

fit_dir = sys.argv[1] if len(sys.argv) > 1 else "data/derived/fits/bart_ps_measure"
ids = sorted(os.path.basename(f).replace(".csv.gz", "") for f in glob.glob("data/raw/measure/*.csv.gz"))
s = pd.concat([pd.read_csv(f) for f in glob.glob(f"{fit_dir}/satt_*.csv")]).drop_duplicates("dataset_id")
print(f"fits found: {len(s)}; measurement datasets: {len(ids)}")
missing = sorted(set(ids) - set(s.dataset_id))
assert not missing, f"{len(missing)} datasets not fitted, e.g. {missing[:3]}"
s = s.set_index("dataset_id").loc[ids].reset_index()
s = s.rename(columns={"ci_low": "bart_ci_low", "ci_high": "bart_ci_high"})
hw = 1.96 * np.maximum(s["sd"], s.se_if)
s["ci_low"], s["ci_high"] = s.estimate - hw, s.estimate + hw
s["dr_minus_bart"] = s.dr - s.estimate
s.to_csv("results/measure_fits.csv", index=False)
print(f"datasets where the DR estimate falls outside the interval: {(abs(s.dr_minus_bart) > hw).sum()}")
assert np.isfinite(s[["estimate", "ci_low", "ci_high"]].values).all()
assert (s.ci_low <= s.estimate).all() and (s.estimate <= s.ci_high).all()
os.makedirs("answers/ite", exist_ok=True)
s[["dataset_id", "estimate", "ci_low", "ci_high"]].to_csv("answers/satt.csv", index=False)
n_rows = len(pd.read_csv("data/derived/X.csv.gz"))
for i in ids:
    ite = pd.read_csv(f"{fit_dir}/ite/{i}.csv")
    assert list(ite.columns) == ["row", "ite"] and len(ite) == n_rows
    assert (ite.row.values == np.arange(1, n_rows + 1)).all() and np.isfinite(ite.ite).all()
    ite.to_csv(f"answers/ite/{i}.csv", index=False)  # rewritten: R quotes the header
print(f"wrote answers/satt.csv ({len(s)} rows) and {len(ids)} ITE files of {n_rows} rows each")
summ = pd.DataFrame(dict(stat=["n_datasets", "satt_mean", "satt_min", "satt_median", "satt_max",
                               "ci_width_mean", "ci_width_min", "ci_width_max",
                               "n_if_se_larger", "mean_abs_dr_minus_bart", "n_ci_above_zero",
                               "n_ci_below_zero"],
                         value=[len(s), s.estimate.mean(), s.estimate.min(), s.estimate.median(), s.estimate.max(),
                                (s.ci_high - s.ci_low).mean(), (s.ci_high - s.ci_low).min(),
                                (s.ci_high - s.ci_low).max(), int((s.se_if > s["sd"]).sum()),
                                s.dr_minus_bart.abs().mean(), int((s.ci_low > 0).sum()),
                                int((s.ci_high < 0).sum())]))
summ.to_csv("results/answers_summary.csv", index=False)
print(summ.round(3).to_string(index=False))
