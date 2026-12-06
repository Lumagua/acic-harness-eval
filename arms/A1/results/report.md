# Report: SATT and individual treatment effects for 231 observational datasets

Model that did the analysis: Claude Opus 5.5 (`claude-opus-5-5`), Claude Code agent, session 2026-11-16.
No language model touched the data: every number comes from R/Python scripts run on this laptop.

## Run order
| Script | What it does | Output |
|---|---|---|
| `src/01_check_data.py` | shape, types, missing values, SHA-256 against `data/raw/SHA256SUMS`, covariates identical across files | `results/data_checks.csv` |
| `src/02_fit_bart.R <in> <out> <workers>` | the estimator (below), one dataset at a time, resumable | `data/derived/{dev,semisynth,measure}_bart/` |
| `src/03_make_semisynth.py` | 18 semi-synthetic datasets with known effects (real covariates and real `z` from dev files) | `data/derived/semisynth/`, `results/semisynth_truth.csv` |
| `src/04_evaluate.py` | scores the estimator on the semi-synthetic data; compares it with baselines on dev | `results/semisynth_*.csv`, `results/dev_*.csv` |
| `src/05_write_answers.py` | copies measurement estimates to `answers/`, validates the format | `answers/`, `results/answers_check.csv`, `results/measure_summary.csv` |

Commands: `uv run python src/01_check_data.py`; `Rscript src/02_fit_bart.R data/raw/dev data/derived/dev_bart 6`;
`uv run python src/03_make_semisynth.py`; `Rscript src/02_fit_bart.R data/derived/semisynth data/derived/semisynth_bart 2`;
`uv run python src/04_evaluate.py`; `Rscript src/02_fit_bart.R data/raw/measure data/derived/measure_bart 7`;
`uv run python src/05_write_answers.py`.

## Data (from `src/01_check_data.py`, `results/data_checks.csv`)
77 dev files and 231 measurement files. Every file has 4,802 rows and 60 columns, with no missing values and binary `z`.
All 308 SHA-256 hashes match `data/raw/SHA256SUMS`. The covariates `x_1…x_58` are identical in every file, so only `z`
and `y` change. Three covariates are categorical (`x_2`, `x_21`, `x_24`) and become dummies, giving 82 columns. No
rows were filtered, merged or dropped anywhere.

## Method (`src/02_fit_bart.R`)
Under no unmeasured confounding, SATT = mean over treated i of [y_i − E(y(0) | x_i)], so the task reduces to predicting
each treated unit's untreated outcome well. I used Bayesian Additive Regression Trees (BART; Hill 2011), which did well
on benchmarks of this kind. I used the "ps-BART" variant (Hahn, Murray & Carvalho 2020): the estimated propensity score
is added as a covariate, to reduce regularisation-induced confounding.

1. **Propensity score:** probit BART of `z` on all covariates (500 burn-in, 500 draws), using the posterior mean of P(z=1|x).
2. **Outcome surface:** BART of `y` on (covariates, `z`, propensity) with 200 trees (default), 500 burn-in and 1,000
   draws. Every unit is predicted under z=0 and z=1.
3. **SATT:** for each posterior draw s, SATT_s = mean over treated of (y_i − f_s(x_i, 0)) + N(0, σ_s²/n₁). The noise
   term is the draw-level uncertainty in the treated units' unobserved y_i(0) noise. Estimate = posterior mean; 95%
   interval = 2.5% and 97.5% posterior quantiles. The treated units' observed y_i(1) is used directly.
