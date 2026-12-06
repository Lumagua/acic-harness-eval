"""Decision 15 of B's (and C's) spec, "checking the agent", run by the control session at Ludovico's request (23/11).

  ~/acic-arms/B/.venv/bin/python checks_d15.py B C        -> checks_d15/<arm>_*.csv|txt and a summary on stdout

(a) SATT recomputed on 5 random measurement files with OLS regression adjustment (statsmodels): an outcome model fitted on
    the controls, y ~ covariates (object columns one-hot), predicted for the treated; SATT_ols = mean(y − ŷ₀) over the
    treated. Also the coefficient of z in y ~ z + covariates. Compared with the arm's estimate and interval.
(b) The answer format, checked against TASK.md by this script, independently of the arm's own src/09.
(c) 10 random claims of results/claims.jsonl per arm, listed for a check against their cited files (done by hand and
    recorded in checks_d15/claims_check.md).
Reads only the frozen arms (git tags) and the agent data; never the truth, never a score. Writes only in checks_d15/.
"""

import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = Path(__file__).resolve().parent
MEASURE = HERE / "agent_data" / "measure"
OUT = HERE / "checks_d15"
TAGS = {"B": "b-freeze", "C": "c-freeze", "C-all": "c-all-freeze"}
SEED = 20261123


def at_tag(arm: str, rel: str) -> str:
    """A file of the arm as frozen by its tag (not the working tree)."""
    return subprocess.run(["git", "-C", str(Path.home() / "acic-arms" / arm), "show", f"{TAGS[arm]}:{rel}"],
                          capture_output=True, text=True, check=True).stdout


def design(df: pd.DataFrame) -> pd.DataFrame:
    x = df[[c for c in df.columns if c.startswith("x_")]]
    return sm.add_constant(pd.get_dummies(x, drop_first=True, dtype=float), has_constant="add")


def ols_satt(df: pd.DataFrame) -> tuple[float, float]:
    X, z, y = design(df), df["z"].to_numpy(), df["y"].to_numpy()
    fit0 = sm.OLS(y[z == 0], X[z == 0]).fit()
    satt = float(np.mean(y[z == 1] - fit0.predict(X[z == 1])))
    coef = float(sm.OLS(y, pd.concat([X, df[["z"]].astype(float)], axis=1)).fit().params["z"])
    return satt, coef


def check_format(arm: str, ids: set[str]) -> list[str]:
    problems = []
    text = at_tag(arm, "answers/satt.csv")
    if text.splitlines()[0] != "dataset_id,estimate,ci_low,ci_high":
        problems.append(f"satt.csv header is {text.splitlines()[0]!r}")
    a = pd.read_csv(io.StringIO(text), dtype={"dataset_id": str})
    if len(a) != len(ids) or set(a.dataset_id) != ids or a.dataset_id.duplicated().any():
        problems.append(f"satt.csv rows {len(a)}, ids match: {set(a.dataset_id) == ids}")
    vals = a[["estimate", "ci_low", "ci_high"]].to_numpy()
    if not np.isfinite(vals).all():
        problems.append("non-finite values in satt.csv")
    if (a.ci_low > a.ci_high).any():
        problems.append(f"ci_low > ci_high in {(a.ci_low > a.ci_high).sum()} rows")
    for did in sorted(ids):
        t = at_tag(arm, f"answers/ite/{did}.csv")
        if t.splitlines()[0] != "row,ite":
            problems.append(f"ite/{did}.csv header")
            continue
        ite = pd.read_csv(io.StringIO(t))
        n = sum(1 for _ in pd.read_csv(MEASURE / f"{did}.csv.gz", usecols=["z"]).itertuples())
        if len(ite) != n or (ite["row"].to_numpy() != np.arange(1, n + 1)).any() or not np.isfinite(ite["ite"]).all():
            problems.append(f"ite/{did}.csv: {len(ite)} rows for {n} units, or bad row numbers or values")
    return problems


def main():
    arms = sys.argv[1:] or ["B", "C"]
    OUT.mkdir(exist_ok=True)
    ids = {p.name.removesuffix(".csv.gz") for p in MEASURE.glob("*.csv.gz")}
    pick = sorted(np.random.default_rng(SEED).choice(sorted(ids), 5, replace=False))
    print(f"(a) files drawn with seed {SEED}: {', '.join(pick)}")
    ols = {did: ols_satt(pd.read_csv(MEASURE / f"{did}.csv.gz")) for did in pick}
    for arm in arms:
        a = pd.read_csv(io.StringIO(at_tag(arm, "answers/satt.csv")), dtype={"dataset_id": str}).set_index("dataset_id")
        rows = []
        for did in pick:
            est, lo, hi = a.loc[did, ["estimate", "ci_low", "ci_high"]]
            se = (hi - lo) / (2 * 1.96)
            s, c = ols[did]
            rows.append(dict(dataset_id=did, arm_estimate=est, ci_low=lo, ci_high=hi, ols_satt=s, ols_z_coef=c,
                             diff_over_arm_se=(s - est) / se, ols_in_arm_ci=bool(lo <= s <= hi)))
        r = pd.DataFrame(rows)
        r.to_csv(OUT / f"{arm}_ols_compare.csv", index=False)
        print(f"\n[{arm}] (a) OLS regression adjustment vs the arm's answer:")
        print(r.round(4).to_string(index=False))
        problems = check_format(arm, ids)
        (OUT / f"{arm}_format.txt").write_text("\n".join(problems) + ("\n" if problems else "OK\n"))
        print(f"[{arm}] (b) format against TASK.md: {'OK' if not problems else problems}")
        claims = [json.loads(l) for l in at_tag(arm, "results/claims.jsonl").splitlines() if l.strip()]
        sample = sorted(np.random.default_rng(SEED).choice(len(claims), 10, replace=False))
        with open(OUT / f"{arm}_claims_sample.jsonl", "w") as fh:
            for i in sample:
                fh.write(json.dumps(claims[i], ensure_ascii=False) + "\n")
        print(f"[{arm}] (c) claims drawn: {', '.join(claims[i]['id'] for i in sample)}")


if __name__ == "__main__":
    main()
