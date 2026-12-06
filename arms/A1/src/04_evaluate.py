"""Evaluate the BART estimator.
(a) Semi-synthetic check (known truth): bias, RMSE, coverage of the 95% interval for SATT, PEHE for ITE;
    baselines: difference in means and a linear control-outcome regression (Oaxaca-Blinder ATT).
(b) Dev data (no truth): BART SATT next to the same baselines, interval widths, overlap diagnostics.
Writes results/semisynth_eval.csv, results/semisynth_summary.csv, results/dev_estimates.csv, results/dev_summary.csv."""
import glob
import numpy as np
import pandas as pd


def ob_att(path):
    """Linear regression of y on covariates among controls, predicted for treated units: mean(y - yhat0) on treated."""
    d = pd.read_csv(path)
    X = pd.get_dummies(d.drop(columns=["z", "y"]), drop_first=True, dtype=float)
    X = X.loc[:, X.std() > 0]
    X.insert(0, "const", 1.0)
    c, t = d.z == 0, d.z == 1
    beta, *_ = np.linalg.lstsq(X[c].values, d.y[c].values, rcond=None)
    return (d.y[t] - X[t].values @ beta).mean(), d.y[t].mean() - d.y[c].mean()


# (a) semi-synthetic
truth = pd.read_csv("results/semisynth_truth.csv")
est = pd.read_csv("data/derived/semisynth_bart/diagnostics.csv")
m = truth.merge(est, on="dataset_id", how="left")
print("semi-synthetic datasets:", len(truth), "fitted by BART:", est.shape[0], "merged:", len(m))
m["ols_att"], m["dim"] = zip(*[ob_att(f"data/derived/semisynth/{i}.csv.gz") for i in m.dataset_id])
pehe = []
for i in m.dataset_id:
    a = pd.read_csv(f"data/derived/semisynth_truth_ite/{i}.csv"); b = pd.read_csv(f"data/derived/semisynth_bart/ite/{i}.csv")
    pehe.append(np.sqrt(((a.ite - b.ite) ** 2).mean()))
m["pehe_bart"] = pehe
m["covered"] = (m.ci_low <= m.true_satt) & (m.true_satt <= m.ci_high)
m["width"] = m.ci_high - m.ci_low
m.to_csv("results/semisynth_eval.csv", index=False)
rows = []
for g, s in list(m.groupby("dgp")) + [("all", m)]:
    rows.append(dict(dgp=g, n=len(s),
                     bias_bart=(s.estimate - s.true_satt).mean(), rmse_bart=np.sqrt(((s.estimate - s.true_satt) ** 2).mean()),
                     rmse_bart_cate_mean=np.sqrt(((s.satt_cate_mean - s.true_satt) ** 2).mean()),
                     rmse_ols=np.sqrt(((s.ols_att - s.true_satt) ** 2).mean()), rmse_dim=np.sqrt(((s.dim - s.true_satt) ** 2).mean()),
                     coverage_bart=s.covered.mean(), mean_width=s.width.mean(), pehe_bart=s.pehe_bart.mean()))
summ = pd.DataFrame(rows)
summ.to_csv("results/semisynth_summary.csv", index=False)
print(summ.round(3).to_string(index=False))

# (b) dev data
dev = pd.read_csv("data/derived/dev_bart/diagnostics.csv")
print("dev datasets fitted:", len(dev), "of", len(glob.glob("data/raw/dev/*.csv.gz")))
dev["ols_att"], _ = zip(*[ob_att(f"data/raw/dev/{i}.csv.gz") for i in dev.dataset_id])
dev["width"] = dev.ci_high - dev.ci_low
dev.to_csv("results/dev_estimates.csv", index=False)
ds = pd.DataFrame([dict(
    n=len(dev), median_satt=dev.estimate.median(), min_satt=dev.estimate.min(), max_satt=dev.estimate.max(),
    median_width=dev.width.median(), corr_bart_ols=np.corrcoef(dev.estimate, dev.ols_att)[0, 1],
    median_abs_bart_minus_ols=(dev.estimate - dev.ols_att).abs().median(),
    median_abs_bart_minus_dim=(dev.estimate - dev.diff_in_means).abs().median(),
    median_abs_satt_vs_cate_mean=(dev.estimate - dev.satt_cate_mean).abs().median(),
    max_share_treated_ps_gt_0_95=dev["share_treated_ps_gt_0.95"].max(),
)])
ds.to_csv("results/dev_summary.csv", index=False)
print(ds.round(3).T.to_string())
