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

### Amendment 3 (Ludovico, 19/11): the 12 findings of the outside review, all accepted

Source: `logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md` (`gpt-6-astra`, blind review of this spec
before Amendment 3). Ludovico accepted all 12 findings; the agent wrote the concrete changes below, under the standing
rule of 19/11. Line numbers (L) refer to this file before Amendment 3. Where this amendment and an earlier text disagree,
this amendment wins; everything not named here stands. Section A3.C is the executable contract that both this build and
an independent implementation follow.

#### A3.A Changes, one per finding

- **F1 → decision 4 replaced (L36–39).** Sampling framework: inference is **conditional on the covariates and the
  treatment of the file's units**; given (X, z), the units' Y(0) are independent, with conditional variance σ₀²(x) that
  is the same for treated and controls (no unmeasured confounding). Under this framework
  θ̂ − SATT = (1/n₁) Σᵢ [zᵢ(Yᵢ(0) − μ̂₀ᵢ) − (1−zᵢ) ŵᵢ (Yᵢ(0) − μ̂₀ᵢ)], with ŵᵢ = êᵢ/(1−êᵢ): it contains no Y(1) and no
  τ, but it does contain the treated units' **missing Y(0)** noise. Its variance is
  (1/n₁²)[Σ_{treated} σ₀²(xᵢ) + Σ_{controls} ŵᵢ² σ₀²(xᵢ)]. The treated term is estimated by the weighted control residuals
  (E[(1−z) w(x) g(x)] = E[z g(x)]), so
  **SE² = Σ_{i: zᵢ=0} ŵᵢ (1 + ŵᵢ) ε̂ᵢ² / n₁² = Σ_{i: zᵢ=0} êᵢ/(1−êᵢ)² · ε̂ᵢ² / n₁²**, with ε̂ᵢ = yᵢ − μ̂₀ᵢ out of fold and
  ê clipped as in decision 3. Interval θ̂ ± 1.96·SE. The sentence "This is slightly conservative for the SATT" (L37–38)
  is withdrawn: nuisance-estimation error is ignored at first order, so the interval can undercover, and the gate
  measures it. The decision-4 influence-function SE (old formula) is still computed and logged as `se_if`, a diagnostic
  and the fallback of F11. The old *Rejected* reason ("depends on noisy ITEs") does not apply: the new variance uses no ITE.
- **F2 → applicability statement, new decision 18.** The SATT estimate and its interval are justified only under:
  (i) no unmeasured confounding (`TASK.md`); (ii) **overlap on the treated support**: e(x) < 1 for every treated x, so
  controls exist near every treated unit; (iii) the sampling framework of F1 (independent units given X, z); (iv) the
  regularity needed for a Wald interval (finite σ₀², nuisance errors small enough, A3.A-F4). The task's confounding
  assumption alone is not presented as sufficient (plan.md and the write-up say so). **Unsupported cases are identified**,
  per file: `share_treated_clip_hi` = share of treated with raw ê > 0.99, and `ess_controls` = (Σ_{controls} ŵ)² /
  Σ_{controls} ŵ². A file is flagged **overlap-limited** if `share_treated_clip_hi` > 0.05 or `ess_controls` < 100: its
  answer is given (decision 3, F11) but labelled as relying on extrapolation of μ₀.
- **F3 → decision 3 qualified, clipping sensitivity added.** Decision 1's "doubly robust" (L26) now reads: doubly robust
  only where the true e(x) lies in [0.01, 0.99]; for treated units with e(x) > 0.99 the clipped weights converge to the
  wrong limit and the estimate relies on μ̂₀ alone. Primary bound unchanged ([0.01, 0.99]). **Required sensitivity:** for
  every run (plant, placebo, real dev, measurement), θ̂ and SE are also computed, from the same out-of-fold predictions
  (no refit), at the prespecified lower bounds b ∈ {0.005, 0.025, 0.05} (upper bound 1 − b). Reported per file and per
  gate cell; a file is flagged **clip-sensitive** if |θ̂(b) − θ̂(0.01)| > SE(0.01) for any b. Not binding, not used to
  choose the bound.
