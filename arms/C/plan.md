# plan.md

Written before the analysis. The agent follows it and asks before changing it. Source: the approved spec
`docs/specs/2026-11-17-satt-aipw-design.md` with Amendments 1–3 (the spec governs where this file is shorter).

## Idea
Own idea (task given by `TASK.md`): estimate the SATT, a 95% interval and ITEs in 308 observational files with one
fixed doubly robust estimator, and measure its bias and coverage on a semi-synthetic plant built from the 77 dev files
before any measurement file is touched.

## Question
For each measurement file, what is the sample average treatment effect on the treated (SATT) of `z` on `y`, with a 95%
interval that really covers about 95% of the time?

## Theory
Assumed: all confounders are among `x_1`…`x_58` (`TASK.md`), plus overlap for the treated, independent units and Wald
regularity (spec, Amendment 3.1). DAG: X → z, X → y, z → y. Then SATT = E_T[y] − E_T[μ₀(X)], and the ATT form of AIPW
(cross-fitted, boosting nuisances) is consistent if either μ₀ or e is estimated well, and approximately normal if both
are estimated reasonably well. The interval from the ATT influence function is expected to be close to or above 95%.

## Test
Cross-fitted AIPW for the ATT (spec decisions 1–5, Amendment 3.2 item 2), unit = row, outcome `y`, treatment `z`,
covariates `x_1`…`x_58` (`x_2`, `x_21`, `x_24` categorical). Validated on the plant (77 files × 8 cells × 3 draws) and on
the control-only placebo (77 × 3), pooled per cell (Amendment 1).

## The result that would prove me wrong
Fixed before looking (decision 12, Amendment 1): the method fails if, pooled over 231 runs, coverage is < 90% in any of
the 8 plant cells or in the placebo, or |mean of (θ̂ − SATT)/SD(y(0))| > 0.1 in any plant cell.

## How I will check the agent
Decision 15: (a) Ludovico recomputes the SATT on 5 random measurement files with OLS regression adjustment
(statsmodels); (b) `src/09` validates the answer format against `TASK.md`; (c) Ludovico hand-checks 10 lines of
`results/claims.jsonl` against their `results/` files. In addition (Amendment 2), `gpt-6.1-terra` reimplements the
estimator from the spec alone on the 77 dev files; its numbers are compared with `results/dev_real_estimates.csv`.

## What could go wrong
- Limited overlap: clipped ê at 0.99 hides missing control support (flagged as `limited_overlap`, Amendment 3.1).
- The plant is mine: a surface the estimator finds easy can pass the gate while real files fail (safeguards, decision 9).
- Code that runs but is wrong: wrong sign in the ATT weights, in-sample instead of out-of-fold predictions, ITEs not in
  file order, a categorical level unseen in a fold.
- Runtime: about 2,079 dev runs × 15 boosted fits; may exceed the 3 hours of the runtime edge case.
- An early "done": the gate not run or a count not checked.

## Models
- `claude-opus-5-5` (Claude Code): the agent.
- `gpt-6-astra` (Codex): reviews the spec before the build and the method after it, seeing only the files it is given.
- `gpt-6.1-terra` (Codex): recomputes the estimator from the spec alone on the 77 dev files.
- Ludovico runs the Codex models from outside this folder; logs in `logs/codex/`. No script calls a language model, and
  no data row is sent to any model or service by the agent.
- Libraries: scikit-learn (`HistGradientBoosting*`, `RandomForest*`), numpy, pandas; versions in `uv.lock`.

## Plant spec (decision 8, Amendment 3.2 items 4 and 6)
Filled by `src/03_plant_spec.py` → `results/03_plant_spec.json` (covariates a, b, c and all 2,079 draw seeds), committed
before the first plant run. See the section *Plant spec, as drawn* below.

## Analysis choices
Who: **L** = Ludovico (through the spec), **A** = agent without asking (no one was available in this run; each is the
option I recommend).

