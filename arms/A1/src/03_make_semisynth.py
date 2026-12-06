"""Semi-synthetic check data: real covariates and real treatment assignments from dev files, simulated outcomes
with known effects. Writes data/derived/semisynth/*.csv.gz and results/semisynth_truth.csv (true SATT) and
data/derived/semisynth_truth_ite/<id>.csv (true ITE)."""
import glob, os
import numpy as np
import pandas as pd
import statsmodels.api as sm

rng = np.random.default_rng(20595)
out = "data/derived/semisynth"; os.makedirs(out, exist_ok=True); os.makedirs("data/derived/semisynth_truth_ite", exist_ok=True)
dev = sorted(glob.glob("data/raw/dev/*.csv.gz"))
pick = [dev[i] for i in rng.choice(len(dev), 6, replace=False)]   # 6 dev files give real z vectors
X = pd.read_csv(dev[0]).drop(columns=["z", "y"])
num = X.select_dtypes("number")
num = num.loc[:, num.std() > 0]
S = ((num - num.mean()) / num.std()).clip(-4, 4)
print("numeric covariates used:", S.shape[1])
truth = []
for f in pick:
    d = pd.read_csv(f)
    z = d.z.values
    # index that drives treatment in this file: logistic regression of the real z on covariates (ridge-like via clipping)
    lp = sm.Logit(z, sm.add_constant(S.values)).fit_regularized(alpha=1.0, disp=0).predict(sm.add_constant(S.values))
    lp = np.log(lp / (1 - lp)); lp = (lp - lp.mean()) / lp.std()
    cols = rng.choice(S.columns, 6, replace=False); a, b, c, e, g, h = (S[k].values for k in cols)
    dgps = {
        "lin_const": (1.5 * lp + a - 0.5 * b, np.full(len(z), 2.0)),
        "nonlin_het": (1.5 * lp + np.sin(2 * a) + (b > 0) * c + 0.5 * e ** 2, 1 + (g > 0) + 0.5 * h),
        "strongconf_het": (3 * lp + 2 * (a > 0.5) - abs(b), 2 + 1.5 * np.tanh(lp) + (e > 0) * g),
    }
    for name, (mu0, tau) in dgps.items():
        y = mu0 + z * tau + rng.normal(0, 1.0, len(z))
        sid = f"{name}__{os.path.basename(f)[:10]}"
        dd = X.copy(); dd["z"] = z; dd["y"] = y
        dd.to_csv(f"{out}/{sid}.csv.gz", index=False)
        pd.DataFrame({"row": np.arange(1, len(z) + 1), "ite": tau}).to_csv(f"data/derived/semisynth_truth_ite/{sid}.csv", index=False)
        truth.append(dict(dataset_id=sid, dgp=name, true_satt=tau[z == 1].mean(), share_treated=z.mean()))
pd.DataFrame(truth).to_csv("results/semisynth_truth.csv", index=False)
print(f"wrote {len(truth)} semi-synthetic datasets (6 dev treatment vectors x 3 outcome designs)")