- **F4 → decision 2 replaced by a prespecified library selected inside each training fold.** For each nuisance (e, μ₀,
  μ₁) and each outer cross-fitting fold, the candidates are (a) the decision-2 HistGradientBoosting learner, settings
  unchanged, and (b) a penalised linear learner (logistic regression with L2 for e, ridge for μ₀ and μ₁; exact settings in
  A3.C). Selection uses validation **wholly inside the outer training sample**: a seeded 80/20 split of it (stratified on
  z for e); each candidate is fitted on the 80 %, scored on the 20 % (log loss for e, mean squared error for μ), the one
  with the lower score is refitted on the whole outer training sample and predicts the held-out fold. Ties go to (a). The
  choice is logged per fold and nuisance. Reconciled with decision 2: the rule is fixed in advance and identical for all
  files; nothing is tuned on dev results or on the plant.
- **F5 → stress plants added to decision 7, binding.** Let ū(x) be logit ẽ(x) (ẽ: the RF propensity of decision 8,
  A3.C), standardised over all rows of the file; q = 90th percentile of ū among the real controls. Three stress cells,
  each with 3 draws on all 77 dev files:
  - **S-extrap** (control surface changed where overlap is weak): y(0) = f₀(x) + SD(f₀)·max(0, ū(x) − q) + ε;
  - **S-hetero** (covariate-dependent residual variance): y(0) = f₀(x) + σ(x)·ε, σ(x) = exp(ū(x)/2) / √mean(exp(ū)),
    so that the mean of σ² over the file is 1 and the noise is largest where controls are scarce;
  - **S-both**: both changes.
  In the stress cells the effect is the constant shape with s = 1.0. *Why one shape suffices:* by the identity in F1,
  θ̂ − SATT and the new SE do not depend on τ (μ̂₀ is fitted on controls, ê on z), so stress belongs in y(0); the effect
  grid matters only for the ITEs. The dev-vs-measure comparison (decision 11) remains a check on marginal summaries only,
  and the write-up says it cannot show that the treated counterfactuals are right.
- **F6 → decision 10: the placebo is a separate diagnostic.** Its coverage of 0 and its mean error in SD(y) units are
  reported in `results/06_gate.csv` with `binding = no`; they do not enter PASS/FAIL. Amendment 1's placebo threshold is
  withdrawn.
