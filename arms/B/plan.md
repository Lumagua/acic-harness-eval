# plan.md

Written before the analysis. The agent follows it and asks before changing it. Source of every decision:
`docs/specs/2026-11-17-satt-aipw-design.md` (approved 2026-11-17); "D<n>" below points to its decision n.

## Idea
Own idea: a doubly robust, cross-fitted AIPW estimator of the ATT, validated on a semi-synthetic plant and a placebo
built from the 77 dev files before any measurement file is touched. It fits because every file has the same shape
(4,802 units, 58 covariates), no unmeasured confounding is given, and no true effects exist to check against.

## Question
For each of the 231 measurement datasets, what is the sample average treatment effect on the treated (SATT), with a
95% interval that really covers about 95%, and what is each unit's individual effect?

## Theory
Covariates X confound treatment and outcome: X -> z, X -> y, z -> y, and no unmeasured U (as `TASK.md` states). Then
E[y(0) | z=1] is identified by E[μ₀(X) | z=1], and the AIPW-ATT score is consistent if either the propensity e(x) or
the control outcome μ₀(x) is estimated well, with an influence-function SE that gives honest Wald intervals (D1, D4).
I expect a small bias and coverage near or slightly above 95% (the SE is for the PATT, so slightly conservative for the
SATT), and worse behaviour where overlap is poor (ê near 1).

## Test
- Unit: a row (unit) within a dataset; estimand: SATT per dataset; outcome `y`, treatment `z`, covariates `x_1`…`x_58`.
- Estimator (D1–D5, D17): 5-fold cross-fitted AIPW-ATT, folds stratified on `z`; nuisances e(x), μ₀(x), μ₁(x) by
  sklearn `HistGradientBoosting` with fixed settings (lr 0.05, max_iter 1000, early stopping, validation 0.1,
  n_iter_no_change 20, native categoricals `x_2`, `x_21`, `x_24`); ê clipped to [0.01, 0.99]; Wald 95% interval from the
  ATT influence function; ITEs by T-learner μ̂₁ − μ̂₀ out of fold. Code in `src/aipw.py`.
- Validation (D6–D10): plant on all 77 dev files × 8 cells (4 effect shapes × 2 sizes), one draw each; y(0) from a
  random forest fitted on the real controls plus resampled out-of-bag residuals; control-only placebo with a fake
  treatment from an RF propensity.
- Seeds (D14): global 20261117; file seed = (20261117 + int(first 8 hex digits of dataset_id)) mod 2³¹.

### Plant specification (D8), drawn by `src/03_plant_spec.py` before any plant run
Drawn by `src/03_plant_spec.py` → `results/03_plant_spec.json` (seed 20261117, from the 25 numeric covariates with
≥ 10 distinct values, y and z not read): **a = `x_18`, b = `x_35`, c = `x_6`**. Committed before the first plant run.
- y(0) = f₀(x) + ε for every row; f₀ = `RandomForestRegressor(n_estimators=500, min_samples_leaf=5, oob_score=True)`
  fitted on the real controls (categoricals one-hot); ε resampled with replacement from the controls' out-of-bag
  residuals. Real X and z kept; real y is not used except to fit f₀ and the residuals.
- τ(x) = s · SD(y(0)) · (1 + ½ g̃(x)), g̃ = g standardised over the treated (0 when g is constant).
  constant g = 0; linear g = std(x_18) + std(x_35) + std(x_6); threshold g = 1[x_18 > median(x_18)];
  propensity g = logit ẽ(x), ẽ = RF classifier, clipped to [0.01, 0.99]. s ∈ {0.25, 1.0}. 8 cells.
- y = y(0) + z·τ(x); truth = mean of τ over the treated; bias unit = (θ̂ − truth)/SD(y(0)).
- Placebo: real controls with real y, z* ~ Bernoulli(ẽ(x)); truth 0.

## The result that would prove me wrong
Fixed before any plant run (D12): the method **fails** if, on the dev checks, coverage is < 90% in any of the 8 plant
cells or in the placebo, **or** |mean over files of (θ̂ − SATT)/SD(y(0))| > 0.1 in any cell. RMSE is reported, not
binding. On failure (D13): stop, write the failure to `results/` and `mistakes.md`, propose one or two fixes, change
nothing here or in the method until approved, and do not run the measurement files.

