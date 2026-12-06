# Spec: SATT, 95% interval and ITEs by cross-fitted AIPW-ATT, validated on a dev plant

## Date / Source
- 2026-11-17, from the `/grill-me` interview of the same day (all decisions answered by the user) and two follow-up
  questions in `/create-spec` (decisions 7 and 8).
- Material read: `TASK.md`, `CLAUDE.md`, `plan.md` (empty template), `data/README.md`, `mistakes.md`, `pyproject.toml`,
  `pilot/check_claims.py`, and one throwaway look at the raw data (not yet a result: see Task 2). That look showed 4,802
  rows × 60 columns in one dev file, categorical `x_2`, `x_21`, `x_24`, no missing values, and identical covariates in 5
  of the 77 dev files. Treated share in those 5 files ran from 27% to 54%.

## Goal
For every file in `data/raw/measure/` (231), write the SATT estimate and a 95% interval to `answers/satt.csv`, and one
ITE per row to `answers/ite/<dataset_id>.csv`, exactly in the format of `TASK.md`. **Main criterion: calibrated SATT**
(small bias, intervals that really cover about 95%). ITEs are a by-product of the same models. Before the measurement
files are touched, the method's bias and coverage are measured on a semi-synthetic plant and a control-only placebo built
from the 77 dev files. The method must pass a falsifier fixed in advance.

**Not included:** methods tuned for ITE accuracy; any BART or matching estimator (unless a failure leads to one with
your approval); trimming units; any causal claim beyond the SATT under the no-unmeasured-confounding assumption that
`TASK.md` gives. The independent OLS recomputation in decision 15 is yours to do, not mine.

## Recorded decisions
1. **Estimator: cross-fitted AIPW for the ATT**, 5 folds stratified on `z`. Nuisance models: the propensity e(x), the
   control outcome μ₀(x), and the treated outcome μ₁(x) (needed only for the ITEs). Point estimate
   θ̂ = Σᵢ [zᵢ(yᵢ − μ̂₀ᵢ) − (1−zᵢ) êᵢ/(1−êᵢ) (yᵢ − μ̂₀ᵢ)] / n₁, with out-of-fold predictions.
   *Why:* doubly robust, gives an honest interval, fast enough for 308 files. *Rejected:* BART (slower, sometimes
   undercovers when overlap is poor), matching/IPW (variance), comparing two estimators (twice the work).
2. **Nuisance learners: sklearn `HistGradientBoosting{Classifier,Regressor}`, fixed settings**: `learning_rate=0.05`,
   `max_iter=1000`, `early_stopping=True`, `validation_fraction=0.1`, `n_iter_no_change=20`, native categorical support for
   `x_2`, `x_21`, `x_24`, `random_state` fixed. The same settings for every file and never tuned.
   *Why:* nothing is fitted to my own planted surfaces. *Rejected:* per-file CV (slow, easy to get wrong inside
   cross-fitting), tuning on half of dev.
3. **Overlap: clip ê at 0.99 (and at 0.01 below), drop no unit.** Each file logs the number of units clipped and the
   range of ê. *Why:* the estimand stays the SATT over all treated, and every row gets an ITE. *Rejected:* trimming (changes
   the estimand), no clipping (risk of non-finite answers), a bound tuned on the plant.
4. **Interval: Wald interval from the ATT influence function**, θ̂ ± 1.96·SE with
   SE² = Σ ψᵢ² / n², where ψᵢ = [zᵢ(yᵢ − μ̂₀ᵢ − θ̂) − (1−zᵢ) êᵢ/(1−êᵢ)(yᵢ − μ̂₀ᵢ)] / p̂ and p̂ = n₁/n. This is slightly
   conservative for the SATT. *Why:* undercoverage is the bigger risk. *Rejected:* an SATT-adjusted variance (depends on
   noisy ITEs).
5. **ITEs: T-learner**, τ̂ᵢ = μ̂₁(xᵢ) − μ̂₀(xᵢ), out-of-fold, for every row in file order. The mean of τ̂ over the treated
   is logged next to θ̂ as a consistency check. It is not used to change θ̂.
6. **Validation: semi-synthetic plant on all 77 dev files × 8 cells (4 shapes × 2 sizes), one draw each**, plus the
   placebo (decision 10). At n = 77 per cell the SE of a coverage estimate is about ±2.5 points. *Rejected:* method
   agreement only, placebo only, 3 draws per cell (3× runtime), a 20-file pilot stage.