- **F7 → decision 12 gate replaced by an uncertainty-aware assessment against 95 %.** Binding cells: the 8 base cells and
  the 3 stress cells, K = 11; each has 231 runs (77 files × 3 draws). For each cell report: coverage ĉ; the **conditional
  (draw) SE** √(ĉ(1−ĉ)/231), which treats the 77 files as fixed; and the **file-cluster bootstrap** SE and bounds (10,000
  resamples of the 77 files with replacement, a file's 3 draws kept together, seed 20261117), which treats files as draws
  from a population of dataset environments. The gate uses the cluster bootstrap. A cell **fails coverage** if its
  one-sided upper bound at level 1 − 0.05/K (Bonferroni over the 11 cells; the 0.99545 bootstrap quantile) is below
  0.95, i.e. there is evidence of undercoverage after accounting for the multiple cells, **or** if ĉ < 0.90 (the floor of
  decision 12, kept). The ±1.4-point SE of Amendment 1 is relabelled as the conditional SE given these 77 files; it is not
  dataset-level uncertainty, and the 77 files (some sharing covariates) are not independent environments either: the
  write-up says so.
- **F8 → per-file bias criterion, binding.** For each binding cell and file f, b_f = mean over its 3 draws of
  (θ̂ − SATT)/SD(y(0)). A cell **fails** if more than 10 % of files (more than 7 of 77) have |b_f| > 0.2. Kept: the pooled
  criterion |mean of (θ̂ − SATT)/SD(y(0))| ≤ 0.1 (decision 12), with its cluster-bootstrap CI reported. RMSE stays
  reported. Also reported, not binding: the distribution of b_f (min, quartiles, max), the within-file SD of the draws,
  and per-file coverage pooled over all 33 draws of the 11 cells, listing files below 0.75. Reconciled with F7: the 0.2
  threshold is several times the expected draw noise of b_f, so this criterion adds little chance of failing a calibrated
  method; the gate file reports that noise so the reconciliation can be checked.
- **F9 → executable contract (A3.C) added; the task-5 check (L132) changed** to 2,541 plant rows (8 × 3 × 77 base +
  3 × 3 × 77 stress) + 231 placebo rows, no NaN. Decision 14 (L79–80) changed: seeds come from a SHA-256 hash of the
  `dataset_id` (any filename), not from reading it as hexadecimal.
- **F10 → shapes and categoricals derived from each file's schema.** Edge cases L90–91 and L94, done criteria 2–3
  (L108–110) changed: covariates = every column except `z` and `y`; a covariate is categorical if pandas reads it as
  non-numeric (object/string/bool); categories are fixed from the full file. The number of measurement files is the number
  of `*.csv.gz` files in `data/raw/measure/`, and each ITE file has as many rows as its input file. `src/01` stops only for
  a missing or non-binary `z`, a missing or non-finite `y`, or a missing covariate value, naming the file; a different
  number of rows or covariates is recorded, not rejected. A categorical with more than 255 levels is encoded by sorted
  ordinal codes, as numeric, in every learner.
- **F11 → complete failure-resolution branch, replacing decision 13 (L77–78) and edge case L95.** Every measurement file
  always gets a finite answer.
  - *Gate FAIL on coverage* (any binding cell): fallback A, prespecified: SE_A = max(SE, `se_if`) per run; the gate is
    recomputed once on the existing runs (no refit, no new draws). *Gate FAIL on bias* (pooled or per-file): fallback B:
    the half-width becomes 1.96·SE + β·SD(y_controls of the file), β = the largest |pooled mean standardised error| over
    the binding cells; the gate is recomputed once. Whatever the second gate says, the measurement files are run with the
    method plus the fallbacks applied, the failure is written to `results/` and `mistakes.md`, and the answers are labelled
    with the gate outcome. (Under the standing rule this replaces "stop and wait for approval".)
  - *SE = 0* is accepted (a finite zero-width interval); only a non-finite θ̂ or SE, or ci_low > ci_high, is an error,
    and the error triggers the per-file ladder below rather than a missing answer.
  - *Per-file ladder* (logged, flagged): level 0, the method. Level 1, if an arm has < 50 units in any outer training
    sample or a learner raises: linear candidates only for the affected nuisance. Level 2, if n₁ < 10 or n₀ < 10, or
    level 1 still fails: difference in means with the Welch SE, ITE = that estimate for every row. Level 3, if n₁ < 2 or
    n₀ < 2: the SATT is not supported; estimate 0, interval ±(max y − min y), ITE 0 for every row, flagged
    **not supported**.
- **F12 → decision 5 relabelled (L40–41).** τ̂ᵢ = μ̂₁(xᵢ) − μ̂₀(xᵢ) is a **prediction of the conditional mean effect at
  xᵢ**, used as the estimate of yᵢ(1) − yᵢ(0) that `TASK.md` asks for; the realised individual effect is not identified,
  and the write-up says so. The mean of τ̂ over the treated is a diagnostic only: it need not equal θ̂, and a gap is not
  an implementation error.

#### A3.B Reconciliations between findings
- F1 vs decision 4 and F11: the new SE replaces the old as the interval; the old one survives only as diagnostic and as
  the coverage fallback, so no conservative option is lost.
- F4 vs decision 2: selection by a fixed rule inside each training fold keeps decision 2's purpose (nothing tuned on
  the plant) while answering the accuracy concern.
- F5 vs Amendment 1's runtime: stress is placed in y(0) only, with one effect shape (justified by the F1 identity),
  adding 693 runs rather than a full 8-cell grid per stress. Timed on one dev file: about 0.3 s per boosted fit on one
  core, so the 3-hour edge case is not expected to bind (it still applies).
- F6 vs F7: the placebo leaves the binding set, so K = 11 counts only the base and stress cells.
- F7 vs F8: F7 guards against failing a calibrated method by chance (cluster bootstrap, Bonferroni); F8 adds a
  criterion, so its threshold is set far above draw noise (above); the two are evaluated on the same cells.
- F2, F3 and decision 11 vs F11: flags (overlap-limited, clip-sensitive, outside dev range) never remove an answer.
- F9 vs decision 14 and Amendment 1: the hash mapping keeps "a file's result does not depend on run order" and makes
  every seed unique by construction, checked in `src/03`. The full seed table goes to `results/03_seeds.csv` (committed
  before the first plant run with its SHA-256 in `plan.md`), not inline in `plan.md`.

#### A3.C Executable contract (Python 3.10, numpy Generator PCG64, scikit-learn)
1. **Read:** `pandas.read_csv(path)`; covariates = all columns but `z`, `y`, in file order; categoricals per F10, as
   `category` dtype with levels sorted. n, n₁ = Σz, n₀ = n − n₁.