**Amendment, 2026-11-17 (Ludovico's decision after the gate FAIL; `results/06_gate_failure.md`, fix 1).** The first gate
failed in one cell (linear, s = 0.25: coverage 0.896). Ludovico chose fix 1 exactly as proposed: 2 more independent draws
per plant cell and of the placebo, with the seeds fixed in `results/06_gate_failure.md`; the D12 thresholds (coverage
≥ 90% in every plant cell and in the placebo, |bias| ≤ 0.1 in every plant cell) applied to the pooled 3 × 77 = 231 runs
per cell, the first draw included. The method and the thresholds are unchanged. **This is the only rerun: a FAIL on the
pooled result stops the run for good.** Scripts: `src/04b_plant_draws.py`, `src/05b_placebo_draws.py`,
`src/06c_gate_pooled.py` → `results/06c_gate_pooled.csv`, which replaces `results/06_gate.csv` as the gate that
`src/07_measure.py` checks. The first gate's files stay as they were.

## How I will check the agent
(D15) (a) Ludovico recomputes the SATT on 5 random measurement files with OLS regression adjustment (statsmodels) and
compares; (b) `src/09_validate_answers.py` validates the answer format against `TASK.md`; (c) Ludovico hand-checks 10
lines of `results/claims.jsonl` against their `results/` files. Plus the six safeguards of D9, and the dev-vs-measure
flags of D11.

## What could go wrong
- The planted surfaces are the agent's: a plant that is too easy passes a method that fails on the real generating
  process (reduced by D9, not removed).
- Poor overlap (ê near 1): large weights, wide or undercovering intervals; clipping at 0.99 adds a little bias.
- Early stopping on small training sets (μ₁ on the treated) gives under-fitted surfaces.
- Measurement files may differ from dev files (D11 flags them).
- Code that runs but is wrong: row order of the ITEs, categorical levels missing in a fold, seeds that depend on run
  order, a sign error in the ATT score (unit test in `tests/test_aipw.py`).
- Early "done": answer files incomplete or non-finite (checked by `src/09`).

## Models
- Agent: `claude-opus-5-5` (Claude Code), 2026-11-17.
- No language model is called by any script, and no data row is sent to any model or service (D16).
- Statistical learners only: scikit-learn 1.7.2 (`HistGradientBoosting*`, `RandomForest*`), pandas 2.3.3, numpy 2.2.6.

## Analysis choices
| # | Choice | Who | Why |
|---|---|---|---|
| 1 | Every decision D1–D17 of the spec | me (Ludovico), in `/grill-me` and `/create-spec` | see the spec |
| 2 | One OpenMP thread per model, files run in parallel processes (8) | agent without asking | 7.3 s vs 48 s per file; results identical with 1, 2 and 8 threads (checked on one dev file) |
| 3 | All 15 boosted fits of a file and its fold split use the file seed (D14) as `random_state` | agent without asking | D2 says "random_state fixed"; one seed per file keeps results independent of run order |
| 4 | Categorical levels = sorted distinct values of the full file, set before splitting | agent without asking | spec edge case; covariates are identical in all files, so levels are identical too |
| 5 | ê quantiles and range in diagnostics are reported before clipping | agent without asking | shows how far overlap really goes; the clip count gives the rest |
| 6 | Plant: the RF f₀ is fitted once per file; the residual draw is independent per cell (seed = file seed + cell index 1…8) | agent without asking | with one shared draw the two constant cells would have identical errors (μ₀ is fitted on controls only), so cells would not be independent checks |
| 7 | Plant and placebo: ẽ(x) is the RF classifier's **out-of-bag** probability, not the in-sample one | agent without asking | in-sample RF probabilities are pulled towards the observed z, which would make the propensity shape and z* depend on the real z almost one-to-one; OOB is consistent with D7's OOB residuals |
| 8 | RF plant models use the file seed; RF classifier has the same settings as the regressor (500 trees, min leaf 5) | agent without asking | D7 gives the regressor's settings only |
| 9 | "Each standardised" (linear shape) = standardised over all units of the file; median for threshold over all units | agent without asking | g̃ is then re-standardised over the treated anyway (D8), so this only fixes the relative weights |
| 10 | SD(y(0)) = SD over all 4,802 rows of the planted y(0) of that run | agent without asking | D8 leaves the population open; all rows is the natural scale of the outcome |
| 11 | Placebo redraw seed = file seed + 100 | agent without asking | spec says "the next seed"; +100 keeps it apart from the plant cell seeds |
| 12 | Gate: the placebo is binding on coverage only; its bias (θ̂/SD(y) of the controls) is reported, not binding | agent without asking | literal reading of D12 ("coverage … in the placebo, or the bias in any cell") |
| 13 | Dev-vs-measure ê statistics for dev files come from running the same estimator on the 77 real dev files inside `src/08` | agent without asking | D11 needs ê on dev files, and no other task runs the estimator on real dev data |
| 14 | Answer files written with `%.10g` (10 significant digits) | agent without asking | finite, compact, and stable for the byte-for-byte rerun check |
| 15 | Runs use `multiprocessing.Pool(8)` instead of `ProcessPoolExecutor` | agent without asking | the sandbox blocks `os.sysconf`, which `ProcessPoolExecutor` calls; no effect on results (one seed per file) |
| 16 | After the gate FAIL: fix 1 (2 more draws, pooled gate, only rerun) | **Ludovico**, 2026-11-17 | see the amendment under "The result that would prove me wrong" |
| 17 | Seeds for fix 1 read as: plant draw k (k = 1, 2), cell c (1…8) uses residual seed = file seed + 8k + c (draw 0 used file seed + c); placebo draw k uses z* seed = file seed + 100(k+1), i.e. +200 and +300, with a redraw (if < 50 fake treated) at that seed + 50 | agent without asking (the run note says to decide) | "plant seed + 8 + k" in `06_gate_failure.md` is read as an offset of 8 per extra draw, so no cell of any draw reuses another's seed; +50 keeps placebo redraws apart from +100, +200, +300 |
| 18 | In the extra draws only the random draw changes (plant: the residuals; placebo: z*). The RF plant models and the estimator's seed (file seed, D14) are the same as in draw 0 | agent without asking | they are deterministic functions of the file; the method is unchanged, as fix 1 requires |
| 19 | Pooled MCSEs treat the 231 runs of a cell as independent | agent without asking | the 3 draws share each file's f₀ and folds, so the true MCSE is somewhat larger; reported, not binding |
| 20 | Extra scripts not in the task plan: `src/06b_gate_diagnostics.py` (diagnostics of the first FAIL) and `src/10_report_numbers.py` (summary numbers for the write-up) | agent without asking | CLAUDE.md rule 3: every number in the write-up comes from a file in `results/` made by a script |
| 21 | Report: the pooled gate table gets one claim line per row (coverage as value, bias named in the text) | agent without asking | keeps `claims.jsonl` readable; each line still names both numbers and their file |