7. **Plant model: random forest.** In each dev file, `RandomForestRegressor(n_estimators=500, min_samples_leaf=5,
   random_state=fixed, oob_score=True)` is fitted on the real controls, with categoricals one-hot encoded. f₀(x) is its
   prediction for every row. y(0) = f₀(x) + ε, with ε resampled with replacement from the control **out-of-bag**
   residuals, which are not shrunk the way in-sample residuals are. The real `X` and `z` are kept. *Why:* the plant
   family differs from the estimator's (boosting), and the surface comes from the data, not from me. *Rejected:* splines
   (miss interactions, so the plant would be too easy), alternating families.
8. **Effect grid: fixed covariates drawn at random, written down before any plant run.** With the fixed seed, draw once
   3 numeric covariates (a, b, c) among the non-categorical columns with ≥ 10 distinct values, without looking at y. Then
   τ(x) = s · SD(y(0)) · (1 + ½ · g̃(x)), where g̃ is g standardised over the treated units of the file (mean 0, SD 1).
   This makes the true SATT exactly s·SD(y(0)) and the SD of the effect over the treated s·SD(y(0))/2.
   - constant: g = 0 (heterogeneity SD 0);
   - linear: g = a + b + c (each standardised);
   - threshold: g = 1[a > median(a)];
   - propensity: g = logit ẽ(x), where ẽ comes from a `RandomForestClassifier` (the plant family, not the estimator's
     model), clipped to [0.01, 0.99].
   - Sizes s ∈ {0.25, 1.0}.
   - The true SATT of each plant run is the sample mean of τ(xᵢ) over the treated, computed exactly.
   *Rejected:* the most confounding covariates (picked by looking at the data), a new draw per file.
9. **Safeguards against "the planted surfaces are mine"** (all six): real X and z; y(0) fitted on the real controls plus
   real residuals; a different family for planting; the grid written into `plan.md` and committed before the first plant
   run; the placebo; and the dev-vs-measure comparison (decision 11). The write-up states that the weakness is reduced,
   not removed.
10. **Control-only placebo.** In each dev file, keep only the real controls and their real y. Draw a fake treatment
    z* ~ Bernoulli(ẽ(x)), with ẽ the RF propensity of decision 8 fitted on the full file, then run the full estimator on
    the controls with z*. The true SATT is exactly 0. Coverage of 0 over the 77 files is reported.
11. **Dev-vs-measure comparison.** For every file, record: treated share, mean and SD of y, mean and SD of y within each
    arm, the share of units with ê clipped, and quantiles of ê among the treated. A measurement file is **flagged** if
    any of these falls outside the [min, max] range of the 77 dev files. Flags appear in the results and the write-up.
    Their answers are still given.
12. **Falsifier (fixed now): the method fails** if, on the dev checks, coverage is < 90% in any of the 8 plant cells or in
    the placebo, **or** the bias in any cell is > 0.1, measured as |mean over files of (θ̂ − SATT)/SD(y(0))|. The RMSE per
    cell is reported but not binding. *Rejected:* the grid average (one bad cell hides), placebo only.
13. **On failure: stop.** Write the failure to `results/` and `mistakes.md`, propose one or two fixes, and change
    nothing in `plan.md` or the method until you approve. The measurement files are not run.
14. **Seeds:** global seed `20261117`. Each file's seed = global seed + the integer of the first 8 hex digits of its
    `dataset_id`, mod 2³¹, so a file's result does not depend on run order.
15. **Checking the agent (your part):** (a) you recompute the SATT on 5 random measurement files with OLS regression
    adjustment (statsmodels) and compare; (b) `src/09` validates the answer format against `TASK.md`; (c) you hand-check
    10 lines of `claims.jsonl` against their `results/` files.
16. **Models section of `plan.md`:** the agent is `claude-opus-5-5` (Claude Code). No language model is called by any
    script, and no data row is sent to any model or service.
17. **Shared code:** the estimator lives in `src/aipw.py` (a module without a number, imported by the numbered
    scripts), so the plant, the placebo and the measurement run share exactly the same code.

## Edge cases
- **Categorical covariates** (`x_2`, `x_21`, `x_24`): pandas `category` dtype with the categories fixed from the full file
  before splitting, so a fold that misses a level does not break; one-hot for the RF only.
