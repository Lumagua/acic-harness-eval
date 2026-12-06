"""Copy the BART estimates for the measurement datasets into answers/ in the format TASK.md requires, and validate:
one satt row per dataset in data/raw/measure/, finite values, ci_low <= estimate <= ci_high, one ITE file per dataset
with header row,ite and rows 1..n in file order. Writes results/answers_check.csv and results/measure_summary.csv."""
import glob, os
import numpy as np
import pandas as pd

src = "data/derived/measure_bart"
ids = sorted(os.path.basename(f).replace(".csv.gz", "") for f in glob.glob("data/raw/measure/*.csv.gz"))
rows = pd.concat([pd.read_csv(f"{src}/rows/{i}.csv", dtype={"dataset_id": str}) for i in ids if os.path.exists(f"{src}/rows/{i}.csv")])
print(f"measurement datasets: {len(ids)}; fitted: {len(rows)}; missing: {sorted(set(ids) - set(rows.dataset_id))}")
satt = rows[["dataset_id", "estimate", "ci_low", "ci_high"]].set_index("dataset_id").loc[ids].reset_index()
os.makedirs("answers/ite", exist_ok=True)
satt.to_csv("answers/satt.csv", index=False)
checks = []
for i in ids:
    n = len(pd.read_csv(f"data/raw/measure/{i}.csv.gz"))
    ite = pd.read_csv(f"{src}/ite/{i}.csv")
    ok = list(ite.columns) == ["row", "ite"] and len(ite) == n and (ite.row.values == np.arange(1, n + 1)).all() \
        and np.isfinite(ite.ite).all()
    ite[["row", "ite"]].to_csv(f"answers/ite/{i}.csv", index=False, float_format="%.10g")  # unquoted header row,ite
    s = satt.set_index("dataset_id").loc[i]
    checks.append(dict(dataset_id=i, n=n, ite_ok=ok, satt_finite=bool(np.isfinite(s.values).all()),
                       ci_ordered=bool(s.ci_low <= s.estimate <= s.ci_high)))
c = pd.DataFrame(checks)
c.to_csv("results/answers_check.csv", index=False)
print("all ITE files ok:", c.ite_ok.all(), "| all SATT finite:", c.satt_finite.all(), "| all CIs ordered:", c.ci_ordered.all())
r = rows.assign(width=rows.ci_high - rows.ci_low)
summ = pd.DataFrame([dict(n=len(r), median_satt=r.estimate.median(), min_satt=r.estimate.min(), max_satt=r.estimate.max(),
                          median_width=r.width.median(), max_width=r.width.max(),
                          max_share_treated_ps_gt_0_95=r["share_treated_ps_gt_0.95"].max())])
summ.to_csv("results/measure_summary.csv", index=False)
print(summ.round(3).T.to_string())
assert len(c) == len(ids) and c.ite_ok.all() and c.satt_finite.all() and c.ci_ordered.all(), "answer files invalid"
