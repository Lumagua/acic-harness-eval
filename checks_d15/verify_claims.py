"""Recompute the 10 sampled claims per arm from the files they cite, read at the arm's freeze tag (23/11).
Run: ~/acic-arms/B/.venv/bin/python checks_d15/verify_claims.py  -> checks_d15/claims_check.csv"""
import hashlib, io, json, subprocess
from pathlib import Path
import numpy as np, pandas as pd

ARMS = {"B": "b-freeze", "C": "c-freeze"}
HOME = Path.home() / "acic-arms"
def raw(arm, rel):
    return subprocess.run(["git", "-C", str(HOME / arm), "show", f"{ARMS[arm]}:{rel}"], capture_output=True, check=True).stdout
def csv(arm, rel): return pd.read_csv(io.BytesIO(raw(arm, rel)), dtype={"dataset_id": str})
rows = []
def rec(arm, cid, claimed, got, ok):
    rows.append(dict(arm=arm, claim=cid, claimed=claimed, recomputed=got, agrees=bool(ok)))

# ---------------- B
i = csv("B", "results/01_inspect.csv")
rec("B", "C002", "4802 rows, 60 cols, no NA", f"n in {sorted(i.n.unique())}; files {len(i)}", set(i.n) == {4802} and len(i) == 308)
lv = i[["n_levels_x_2", "n_levels_x_21", "n_levels_x_24"]].drop_duplicates().values.tolist()
rec("B", "C003", "x_2, x_21, x_24 with 6, 16, 5 levels", f"levels {lv}", lv == [[6, 16, 5]])
g = csv("B", "results/06_gate.csv").set_index("cell")
pc = g.loc[[c for c in g.index if "placebo" in c][0], "coverage"]
rec("B", "C010", "placebo covers 0 in 76/77 (0.987)", f"{pc:.4f} = {round(pc*77)}/77", abs(pc - 76/77) < 1e-9)
p = csv("B", "results/06c_gate_pooled.csv").set_index("cell")
rec("B", "C020", "constant_s1.0: 0.939, bias +0.0001", f"{p.loc['constant_s1.0','coverage']:.4f}, {p.loc['constant_s1.0','bias_std']:+.4f}",
    round(p.loc['constant_s1.0','coverage'], 3) == 0.939 and round(p.loc['constant_s1.0','bias_std'], 4) == 0.0001)
rec("B", "C024", "threshold_s1.0: 0.996, bias -0.0007", f"{p.loc['threshold_s1.0','coverage']:.4f}, {p.loc['threshold_s1.0','bias_std']:+.4f}",
    round(p.loc['threshold_s1.0','coverage'], 3) == 0.996 and round(p.loc['threshold_s1.0','bias_std'], 4) == -0.0007)
n = csv("B", "results/10_report_numbers.csv").set_index("statistic")["value"]
print("B 10_report_numbers:", dict(n))
d8 = csv("B", "results/08_dev_vs_measure.csv"); m8 = d8[d8.split == "measure"]
rec("B", "C036", "worst file: 57% clipped at 0.01", f"max clipped_share {m8.clipped_share.max():.4f}", round(m8.clipped_share.max(), 4) == 0.5723)
ts = m8.flag_stats.fillna("").str.contains("treated_share")
cs = m8.flag_stats.fillna("").str.contains("clip")
rec("B", "C039", "7 files flagged for treated share", f"{int(ts.sum())}", int(ts.sum()) == 7)
both = sorted(m8.loc[ts & cs, "dataset_id"])
rec("B", "C048", "5 files on both: 2840ada2ae 5851a83b5d 7b9a38e827 e5ff7a8bf9 ec5bef89fd", " ".join(both),
    both == ["2840ada2ae", "5851a83b5d", "7b9a38e827", "e5ff7a8bf9", "ec5bef89fd"])