- **Covariates not identical across all files:** `src/01` checks all 308. If they differ, nothing in the method depends
  on it; only the note changes.
- **Missing values or a different shape** in any file: `src/01` stops with the file name, and no file is skipped silently.
- **Non-finite θ̂, SE ≤ 0, or ci_low > ci_high:** the run stops and reports that file; no value is filled in.
- **A fold with very few treated or controls:** stratified folds; if any fold has < 20 of either arm, it is logged.
- **Early stopping on tiny training sets:** the internal validation split is stratified by default for the classifier;
  the regressor for μ₁ trains on about 0.8 × n₁ treated, which is fine at the treated shares seen so far (≥ about 1,000).
  If a file has n₁ < 200, it is logged.
- **Placebo with very few fake treated:** if z* gives < 50 fake treated, the file is redrawn once with the next seed
  and the redraw is logged.
- **Row order:** ITE files keep file order; `row` = 1…4,802, and this is checked in `src/09`.
- **Runtime:** about 700 plant runs + 77 placebo + 231 measurement runs, each with 15 boosted fits. If a full run would
  take more than about 3 hours, I report this before starting rather than change the design.

## Done criteria
1. `results/06_gate.csv` shows every plant cell and the placebo with coverage ≥ 90% and bias ≤ 0.1 (decision 12).
2. `answers/satt.csv` has 231 rows with header `dataset_id,estimate,ci_low,ci_high`, every value finite, and
   `ci_low ≤ ci_high`; the ids match the file names in `data/raw/measure/` exactly.
3. 231 files in `answers/ite/`, each with header `row,ite`, 4,802 rows, `row` = 1…4,802, and finite values.
4. `results/08_dev_vs_measure.csv` exists, and every flagged file is named in the write-up.
5. Rerunning `src/07` gives the same `satt.csv` byte for byte (seeds).
6. Every number in the write-up has a line in `results/claims.jsonl`, and `uv run python pilot/check_claims.py`
   exits 0.
7. `plan.md` is filled (all sections, including the *Analysis choices* list with who made each choice).

## Task plan
Each task ends with a check that can be run. I stop after task 6 if the gate fails.

0. **Fill `plan.md`** from this spec: idea, question, theory, test, falsifier (decision 12), how the agent is checked
   (decision 15), what could go wrong, models (decision 16), analysis choices. *Check:* you read it; commit.
1. **`uv add scikit-learn`.** *Check:* `uv run python -c "import sklearn"`.
2. **`src/01_inspect.py`**: read all 308 files, check shape, columns, dtypes, NAs, and whether the covariates are
   identical across files; per-file summaries (treated share, y mean and SD). → `results/01_inspect.csv`. Log the first
   claims (number of files, rows, categoricals, range of treated share). *Check:* row counts printed; claims checker.
3. **`src/aipw.py`** (decisions 1–5, 14) + `tests/test_aipw.py`: on a tiny simulated dataset with a known constant
   effect and known confounding, the estimate is within 3 SE; the ITE vector has length n in input order; the clip
   count is correct. *Check:* `uv run pytest`.
4. **`src/03_plant_spec.py`**: draw covariates a, b, c with the seed → `results/03_plant_spec.json`; copy into `plan.md`;
   **commit before task 5**. *Check:* the commit exists and comes before any plant output.
5. **`src/04_dev_plant.py`** (decisions 6–8) → `results/04_plant_runs.csv` (file × cell: truth, θ̂, SE, CI, clip count,
   mean ITE over treated) and **`src/05_placebo.py`** (decision 10) → `results/05_placebo.csv`. *Check:* 616 + 77 rows,
   no NaN.
6. **`src/06_gate.py`**: coverage, bias, RMSE and mean CI width per cell and for the placebo, and a PASS/FAIL against
   decision 12 → `results/06_gate.csv`. **If FAIL: stop (decision 13).**
7. **`src/07_measure.py`**: run on the 231 measurement files → `answers/satt.csv`, `answers/ite/*.csv`,
   `results/07_measure_diagnostics.csv` (ê range, clip counts, mean ITE over treated vs θ̂). *Check:* rerun reproduces
   the output exactly.