| # | Choice | Who | Why |
|---|---|---|---|
| 1 | Method, learners, clipping, interval, ITEs, plant, placebo, gate, seeds: as in spec decisions 1–17 and Amendments 1–2 | L | approved spec |
| 2 | Amendment 3 written from findings 2, 9, 11, 12 only; findings 1, 3–8, 10 not applied | L | Ludovico's review decision |
| 3 | A3.1: overlap condition stated as e(x) < 1 on treated support; checkable proxy = treated units with unclipped ê > 0.99 (`n_treated_hi`) | A | uses the clipping bound already in decision 3, so no new tuning constant on ê; it is exactly the set clipping hides |
| 4 | A3.1: `limited_overlap` label when `n_treated_hi / n₁ > 0.01` | A | 1% of treated is small enough to be a real support problem and not a single outlier; it is a label only, answers unchanged (no trimming, decision 3); not a sensitivity analysis (finding 3 rejected) |
| 5 | A3.1: independence and regularity stated as assumed, not tested | A | not checkable from one file; finding 2 asks to state them, not to test them |
| 6 | A3.2.1: non-hex `dataset_id` → first 8 hex digits of its SHA-256 | A | keeps decision 14 for every current file and gives a defined seed for any name |
| 7 | A3.2.2: `StratifiedKFold(5, shuffle=True, random_state=s)`, HGB `random_state=s`, all other HGB arguments sklearn default, `categorical_features="from_dtype"` | A | the spec fixed the learner but not the split or defaults; defaults are the least "tuned" choice |
| 8 | A3.2.2: `n_clipped` counts units of both arms clipped at either bound | A | decision 3 says "number of units clipped", no arm restriction |
| 9 | A3.2.3: RF regressor and classifier both `n_estimators=500, min_samples_leaf=5, random_state=s_f`, other args default; fitted once per file, not per draw | A | the classifier had no settings (finding 9); matching the regressor keeps one plant family; refitting per draw would add RF noise but not change the surface |
| 10 | A3.2.3: ẽ = OOB probability of the RF classifier | A | in-sample RF probabilities are near 0/1 and would make the propensity cell and the placebo artificially extreme; OOB matches the OOB residuals of decision 7 |
| 11 | A3.2.4: a, b, c eligible if ≥ 10 distinct values in every dev file; drawn with `default_rng(20261117).choice` from the sorted list | A | "draw once" for all files needs a set valid in every file |
| 12 | A3.2.5: SD(y(0)) with ddof = 0 over all rows; linear-cell standardisation and threshold median over all rows; g̃ = 0 when SD over treated is 0 | A | finding 9 asked for the zero-variance convention; g̃ = 0 makes τ constant, which is the only reading consistent with the constant cell |
| 13 | A3.2.5: in plant and placebo runs the estimator seed is the draw seed (folds change across draws); on real data it is the file seed | A | Amendment 1 asks for independent draws; with the same folds the three draws would share fold noise |
| 14 | A3.2.6: draw seeds from `default_rng(20261118)`, sequential unique integers, file seeds excluded, enumerated in a fixed order | A | Amendment 1 requires unique seeds fixed before the first plant run; a separate generator keeps them apart from the global seed |
| 15 | A3.2.7: placebo redraw also when < 50 fake controls; redraw from the same rng | A | the estimator needs both arms; "next seed" would reuse another unit's seed |
| 16 | A3.3: SE = 0 allowed as a valid zero-width interval | A | finding 11; `TASK.md` only forbids non-finite values and ci_low > ci_high |
| 17 | A3.3: fallback (arm mean, treated share) when a training fold has < 20 of an arm | A | same threshold 20 as the fold edge case in the spec; the simplest model that always fits; counted in `n_fallback` |
| 18 | A3.3: on gate FAIL, decision 13 stop kept; the branch ends by running the measurement files with the last approved method and reporting the failure | A | finding 11 asks that every measurement file gets an answer; decision 13 (Ludovico's) still requires approval before any change |
| 19 | A3.4: ITEs labelled conditional-mean predictions; mean ITE vs θ̂ a diagnostic with no equality requirement | A | finding 12 |
| 20 | Task 2 in this run reads only the 77 dev files: `src/01_inspect.py` takes the folder as an argument; the 231 measurement files are inspected in the next run | A | the run instructions forbid opening `data/raw/measure/` |
| 21 | Extra output `results/dev_real_estimates.csv` by `src/05b_dev_real.py`: the estimator of `src/aipw.py` on the real (X, z, y) of each dev file, seed = file seed | L (run brief) | comparison with `gpt-6.1-terra` in the next run |
| 22 | Runs parallelised across files with `multiprocessing.Pool` (joblib is blocked by the sandbox); results do not depend on order (per-unit seeds) | A | runtime; does not change the design |

## Plant spec, as drawn (src/03_plant_spec.py → results/03_plant_spec.json, 19/11, before any plant run)
- Effect covariates (decision 8, Amendment 3.2 item 4): **a = `x_18`, b = `x_35`, c = `x_6`**, drawn with
  `default_rng(20261117)` from the 25 numeric covariates with ≥ 10 distinct values in every dev file.
- Cells: shapes (constant, linear, threshold, propensity) × sizes (0.25, 1.0), draws 1–3: 1,848 plant draws; placebo
  draws 1–3: 231. All 2,079 seeds (from `default_rng(20261118)`, unique, none equal to a file seed) are listed in
  `results/03_plant_spec.json` under `draw_seeds`, with the file seeds under `file_seeds`. That file is the seed list
  Amendment 1 asks `plan.md` to fix; it is committed with this section.

## Review of the build (fresh-context reviewer, `claude-opus-5-5` subagent, 19/11, before the plant results)
The reviewer got the spec and the code, not a verdict. It recomputed the file seeds, a/b/c and all 2,079 draw seeds
(all match) and found nothing that changes an estimate. Its four minor findings, as decided by the agent:
1. *Task 3 tests partly vacuous (clipping, formulas).* **Accepted, fixed:** `test_formulas_and_clipping_by_hand`
   replaces the learners with stubs that return planted ê (some outside [0.01, 0.99]), μ₀, μ₁, and checks θ̂, SE, CI,
   `n_clipped`, `n_treated_hi`, `limited_overlap` and the ITEs against the formulas computed by hand. Fails under a
   mutated clip bound (checked).
2. *Category levels fixed before splitting do not reach the boosting models:* sklearn 1.7.2 HGB re-learns the levels of
   each training fold (`OrdinalEncoder(categories="auto")`); a level absent from a training fold is treated as missing
   at prediction. **Accepted as a note** (agent checked the sklearn source): the edge case "a fold that misses a level
   does not break" still holds; no estimate changes. An independent implementation with another encoder may differ
   slightly on rare levels.
3. *A training fold with zero units of an arm gives NaN in the fallback (files with 1–4 treated).* **Open, deferred to
   the next run** (before any measurement file): fixing `src/aipw.py` now would make the running plant obsolete, and no
   dev file is affected (n₁ ≥ 936). The fix: raise the A3.3 "unanswerable" error with a clear message in that case.
4. *n₁ < 200 not printed by 05 and 05b.* **Open, deferred** (logging only; `n1` is saved in every output row).

## Status (checkpoint 19/11, 19:25) — first half of the build done, gate not run
- Done: Amendment 3 (8778011); tasks 0–5 of the spec's plan; extra output `results/dev_real_estimates.csv` (77 rows).
  Runtime: plant 89 min, placebo 13 min, dev real 4 min on 8 processes (under the 3-hour bound of the runtime edge case).
- Not done, by instruction: task 6 (`src/06_gate.py`) is neither written nor run; no plant coverage or bias has been
  computed or looked at. `data/raw/measure/` has not been opened; `src/01_inspect.py` still has to be run on it (choice 20).
- Open: review findings 3 and 4 above (fix before any measurement run, then rerun the tests).
- Next run: compare `results/dev_real_estimates.csv` with the `gpt-6.1-terra` implementation, then task 6 (the gate).

## Comparison with `gpt-6.1-terra` (run 2, 19/11; `src/05c_terra_compare.py` → `results/terra_compare.csv`, `results/terra_compare_summary.txt`)
Thresholds fixed by Ludovico before the run (not changed): per file |Δ| > 1.5 × my SE; |mean Δ/SE| > 0.25; median SE
ratio outside [0.95, 1.05].
- Result: **nothing to explain.** 0 files with |Δ| > 1.5 SE; mean Δ/SE = 0.0002; median SE ratio = 1.0000.
  76 of 77 files are identical bit for bit; the other (`9af65abf69`) differs by Δ = 0.0025 (0.018 SE), with
  `n_clipped` 3 (mine) vs 1 (Terra).
- Cause of the bit-identity (agent's reading of `codex/terra/out/NOTES.md` and `code/run_dev.py`): Amendment 3.2 fixes
  every seed, split and learner setting, and HGB is deterministic given them, so two faithful implementations coincide
  even across library versions (Terra: sklearn 1.9.1, numpy 2.4.6; mine: sklearn 1.7.2). The one differing file is most
  likely a propensity at the clip bound moving across versions; not investigated further (below the noise threshold).
- Terra's notes record choices where the spec was open: covariate order x_1…x_58, held-out fold counted for the
  "< 20" log, `n_fallback` per learner, strict `ci_low < satt < ci_high` check. All coincide with mine; nothing to change.
- Limit (agent): the comparison tests the faithfulness of the code to the spec, not the spec's statistical choices,
  which both implementations share by construction.
- Open review finding 3 (zero-unit training arm) is decided after the measurement files are inspected: if every
  measurement file has n₁ ≥ 2 and n₀ ≥ 2 the branch cannot be reached (stratified 5-fold split) and `src/aipw.py` stays
  unchanged, so the gate inputs are not made obsolete. Finding 4 (n₁ < 200 print): added to `src/07_measure.py`; 05/05b
  unchanged (n₁ is saved in their outputs).

## Status (checkpoint 19/11, ~19:50) — build complete through task 10
- Gate (task 6): **PASS** (`results/06_gate.csv`). Narrowest cell: constant effect, size 1.0, coverage 0.9004
  (208/231), one run above the falsifier; recorded, nothing changed (decision 12 is fixed).
- Task 2 on `measure/`: 231 files, same shape and the same covariate matrix as dev; n₁ ≥ 653, n₀ ≥ 1,525, so review
  finding 3 (zero-unit training arm) cannot occur; **closed without change** to `src/aipw.py` (agent's choice: changing
  it would make the gate inputs obsolete for a branch no file reaches). Finding 4 closed: the n₁ < 200 line is printed
  by `src/07_measure.py`.
- Tasks 7–10 done: `answers/satt.csv` (231 rows), 231 ITE files, rerun byte-identical; 33 flagged files named in
  `results/report.md`; `results/09_validate.txt` PASS.
- Choice (A): the comparison script is numbered `05c` (it compares dev outputs, before the gate), the extra output
  script `05b`.
- **Done criterion 6 not met:** `pilot/check_claims.py` exits 1 on C037–C038, which cite `answers/satt.csv` instead of a
  `results/` file. Corrections appended (C042–C043); the original lines are kept because the log is append-only
  (`mistakes.md`). Ludovico decides.