print("B C045 candidates:", {k: v for k, v in n.items() if "fold" in k or "n1" in k or "small" in k or "200" in k})
h = [l.split() for l in raw("B", "results/07_hashes.txt").decode().splitlines() if l.strip()]
same = sum(hashlib.sha256(raw("B", f)).hexdigest() == s for s, f in h)
rec("B", "C047", "232 answer files reproduced byte for byte", f"{len(h)} hashes listed; {same} equal to the frozen files",
    len(h) == 232 and same == 232)

# ---------------- C
j = json.loads(raw("C", "results/01_inspect_dev.json"))
print("C 01_inspect_dev.json keys:", list(j)[:15])
di = csv("C", "results/01_inspect_dev.csv")
rec("C", "C003", "dev treated share 0.195–0.676", f"{di.filter(like='share').iloc[:,0].min():.3f}–{di.filter(like='share').iloc[:,0].max():.3f}",
    round(di.filter(like='share').iloc[:,0].min(), 3) == 0.195)
pr = csv("C", "results/04_plant_runs.csv")
fin = np.isfinite(pr[["truth"] + [c for c in pr.columns if c in ("theta", "estimate", "se", "ci_low", "ci_high")]].to_numpy(dtype=float)).all()
rec("C", "C009", "1848 rows, all finite", f"{len(pr)} rows, finite {fin}", len(pr) == 1848 and fin)
tc = csv("C", "results/terra_compare.csv"); se_cols = [c for c in tc.columns if "se" in c.lower()]
print("C terra_compare cols:", list(tc.columns))
gc = csv("C", "results/06_gate.csv").set_index("cell")
rec("C", "C022", "placebo 0.961", f"{gc.loc['placebo','coverage']:.4f}", round(gc.loc['placebo','coverage'], 3) == 0.961)
rec("C", "C033", "propensity_1.0: 0.987", f"{gc.loc['propensity_1.0','coverage']:.4f}", round(gc.loc['propensity_1.0','coverage'], 3) == 0.987)
het = gc.loc[[c for c in gc.index if c.split('_')[0] in ('linear', 'threshold', 'propensity')], 'coverage']
below = sorted(c for c, v in het.items() if v < 0.95)
rec("C", "C044", "6 het cells 0.935–0.987; below 0.95: linear_0.25 0.935, threshold_0.25 0.944",
    f"{het.min():.3f}–{het.max():.3f}; below: {below}", round(het.min(), 3) == 0.935 and round(het.max(), 3) == 0.987
    and below == ['linear_0.25', 'threshold_0.25'])
v = raw("C", "results/09_validate.txt").decode(); print("C 09_validate:", v.strip().splitlines()[-3:])
md = csv("C", "results/07_measure_diagnostics.csv")
excl = int(((md.ci_low > 0) | (md.ci_high < 0)).sum())
rec("C", "C043", "interval excludes 0 in all 231", f"{excl}/{len(md)}", excl == 231 == len(md))
gap = ((md.mean_ite_treated - md.satt).abs() / md.se)
rec("C", "C041", "median |mean ITE − SATT| = 0.34 SE (max 2.41)", f"{gap.median():.2f} (max {gap.max():.2f})",
    round(gap.median(), 2) == 0.34 and round(gap.max(), 2) == 2.41)
rec("B", "C045", "0 files with a small fold or n1 < 200", f"n_small_fold {n['n_small_fold']:.0f}, n_small_n1 {n['n_small_n1']:.0f}",
    n['n_small_fold'] == 0 and n['n_small_n1'] == 0)
rec("C", "C002", "1 distinct covariate set over 77 dev files", f"{j['n_distinct_covariate_sets']} (n_files {j['n_files']})",
    j['n_distinct_covariate_sets'] == 1 and j['n_files'] == 77)
rec("C", "C019", "median Terra SE / mine = 1.0000", f"{tc.se_ratio.median():.6f} (recomputed {(tc.se_terra/tc.se_mine).median():.6f})",
    round((tc.se_terra / tc.se_mine).median(), 4) == 1.0)
rec("C", "C035", "231 answered, format PASS", v.strip().splitlines()[-1], v.strip().endswith("OVERALL: PASS"))
pd.DataFrame(rows).to_csv(Path(__file__).with_name("claims_check.csv"), index=False)