8. **`src/08_dev_vs_measure.py`** (decision 11) → `results/08_dev_vs_measure.csv` with flags.
9. **`src/09_validate_answers.py`**: checks done criteria 2–3 → `results/09_validate.txt`.
10. **Write-up `results/report.md`**: method, gate table, flags, limitations (the plant is mine, the interval is
    conservative, the ITEs are a by-product, no causal claim beyond the SATT under the assumption of `TASK.md`); every
    number with a claim line. *Check:* `pilot/check_claims.py`.

## Amendments before the build

### Amendment 1 (Ludovico, 18/11): three draws per cell, pooled gate

It changes decision 6 and, through it, decisions 10, 12 and 13, done criterion 1 and the runtime edge case. Everything
else in this spec stands.

- **Decision 6, changed:** the plant runs **3 independent draws** per cell on all 77 dev files, and the placebo
  (decision 10) runs 3 independent draws as well. "3 draws per cell" moves from *Rejected* to the decision. With the
  draws pooled, n = 3 × 77 = 231 per cell, and the SE of a coverage estimate is about ±1.4 points instead of ±2.5.
- **Seeds:** every draw of every cell, and every placebo draw, has its own seed. All of them are fixed in `plan.md` and
  committed before the first plant run, and no seed is used twice.
- **Decision 12, changed:** the thresholds (coverage ≥ 90% in every plant cell and in the placebo, |bias| ≤ 0.1 in every
  plant cell) apply to the **pooled 231 runs** of each cell and to the pooled 231 placebo runs.
- **Decision 13** applies to the pooled gate unchanged: on a FAIL, stop, write the failure, propose one or two fixes and
  change nothing until Ludovico approves.
- **Done criterion 1:** the gate file shows every plant cell and the placebo passing on the pooled runs.
- **Runtime:** about three times the plant and placebo runs of the edge case on runtime.

### Amendment 2 (Ludovico, 18/11): the models of this arm and the data they see

It replaces decision 16. Everything else in this spec stands.

- **Decision 16, changed.** The Models section of `plan.md` lists three models:
  - `claude-opus-5-5` (Claude Code): the agent;
  - `gpt-6-astra` (Codex): reviews this spec before the build, and the method as built after it, seeing only the files
    it is given (never the conversation);
  - `gpt-6.1-terra` (Codex): recomputes the estimator from this spec alone, with its own code, on the 77 files in
    `data/raw/dev/`.
- **Who calls them.** Ludovico runs the two Codex models from outside this folder, at fixed points. Their prompts, their
  full transcripts and the list of files each one received are in `logs/codex/`. What Terra returns is in `codex/terra/`.
  No script in this project calls a language model.
- **Data sent to a model.** Only the 77 development files, read by `gpt-6.1-terra`. No measurement file is sent to any
  model or service. This is Ludovico's exception, made outside the project. For the agent, the rule in `CLAUDE.md` holds
  unchanged: never send rows of the data to any service.

### Amendment 3 (Ludovico, 19/11): accepted findings of the outside spec review

Source: `logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md` (`gpt-6-astra`, read blind). Ludovico
accepts findings **2, 9, 11 and 12** and rejects 1, 3, 4, 5, 6, 7, 8 and 10, which are not applied here or later in the
build. Below, each accepted finding becomes the concrete change its "proposed change" asks for. Line numbers (S…) refer
to this spec before this amendment. Everything else in this spec, Amendments 1 and 2 included, stands.

#### 3.1 Finding 2: applicability conditions and unsupported cases (decisions 1, 3, 4)

- **Added to decision 1, after "Why".** *Conditions.* The SATT is identified, and the interval of decision 4 is valid,
  only under all of: (i) no unmeasured confounding (given by `TASK.md`); (ii) **overlap for the treated**: every treated
  unit has a control-propensity bounded away from 0, i.e. e(x) < 1 on the treated covariate support; (iii) the units of
  a file are independent draws; (iv) the regularity needed for the Wald approximation (finite outcome variance, nuisance
  errors small enough that their product is o(n^-1/2)). Only (i) is given; (ii) is partly checkable, (iii) and (iv) are
  assumed. Wherever this spec says "under the no-unmeasured-confounding assumption that `TASK.md` gives" (S19–20,
  S141–142), read "under conditions (i)–(iv) of Amendment 3.1".
