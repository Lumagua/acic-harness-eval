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
