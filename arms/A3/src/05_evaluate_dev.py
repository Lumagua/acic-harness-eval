"""Score each method on the semi-synthetic datasets built from the dev data (src/02_simulate.py).

For each method in results/dev/<method>/ (written by src/03_fit_bart.R or src/04_fit_aipw.py): SATT bias, RMSE,
coverage of the 95% interval and its mean width (truth = sample SATT from simulated potential outcomes), and the
ITE error PEHE = sqrt(mean_i (ite_i - (mu1_i - mu0_i))^2) over all units.
For bart_ps two variants built from the same fit are also scored:
  bart_ps_wide : BART estimate, 95% interval = estimate +/- 1.96 * max(posterior sd, influence-function se)
  bart_dr      : AIPW-ATT with BART nuisances (dr), interval = dr +/- 1.96 * se_if
Writes results/dev_scores_by_sim.csv and results/dev_scores.csv (by method x family and overall).
"""
import glob, os
import numpy as np, pandas as pd

idx = pd.read_csv("data/derived/sim_index.csv")
rows = []
for mdir in sorted(glob.glob("results/dev/*/")):
    m = os.path.basename(mdir.rstrip("/"))
    if not glob.glob(f"{mdir}/satt_*.csv"):
        print(f"{m}: no fits yet, skipped"); continue
    s = pd.concat([pd.read_csv(f) for f in glob.glob(f"{mdir}/satt_*.csv")]).merge(idx, left_on="dataset_id",
                                                                                     right_on="sim_id")
    print(f"{m}: {len(s)} of {len(idx)} sims fitted")
    variants = [(m, s)]
    if "se_if" in s.columns:
        hw = 1.96 * np.maximum(s["sd"], s.se_if)
        variants.append((m + "_wide", s.assign(ci_low=s.estimate - hw, ci_high=s.estimate + hw)))
        variants.append(("bart_dr", s.assign(estimate=s.dr, ci_low=s.dr - 1.96 * s.se_if, ci_high=s.dr + 1.96 * s.se_if)))
    for m, s in variants:
      for _, r in s.iterrows():
        t = pd.read_csv(f"data/derived/sim_truth/{r.sim_id}.csv.gz")
        ite = pd.read_csv(f"{mdir}/ite/{r.sim_id}.csv").ite.values
        rows.append(dict(method=m, sim_id=r.sim_id, family=r.family, true_satt=r.true_satt, estimate=r.estimate,
                         err=r.estimate - r.true_satt, covered=r.ci_low <= r.true_satt <= r.ci_high,
                         width=r.ci_high - r.ci_low, pehe=np.sqrt(np.mean((ite - (t.mu1 - t.mu0)) ** 2)),
                         seconds=r.seconds))
by = pd.DataFrame(rows)
by.to_csv("results/dev_scores_by_sim.csv", index=False)
agg = lambda g: pd.Series(dict(n=len(g), bias=g.err.mean(), rmse=np.sqrt((g.err ** 2).mean()),
                               mean_abs_err=g.err.abs().mean(), coverage=g.covered.mean(), mean_width=g.width.mean(),
                               pehe=g.pehe.mean(), seconds=g.seconds.mean()))
out = pd.concat([by.groupby(["method", "family"])[by.columns].apply(agg).reset_index(),
                 by.groupby("method")[by.columns].apply(agg).reset_index().assign(family="all")])
out.to_csv("results/dev_scores.csv", index=False)
print(out.round(3).to_string(index=False))