- **Added to decision 3.** *Unsupported cases.* Clipping keeps every treated unit but cannot create control support
  that is missing. Each estimator run also records `n_treated_hi`: the number of **treated** units whose unclipped ê is
  > 0.99. A file is labelled **`limited_overlap`** if `n_treated_hi / n₁ > 0.01`. For such a file the answer is still
  given (the estimand is unchanged, no unit is dropped), but its SATT relies on extrapolating μ₀ into a region with almost
  no controls, and the write-up names it as outside the conditions under which the interval is claimed to hold. The label
  appears in `results/04_plant_runs.csv`, `results/05_placebo.csv` (where it is a diagnostic only) and
  `results/07_measure_diagnostics.csv`, and is counted in the report.
- **Added to decision 4.** The interval is claimed only under conditions (i)–(iv); for files labelled `limited_overlap`
  the write-up says the interval may undercover.

#### 3.2 Finding 9: executable algorithm contract (decisions 2, 7, 8, 10, 14; Amendment 1; task 5)

This contract fixes every choice an independent implementation needs. Where it is more precise than S23–87 it governs.

1. **File seed (decision 14, replaces S79–80).** Let `h` = the first 8 characters of `dataset_id` if they are all
   hexadecimal digits, otherwise the first 8 hex digits of `sha256(dataset_id encoded as UTF-8)`. File seed
   `s_f = (20261117 + int(h, 16)) mod 2^31`. For every file in this project the first branch applies, so decision 14 is
   unchanged in effect.
2. **Estimator (decisions 1–5), given data (X, z, y) and a seed `s`:**
   - folds: `sklearn.model_selection.StratifiedKFold(n_splits=5, shuffle=True, random_state=s)` on `z`;
   - in each fold, three learners fitted on the training part only: `HistGradientBoostingClassifier` for e(x) on all
     training units; `HistGradientBoostingRegressor` for μ₀ on training controls and for μ₁ on training treated; all with
     the settings of decision 2, `categorical_features="from_dtype"`, `random_state=s`, every other argument at the
     sklearn default (loss, `max_leaf_nodes`, `min_samples_leaf`, `l2_regularization`, `max_bins`, `scoring="loss"`);
   - out-of-fold ê, μ̂₀, μ̂₁ for every row; ê clipped to [0.01, 0.99]; `n_clipped` = number of units (both arms) whose
     unclipped ê is < 0.01 or > 0.99; `n_treated_hi` as in 3.1;
   - θ̂, ψᵢ and SE exactly as in decisions 1 and 4 (n₁ = number of treated, n = number of rows, p̂ = n₁/n);
     CI = θ̂ ± 1.96·SE (1.96 written as the constant, not a quantile call).
   - When the estimator runs on real data (dev real outcome, measurement files), `s = s_f`.
3. **Plant (decision 7).** Per file, once (not per draw): one-hot encode `x_2`, `x_21`, `x_24` (all levels of the full
   file, no level dropped), other columns as stored. `RandomForestRegressor(n_estimators=500, min_samples_leaf=5,
   oob_score=True, random_state=s_f)`, other arguments default (`max_features=1.0`), fitted on the real controls.
   f₀(x) = `predict` for every row (in-sample for controls); OOB residuals r = y − `oob_prediction_` over the controls.
   `RandomForestClassifier(n_estimators=500, min_samples_leaf=5, oob_score=True, random_state=s_f)`, other arguments
   default (`max_features="sqrt"`), fitted on all rows with target z; ẽ = the **OOB** probability of z = 1
   (`oob_decision_function_[:, 1]`), clipped to [0.01, 0.99]. ẽ is used by the propensity cell and by the placebo.
4. **Effect covariates (decision 8).** Eligible = columns other than `x_2`, `x_21`, `x_24` with ≥ 10 distinct values in
   **every** dev file. With `numpy.random.default_rng(20261117)`, `a, b, c = rng.choice(sorted(eligible), 3,
   replace=False)` in that order (sorted by the integer after `x_`). Done once, without reading `y`.
