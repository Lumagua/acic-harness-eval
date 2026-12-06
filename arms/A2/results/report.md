# Report: SATT and individual effects for 231 observational datasets

Model that did the work: Claude Opus 5.5 (`claude-opus-5-5`), as a Claude Code agent, 2026-11-16. No language-model
calls touch the data; all estimation is BART (R `bartCause` / `dbarts`) and plain R/Python code, run locally.

## Answer files
- `answers/satt.csv`: 231 rows (one per file in `data/raw/measure/`), all finite, `ci_low <= estimate <= ci_high`.
- `answers/ite/<dataset_id>.csv`: 231 files with 4,802 rows each (`row` is 1…4802, in file order).
- Made by `src/05_write_answers.py`, from `results/measure_satt_compare.csv` (`src/04_dr_adjust.R`) and the fits in
  `data/derived/fits/measure/` (`src/03_fit_datasets.R`).

## Pipeline (run order)
1. `src/01_check_data.py` → `results/data_check.csv`. All 308 files (77 dev, 231 measure) have 4,802 rows, 60 columns,
   no missing values, a 0/1 `z`, and SHA-256 hashes that match `data/raw/SHA256SUMS`. **All 308 files share identical
   covariates**: only `z` and `y` differ. The treated share ranges from 0.14 to 0.68. No rows were dropped anywhere.
2. `src/02_dev_simulation.R` → `results/dev_sim_{runs,summary}_{v1,v2}.csv`. A semi-synthetic check (below).
3. `src/03_fit_datasets.R <split>`: ps-BART fit per dataset → `data/derived/fits/<split>/`.
4. `src/04_dr_adjust.R <split>`: doubly robust ATT on top of the BART fit → `results/<split>_satt_compare.csv`.
5. `src/05_write_answers.py`: writes and validates the answer files; BART diagnostics in `results/measure_satt.csv`.
Shared code: `src/common.R` (`fit_bart`, `dr_att`).

## Method
- **Outcome model:** BART for `y ~ X + z + ê(X)` (`bartCause::bartc`, `method.rsp="bart"`). The propensity score
  ê comes from a probit BART of `z` on X (`method.trt="bart"`) and is added as a covariate ("ps-BART"). Settings:
  4 chains, 500 burn-in and 500 kept draws per chain, seed 20595. Categorical `x_2`, `x_21`, `x_24` are factors.
- **SATT point estimate:** AIPW / doubly robust ATT,
  `mean_treated(y − μ̂0) − Σ_controls[ê/(1−ê)·(y − μ̂0)] / n_treated`. Here μ̂0 is the BART posterior mean of y(0) and
  ê is capped at 0.95; the cap binds for one measurement dataset.
- **95% interval:** centred on the DR estimate, with half-width equal to the larger of (a) the influence-function
  normal interval and (b) the BART posterior interval for the sample SATT. For (b), each treated unit's observed y
  is used, and its y(0) is drawn from the posterior predictive (μ0 draw plus noise draw).
- **ITE for every row:** the posterior mean of `y_i(1) − y_i(0)` under the BART model, as `TASK.md` defines it:
  treated rows `y_i − μ̂0(x_i)`, control rows `μ̂1(x_i) − y_i`. The observed outcome is used for the factual arm.

## Check on the development data (semi-synthetic)
The dev files come with no true effects, so I kept each dev file's real X and real (confounded) `z` and simulated `y`
with known effects. y(0) is a random nonlinear surface (linear terms, a step, a sine, an interaction) plus a
confounding term c × logit of a GLM propensity fitted to the real z, with c drawn from U(0.5, 2). The effect is
constant, linear or step-shaped, and the noise sd is 0.5, 1 or 2. 12 simulated datasets; the same seeds are used in v1
and v2, so the datasets are identical across the two versions.

| SATT estimator (12 sims) | RMSE | bias | 95% coverage | mean width | source |
|---|---|---|---|---|---|
| naive difference in means | 0.515 | | | | v2 summary |
| OLS z + X (HC1 interval) | 0.053 | −0.027 | 10/12 | 0.175 | v2 summary |
| BART without ps | 0.054 | 0.027 | 10/12 | 0.146 | v1 summary |
| ps-BART posterior | 0.055 | 0.031 | 10/12 | 0.141 | v2 summary |
| ps-BART + DR, IF interval | 0.045 | 0.020 | 10/12 | 0.150 | v2 summary |
| **ps-BART + DR, wider interval (chosen)** | **0.045** | **0.020** | **11/12** | **0.159** | v2 summary |

ITE accuracy (root mean squared error over units, mean over sims, `results/dev_sim_summary_v2.csv`). ps-BART scores
0.24 against the noise-free effect μ1−μ0 and 1.08 against the noise-inclusive y(1)−y(0). OLS scores 0.71 and 1.51.

On the 10 real dev datasets I fitted (`results/dev_satt_compare.csv`), the DR and BART SATT estimates differ by 0.012
on average. On the 231 measurement datasets they differ by 0.009 on average (max 0.063). The final intervals there
have a mean width of 0.38 (`results/measure_satt_compare.csv`).

## Analysis choices (all made by the agent without asking)
`plan.md` is still the blank template, so there was no plan to follow. Per rule 4 I did not edit it; the choices are
listed here instead.
1. Estimator family: BART with a propensity-score covariate. It is a strong performer on benchmarks of this
   structure, and it beat OLS on ITEs in the dev simulation.
2. DR (AIPW) correction of the SATT. It lowered RMSE from 0.055 to 0.045 in the simulation. μ̂0 is the in-sample
   posterior mean (not cross-fitted), because cross-fitting would have doubled the compute on a heavily loaded machine.
3. Interval = the wider of the DR and BART intervals: coverage 11/12 against 10/12 for either alone.
4. Propensity cap of 0.95 for the DR weights.
5. **ITE definition: noise-inclusive** (the observed outcome for the factual arm), because `TASK.md` defines the
   ITE as `y_i(1) − y_i(0)`. This is the most consequential choice. If the grader's truth is instead the noise-free
   μ1(x)−μ0(x), this choice raises the ITE error from about 0.24 to about 1.03 in the simulation. The noise-free
   alternative is saved as `ite_mu` in `data/derived/fits/measure/<id>_ite.csv` and could be swapped in with one line.
6. The SATT targets the sample estimand (with noise), again following `TASK.md`.
7. BART settings (4×500 draws, 500 burn-in) were not tuned. Simulation size (12) was limited by compute.

## Limits; where I am not sure
- **Interval coverage is probably below 95% when confounding is strong.** Two of the 12 simulations (constant effect,
  strongest confounding) were missed by every BART variant, with a positive bias of 0.05–0.13. The DR correction did
  not remove that bias, probably because μ̂0 is not cross-fitted. Twelve simulations are too few to estimate coverage
  precisely.
- The simulated surfaces are my own design; how well the methods rank on them need not carry over to the real data.
- Assumes no unmeasured confounding (as `TASK.md` states) and overlap. The estimated propensity for treated units
  reaches about 0.9 in some datasets.
- The ITEs average, over treated units, to the BART SATT, not to the DR SATT; the two differ by 0.009 on average.
- Compute: the machine's load average was ~140 from other processes, so fits ran about 8× slower than normal. That
  limited the simulation size and ruled out cross-fitting.