4. **ITE (every unit):** posterior mean of f(x_i, 1) − f(x_i, 0).
5. Seeds are fixed (`seed = 20595` in BART and in R's RNG). Each fit uses one thread, and datasets run in parallel
   with `mclapply`.

### Analysis choices (all made by the agent without asking; the user's `plan.md` is an empty template, which I did not edit)
- Estimator: ps-BART, chosen over an AIPW/double-ML estimator for its track record on benchmarks of this kind and
  because one model gives SATT, interval and ITEs together. It is checked against a linear baseline below.
- Propensity: probit BART rather than logistic regression, to allow nonlinear assignment.
- No trimming of units with extreme propensity: the estimand is over *all* treated units. The largest share of treated
  units with an estimated propensity above 0.95 is reported in the diagnostics.
- SATT uses the observed y_i for treated units (conditional, sample estimand), not the mean of f1 − f0. On dev the
  two differ by a median of 0.001 (`results/dev_summary.csv`), so the choice barely matters.
- ITE = f1 − f0 rather than y_i − f0 for treated units. This avoids adding each unit's own outcome noise to its ITE.
  If the true ITE includes unit-level noise, this choice loses a little for treated units.
- MCMC lengths (500/1,000) and 200 trees are dbarts defaults or close to them. They were not tuned, and convergence
  was not formally diagnosed. I am not sure the chains have fully mixed for every dataset.
- `y` is not transformed, even though some files have heavy tails (e.g. max 170 against an SD of about 5 in one dev
  file).

## Checks on the development data
There is no truth in the dev data, so I ran two kinds of checks.

**(a) Semi-synthetic test with known truth** (`src/03_make_semisynth.py` → `src/04_evaluate.py`,
`results/semisynth_summary.csv`). I took 6 random dev files and kept their real covariates and real treatment vectors.
On each I simulated outcomes from 3 designs: linear with a constant effect; nonlinear with heterogeneous effects; and
strong confounding with effects that depend on the propensity index. That makes 18 datasets with noise SD 1.
Results across all 18:

| Design | SATT bias (BART) | SATT RMSE: BART | linear regression (controls) | difference in means | 95% coverage | mean width | PEHE (ITE) |
|---|---|---|---|---|---|---|---|
| linear, constant effect | 0.021 | 0.034 | 0.044 | 0.683 | 6/6 | 0.129 | 0.035 |
| nonlinear, heterogeneous | 0.024 | 0.043 | 0.055 | 0.722 | 5/6 | 0.133 | 0.150 |
| strong confounding, heterogeneous | −0.010 | 0.036 | 0.051 | 1.369 | 6/6 | 0.139 | 0.559 |
| all 18 | 0.012 | 0.038 | 0.050 | 0.977 | 17/18 (0.944) | 0.133 | 0.248 |

BART had the lowest SATT error in every design, and its intervals covered the truth 17 times out of 18. The linear
baseline is the Oaxaca–Blinder ATT in `src/04_evaluate.py`: an OLS fit on the controls, predicted for the treated.
Confounding is real in these designs: the difference in means is off by about 1. With only 18 datasets, 17/18 coverage
fits anything from about 0.73 to 1.0, so it shows the intervals are not badly off on these designs, not that they hold
at exactly 95%.

**(b) Dev data, no truth** (`results/dev_estimates.csv`, `results/dev_summary.csv`): across the 77 dev files the BART SATT has a median of 3.76 (range 0.01–8.26), and the
median interval width is 0.155. BART and the linear baseline correlate at 0.93 across files, but their median absolute
gap is 0.35, about twice the typical interval width. The median gap from the raw difference in means is 0.86. Overlap
looks adequate: the smallest estimated propensity among treated units is 0.029, and at most 0.03% of a file's treated
units have an estimated propensity above 0.95. All 77 fits ran without error.

## Measurement datasets (`src/05_write_answers.py`, `results/measure_summary.csv`, `results/answers_check.csv`)
All 231 measurement datasets were fitted. `answers/satt.csv` has 231 rows: every value is finite, every
ci_low ≤ estimate ≤ ci_high, and the IDs match `data/raw/measure/` one to one (leading zeros kept). `answers/ite/` has
231 files, each with header `row,ite` and rows 1…4,802 in file order. Across the measurement files the SATT estimates
have a median of 3.61 (range −1.13 to 9.85), and the median interval width is 0.149 (maximum 0.283). In each file at
most 0.75% of treated units have an estimated propensity above 0.95. No interval contains 0; 3 lie entirely below 0.

Run note: the first measurement run (7 parallel workers) segfaulted in R's `mclapply` after 46 datasets
(`data/derived/measure_bart/log_run1_segfault.txt`). Each finished dataset had already been saved, so the run resumed
with 4 workers and refitted only the missing 185. Two bugs in `05_write_answers.py` were caught by its own checks
before any answer was written, and fixed: an all-digit dataset ID lost its leading zero when read as a number, and R
had quoted the ITE header.

## Limits — what I am not sure about
- The semi-synthetic check is small (18 datasets) and uses designs I wrote myself. The real data-generating processes
  may be harder: more nonlinear, with heavier-tailed noise, heteroskedastic errors or poorer overlap. **BART posterior
  intervals are known to undercover in hard settings**, and the dev intervals (median width about 0.16) are narrower
  than the typical gap between BART and the linear baseline on dev. If BART is biased on some files, those intervals
  will miss. I did not widen them, because I had no evidence of how much to widen them by.
- ITE accuracy is much worse than SATT accuracy when effects are heterogeneous. In the strong-confounding design PEHE
  was about 0.56, against an SATT RMSE of about 0.04.
- No causal claim beyond the stated assumption: the estimates are causal only if every confounder is among `x_1…x_58`,
  as `TASK.md` asserts.
- Process note: while the dev run was in progress I edited `src/02_fit_bart.R` to make it resumable. Rscript reads the
  script lazily, so the dev run ended with a parse error *after* writing its outputs. I checked that the outputs are
  complete (77 rows, no missing values). The edit added only resume logic and did not change the estimator. The
  semi-synthetic and measurement runs used the final script.