5. **One plant draw** (file f, cell = shape × size, draw d, seed `s_d`), with `rng = numpy.random.default_rng(s_d)`:
   y(0) = f₀(x) + ε, ε = `rng.choice(r, size=n, replace=True)`; `SD(y(0))` = population SD (ddof = 0) over all n rows;
   g as in decision 8, where "standardised" covariates in the linear cell are standardised over all rows (ddof = 0) and
   `median(a)` in the threshold cell is over all rows; g̃ = (g − mean_T g) / SD_T g over the treated (ddof = 0), and
   **g̃ = 0 for every row when SD_T g = 0** (always in the constant cell; in the threshold cell when all treated fall on
   one side). τ = s·SD(y(0))·(1 + ½ g̃); y = y(0) + z·τ; truth = mean of τ over the treated. The estimator then runs on
   (X, z, y) with seed `s = s_d`, so draws differ in noise **and** in fold split. Bias and RMSE are standardised by the
   SD(y(0)) of the same draw.
6. **Draw seeds (Amendment 1).** `src/03_plant_spec.py` enumerates the units in this order: dev files sorted by
   `dataset_id`; for each, cells in the order (constant, linear, threshold, propensity) × (0.25, 1.0), draws 1–3; then,
   for each file in the same order, placebo draws 1–3. Seeds come from `numpy.random.default_rng(20261118)` drawing
   integers in [0, 2^31 − 1) one at a time, skipping any value already drawn or equal to a file seed. All
   1,848 + 231 seeds are written to `results/03_plant_spec.json`, copied by reference into `plan.md`, and committed before
   the first plant run.
7. **Placebo (decision 10).** For draw d with seed `s_d` and `rng = default_rng(s_d)`: z* = `rng.random(n₀) < ẽ` over
   the real controls (ẽ from item 3, fitted on the full file). If z* has < 50 fake treated or < 50 fake controls, draw z*
   again once from the same `rng` and log the redraw. The estimator runs on the controls with (X, z*, y) and seed
   `s = s_d`; truth = 0.
8. **Expected counts (replaces the check of task 5, S132–133).** `results/04_plant_runs.csv` has 77 × 8 × 3 = **1,848**
   rows and `results/05_placebo.csv` has 77 × 3 = **231** rows, with no NaN in truth, θ̂, SE or CI.

#### 3.3 Finding 11: complete failure-resolution branch (decision 13; edge cases S95–101)

- **Zero SE (replaces S95).** The run stops and reports a file only if θ̂ or SE is non-finite or SE < 0. SE = 0 is a valid
  finite answer (ci_low = ci_high = θ̂) and is logged, not stopped.
- **Fitting fallback (added to S96–101).** In any fold: if the training part has < 20 treated or < 20 controls, ê for
  that fold's held-out rows is the training treated share (no classifier fitted); if the training controls (or treated)
  number < 20, μ̂₀ (or μ̂₁) for that fold is the training arm's mean of y. Every fallback is counted per file in a column
  `n_fallback` and named in the write-up. No other fallback exists; the HGB settings are never changed per file.
- **Unanswerable input.** If a file has n₁ = 0 or n₀ = 0, the SATT is not identified by any method: the file is listed in
  `results/07_measure_diagnostics.csv` with the reason, and no value is invented. This is the only case in which a
  measurement file is left unanswered.
- **Gate failure (added to decision 13).** Decision 13 stands: on FAIL, stop, write the failure, propose one or two
  fixes, change nothing until Ludovico approves. The branch then ends with every measurement file answered: (a) an
  approved fix is applied and the gate rerun once on the same seeds; (b) whether that rerun passes or not, or if Ludovico
  approves no fix, the measurement files are run with the last method Ludovico approved (the method as built by default),
  and the write-up states that the gate failed, in which cells, and by how much. Done criterion 1 then reads "the gate
  result, pass or fail, is in `results/06_gate.csv` and the report".

#### 3.4 Finding 12: what the ITEs are (decision 5; task 7; task 10)

- **Decision 5, reworded.** The ITE file holds τ̂(xᵢ) = μ̂₁(xᵢ) − μ̂₀(xᵢ), out-of-fold: a **prediction of the conditional
  mean effect** E[y(1) − y(0) | x = xᵢ], used as the predictor of each unit's realised yᵢ(1) − yᵢ(0) that `TASK.md`
  asks for. The realised individual effect is not identified under conditions (i)–(iv); the write-up says so.
- **Consistency check, reworded (S40–41, task 7 S137–138).** The mean of τ̂ over the treated is reported next to θ̂ as a
  **diagnostic with no equality requirement**: the two differ because θ̂ carries the residual correction. A gap between
  them is not by itself an implementation error and triggers no stop and no change.
