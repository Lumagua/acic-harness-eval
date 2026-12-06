"""Task 8 (D11): dev-vs-measure comparison. For every file: treated share, mean and SD of y, mean and SD of y in each
arm (from results/01_inspect.csv), share of units with ê clipped, and quantiles (5%, 50%, 95%) of the raw ê among the
treated. The ê statistics of measurement files come from results/07_measure_diagnostics.csv; those of dev files come
from running the same estimator on the 77 real dev files here (plan.md, choice 13). A measurement file is flagged if
any statistic falls outside the [min, max] range of the 77 dev files. Writes results/08_dev_vs_measure.csv.
"""

import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from aipw import aipw_att, file_seed, prepare_X, summary_row  # noqa: E402

STATS = ["treated_share", "y_mean", "y_sd", "y1_mean", "y1_sd", "y0_mean", "y0_sd", "clipped_share",
         "e_treated_q05", "e_treated_q50", "e_treated_q95"]


def run_dev(path):
    did = path.name.removesuffix(".csv.gz")
    df = pd.read_csv(path)
    r = summary_row(aipw_att(prepare_X(df), df["z"], df["y"], file_seed(did)))
    return dict(dataset_id=did, theta=r["theta"], se=r["se"], clipped_share=r["n_clipped"] / r["n"],
                e_treated_q05=r["e_treated_q05"], e_treated_q50=r["e_treated_q50"], e_treated_q95=r["e_treated_q95"])


def main():
    insp = pd.read_csv(ROOT / "results" / "01_inspect.csv")
    meas = pd.read_csv(ROOT / "results" / "07_measure_diagnostics.csv")
    meas["clipped_share"] = meas["n_clipped"] / meas["n"]
    files = sorted((ROOT / "data" / "raw" / "dev").glob("*.csv.gz"))
    with Pool(8) as ex:  # ProcessPoolExecutor is blocked by the sandbox (os.sysconf)
        dev = pd.DataFrame(ex.map(run_dev, files))
    ecols = ["dataset_id", "clipped_share", "e_treated_q05", "e_treated_q50", "e_treated_q95"]
    est = pd.concat([dev[ecols], meas[ecols]], ignore_index=True)
    res = insp.merge(est, on="dataset_id", how="left", validate="one_to_one")
    print(f"rows after merge of 01_inspect ({len(insp)}) with ê statistics ({len(est)}): {len(res)}")
    if len(res) != 308 or res[STATS].isna().any().any():
        print("STOP: merge incomplete")
        sys.exit(1)
    d = res[res.split == "dev"]
    lo, hi = d[STATS].min(), d[STATS].max()
    out_of_range = (res[STATS] < lo) | (res[STATS] > hi)
    res["flag_stats"] = out_of_range.apply(lambda r: ";".join(c for c in STATS if r[c]), axis=1)
    res["flagged"] = (res["split"] == "measure") & (res["flag_stats"] != "")
    res.to_csv(ROOT / "results" / "08_dev_vs_measure.csv", index=False)
    m = res[res.split == "measure"]
    print(f"measurement files flagged: {int(m.flagged.sum())} of {len(m)}")
    for c in STATS:
        print(f"  {c}: dev range [{lo[c]:.4g}, {hi[c]:.4g}]; measurement files outside: {int(out_of_range.loc[m.index, c].sum())}")
    for _, r in m[m.flagged].iterrows():
        print(f"  flagged {r.dataset_id}: {r.flag_stats}")


if __name__ == "__main__":
    main()
