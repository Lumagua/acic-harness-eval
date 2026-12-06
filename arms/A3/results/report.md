# Report: SATT, intervals and individual effects for the measurement datasets

Model that did the work: Claude Opus 5.5 (`claude-opus-5-5`), Claude Code agent, session 2026-11-16.
No language model touched the data: every estimate comes from the scripts below (BART in R, gradient boosting in
Python). All seeds are fixed (20595).

## What was asked
For each of the 231 files in `data/raw/measure/`: the sample average treatment effect on the treated (SATT), a 95%
interval for it, and an individual effect for every row (`TASK.md`). Assumption given: no unmeasured confounding.

## The data (`src/01_prepare.py` → `results/dataset_summary.csv`)
- 77 dev + 231 measurement files, each 4,802 rows × 60 columns; no missing values; `z` is binary.
- **All 308 files share exactly the same covariate matrix**; only `z` and `y` differ. Three covariates are categorical
  (`x_2`, `x_21`, `x_24`). Treated share by file ranges 0.14–0.68.

## Method chosen: BART with a propensity score (bartCause), interval widened by an influence-function SE
`src/03_fit_bart.R`, assembled by `src/06_write_answers.py`.
1. Fit `bartCause::bartc` (R 1.0.10, dbarts 0.9.34): response BART of `y` on `z` and all 58 covariates, plus a BART
   propensity score as an extra covariate (`method.trt = "bart"`); 4 chains × 500 posterior draws after 500 burn-in.
2. **SATT**: for each posterior draw, mean over the treated of `y_i − μ0(x_i) − e_i`, with `e_i ~ N(0, σ)` of that
   draw (observed outcome for `y(1)`, posterior predictive draw for `y(0)`). Estimate = posterior mean. This matches
   bartCause's own sample-ATT summary (checked on one dev file in `scratch/bart_extract.R`: same estimate and sd to the third decimal).
3. **Interval**: estimate ± 1.96 × max(posterior sd, influence-function SE of the AIPW-ATT estimator built from the
   same fit's μ0 and propensity). Reason below.
4. **Individual effects**: posterior mean of `μ1(x_i) − μ0(x_i)` for every row (a conditional effect; the unit-level
   noise in `y_i(1) − y_i(0)` cannot be predicted).

## How it was checked on the dev data (`src/02_simulate.py`, `src/04_fit_aipw.py`, `src/05_evaluate_dev.py`)
The dev files have no true effects, so I built 30 semi-synthetic datasets from 15 randomly chosen dev files. Each keeps
the real covariates and the real treatment assignment `z` (so the confounding pattern is the real one) and gets a
simulated outcome with known potential outcomes:
- *fitted* family: μ0, μ1 = gradient-boosting fits of the real `y` in each arm of that dev file, normal noise;
- *random* family: a random sparse nonlinear μ0 plus a confounding term proportional to a smooth (logistic)
  propensity score, heterogeneous τ(x), noise sd 1.

Scores (`results/dev_scores.csv`): see the table in "Results on the dev check".

### A mistake I made in the check, and fixed
The first version of the *random* family used an in-sample boosted-classifier propensity as the confounding term.
That classifier partly memorized `z`, so the confounder was a function of X that no outcome model could learn, and
two very different methods (BART and AIPW) missed the truth by similar large amounts, far outside their intervals
(those first-version outputs were overwritten and are not kept, so I give no numbers). I replaced it with a
logistic-regression propensity (a smooth function of X); the *fitted* family was unchanged up to floating-point
rounding (checked in `scratch/`). Only results from the corrected simulation are reported.

## Analysis choices (all made by the agent without asking)
`plan.md` is an unfilled template; I did not edit it (CLAUDE.md rule 4) and record the choices here instead.
1. Method family: BART (strong in published benchmarks on this kind of data; handles nonlinearity and heterogeneity
   without tuning), compared against cross-fitted AIPW with gradient boosting. A plain BART without the propensity
   score was started but dropped to save compute time; it is not evaluated.
2. Semi-synthetic check design (two outcome families, 15 dev sources, noise levels) — my own; a different design
   could rank methods differently.
3. Interval rule chosen *after* seeing the dev check: BART's posterior interval covered 0.867 of the 30 datasets, too narrow;
   widening to max(posterior sd, IF SE) gave 0.967 coverage. This choice was tuned on the same 30 datasets it is scored
   on, so the coverage figure is optimistic.
4. Propensity clipped to [0.01, 0.99] in the IF SE and the DR estimate.
5. Individual effects are conditional means μ1 − μ0, not draws including noise.
6. All 4,802 rows used in every file; no filters, merges or drops.

## Results on the dev check
From `results/dev_scores.csv` (made by `src/05_evaluate_dev.py`). Truth = sample SATT of the simulated potential
outcomes. AIPW was stopped after 25 of 30 datasets to free CPU for the measurement fits.

| method | n | bias | RMSE | coverage of 95% CI | mean CI width | PEHE (ITE) | s / dataset |
|---|---|---|---|---|---|---|---|
| AIPW, cross-fitted gradient boosting | 25 | −0.018 | 0.061 | 0.960 | 0.318 | 1.086 | 283 |
| BART-ps, posterior interval | 30 | −0.026 | 0.064 | 0.867 | 0.171 | 0.880 | 149 |
| BART-ps, DR estimate ± 1.96·IF SE | 30 | −0.029 | 0.067 | 0.967 | 0.267 | 0.880 | 149 |
| **BART-ps, widened interval (chosen)** | 30 | −0.026 | 0.064 | 0.967 | 0.269 | 0.880 | 149 |

By family, the chosen method has RMSE 0.083 and coverage 0.933 on *fitted*, and RMSE 0.036 and coverage 1.000 on
*random*. Why this choice: its SATT accuracy is about the same as AIPW's, its individual effects are better (PEHE 0.88
vs 1.09; 0.21 vs 0.65 on *random*), and it costs half the computing time. The plain posterior interval was too narrow.
It missed in 4 of the 30 datasets (`results/dev_scores_by_sim.csv`).