2. **Seeds:** `seed(role, id, cell, draw) = int(sha256(f"20261117|{id}|{role}|{cell}|{draw}".encode()).hexdigest()[:8], 16) % 2**31`.
   Roles: `plant_f0` and `plant_e` (cell `-`, draw 0; the per-file plant forests); `draw` (residual resampling of a plant
   run); `placebo` (z* of a placebo draw); `placebo_redraw`; `est` (the estimator in any run; cell `real`, draw 0 for the
   real dev and measurement files; cell `placebo` for the placebo). Cells: `constant_0.25`, `constant_1.0`, `linear_0.25`,
   `linear_1.0`, `threshold_0.25`, `threshold_1.0`, `propensity_0.25`, `propensity_1.0`, `S-extrap`, `S-hetero`,
   `S-both`; draws 1–3. Global draws (covariates a, b, c; gate bootstrap) use `default_rng(20261117)`.
3. **Covariates a, b, c:** eligible = numeric covariates with ≥ 10 distinct values in **every** dev file, in file column
   order; `rng.choice(eligible, 3, replace=False)` with `rng = default_rng(20261117)`, assigned a, b, c in draw order.
4. **Plant forests (once per file, on the real data):** one-hot design = numeric covariates in file order, then for each
   categorical in file order one column per sorted level. f₀: `RandomForestRegressor(n_estimators=500,
   min_samples_leaf=5, max_features=1.0, bootstrap=True, oob_score=True, random_state=seed("plant_f0",id,"-",0))` fitted
   on the real controls; f₀(x) = `predict` for every row; residuals r = y_controls − `oob_prediction_`, controls in file
   order. ẽ: `RandomForestClassifier(n_estimators=500, min_samples_leaf=5, max_features="sqrt", bootstrap=True,
   oob_score=True, random_state=seed("plant_e",id,"-",0))` fitted on all rows with target z; ẽ = `oob_decision_function_[:,1]`
   (rows without an OOB value use `predict_proba`), clipped to [0.01, 0.99].
5. **A plant run** (file, cell, draw): `rng = default_rng(seed("draw",id,cell,draw))`; `idx = rng.integers(0, n₀, size=n)`;
   ε = r[idx]; y(0) per decision 7 or the stress cell (F5); SD(·) is the population SD (ddof = 0) over all n rows.
   g per decision 8: linear g = Σ of a, b, c each standardised over the treated; threshold g = 1[a > median of a over
   all rows]; propensity g = logit ẽ. g̃ = (g − mean_T g)/SD_T(g) over the treated, ddof = 0; **if SD_T(g) = 0, g̃ = 0**.
   τ(x) = s·SD(y(0))·(1 + g̃/2); y = y(0) + z·τ; truth = mean of τ over the treated. Standardised error =
   (θ̂ − truth)/SD(y(0)).
6. **Placebo draw:** data = real controls with real y; `rng = default_rng(seed("placebo",id,"placebo",draw))`;
   z* = `rng.random(n₀) < ẽ_controls`; if fewer than 50 fake treated or fewer than 50 fake controls, redraw once with
   `seed("placebo_redraw",id,"placebo",draw)` and log it. Truth 0; error in units of SD(y_controls).
7. **Estimator (`src/aipw.py`)**, given (X, z, y, s = `est` seed): outer folds `StratifiedKFold(5, shuffle=True,
   random_state=s)` on z. For each fold and nuisance (e on all training rows; μ₀ on training controls; μ₁ on training
   treated): inner split `train_test_split(test_size=0.2, random_state=s, stratify=z for e, none for μ)`; candidates
   (a) `HistGradientBoosting{Classifier,Regressor}(learning_rate=0.05, max_iter=1000, early_stopping=True,
   validation_fraction=0.1, n_iter_no_change=20, categorical_features="from_dtype", random_state=s)`, other settings at
   defaults; (b) linear on the one-hot design of item 4 with numeric columns standardised by the training sample's mean
   and SD (SD 0 → column set to 0): `LogisticRegression(C=1.0, l2 penalty, solver="lbfgs", max_iter=5000)` for e,
   `RidgeCV(alphas=10**linspace(-3, 3, 13))` for μ. Scores: log loss with probabilities clipped to [1e-6, 1 − 1e-6], or
   MSE; lower wins, tie to (a); winner refitted on the whole outer training sample. Raw ê out of fold; ê clipped to
   [b, 1 − b], primary b = 0.01. θ̂ per decision 1; SE per F1; `se_if` per old decision 4; ci = θ̂ ± 1.96·SE; τ̂ per
   decision 5 (F12). Outputs per run: θ̂, SE, ci, `se_if`, n clipped (units with raw ê outside [0.01, 0.99]), ê range,
   `share_treated_clip_hi`, `ess_controls`, θ̂ and SE at each sensitivity bound, mean τ̂ over treated, learner choices,
   ladder level.