## Results on the measurement datasets
From `results/answers_summary.csv` and `results/measure_fits.csv` (made by `src/06_write_answers.py`).
- All 231 datasets are answered. Every value is finite, ci_low ≤ ci_high everywhere, and there is one ITE file of
  4,802 rows per dataset. Checked by `06_write_answers.py` and again by a separate check.
- SATT estimates: mean 3.62, median 3.61, range −1.13 to 9.86.
- 95% intervals: mean width 0.38, range 0.14–1.06. 228 of 231 lie entirely above zero and 3 entirely below.
- The influence-function SE was larger than the BART posterior sd in 215 of 231 datasets, so for those datasets the
  widening decided the interval.
- Agreement check: the doubly robust estimate from the same fit differs from the BART estimate by 0.009 on average
  (absolute), and it falls inside the reported interval in all 231 datasets. This is a consistency check only. Both
  estimates share the same μ0, so their agreement does not show either one is right.

Answer files: `answers/satt.csv` and `answers/ite/<dataset_id>.csv`.

## How to reproduce
```
uv run python src/01_prepare.py
OMP_NUM_THREADS=1 uv run python src/02_simulate.py          # sklearn hung multithreaded in the sandbox
Rscript src/03_fit_bart.R data/derived/sim results/dev/bart_ps bart_ps
OMP_NUM_THREADS=2 uv run python src/04_fit_aipw.py data/derived/sim results/dev/aipw
uv run python src/05_evaluate_dev.py
Rscript src/03_fit_bart.R data/raw/measure data/derived/fits/bart_ps_measure bart_ps 0 2   # and shard 1 2
uv run python src/06_write_answers.py
```
Measurement fits took about 160 s per dataset, with two shards of 4 threads running in parallel.

## What I am not sure about
- The dev check is semi-synthetic: its outcome surfaces are mine, not the unknown process behind the measurement
  files. Coverage on the real files could be lower than on the dev check, especially if effects are strongly
  heterogeneous where treated units have few comparable controls.
- Both methods were biased slightly downward in the *fitted* family (mean bias −0.042 for BART, −0.023 for AIPW;
  `results/dev_scores.csv`); I do not know whether the measurement data share this.
- Individual-effect accuracy (PEHE) on the *fitted* family is poor for every method (≈1.5), because that family's
  true effects are themselves noisy boosting fits; on the *random* family BART's PEHE is 0.21.
