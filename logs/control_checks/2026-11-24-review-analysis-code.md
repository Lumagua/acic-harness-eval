# Review of `analysis.py` against the sealed analysis plan

- **When:** 2026-11-24 16:50 to 16:53 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9ef180f3`), started with a
  clean context: it saw only the prompt below.
- **Tool calls it made:** 6 Bash, 5 Read.
- **Used for:** V39 and E33 of `report/error_analysis.md`. Finding 4 of the report (no script for P7) was already out of date when it arrived: `p7_search.py` was written while the review ran.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `a2b1153a9e169f77…`). Prompt and report are
  copied unchanged.

## Prompt

`````text
You are reviewing analysis code against a sealed, preregistered analysis plan. Work in `/Users/monacelli/Documents/acic-eval`. Write your report in English.

**Goal.** Find every place where `analysis.py` does something different from what `analysis_plan/analysis_plan.md` prescribes, and every bug that would make a reported number or a verdict wrong. The plan is sealed and cannot change; the code can. The scores of the experiment have NOT been computed yet, so nobody knows what the results will be: judge only whether the code implements the plan.

**Read these files (and only what you need beyond them):**
- `analysis_plan/analysis_plan.md` — the plan. Sections 2 (definitions, A's three runs, unanswered datasets), 3 (confirmatory comparison), 4 (the rule for each prediction P1–P12), 5 (forecasts), 6 (scenario table), 8 (exploratory comparisons, CATT sensitivity), 11 (own validation).
- `predictions/ludovico.md` and `predictions/ludovico_Call.md` — the sealed text of P1–P12.
- `analysis.py` — the code under review.
- `score.py` — writes the per-dataset files `scores/<arm>/datasets.csv` that `analysis.py` reads (columns: dataset_id, split, setting, seed, n, n_treated, satt, catt, estimate, ci_low, ci_high, answered, error, covered, ci_length, sd_y, pehe_raw, error_raw, ci_length_raw, pehe). `analysis.py` reuses `score.paired_bootstrap`.
- `test_analysis.py` — the existing tests (70 pass). Say what they do NOT cover.
- `results/knobs.csv` — the 77 settings and their six knobs.

**Check in particular:**
1. Each verdict rule P1–P12 in `verdicts()` against the plan's table, including boundary cases (strict vs non-strict inequalities, which arm is compared with which, which number decides).
2. "A (mean of the three runs)", the spread S, and A's loss in paired comparisons.
3. The fill rule for unanswered datasets (R-OLS's error) and the complete-pair versions; what happens if R-OLS itself is unanswered for a dataset; PEHE has no fill.
4. `ratio_with_bootstrap`: is the pooled RMSE ratio right (squared errors pooled before the square root, every dataset of every run weighing the same)? Is the bootstrap a resampling of whole settings? Any error in the masks, in reindexing, or with missing values?
5. The CATT sensitivity and the raw-unit numbers.
6. Anything the plan asks for that the code does not produce at all (list it), and anything the code produces that the plan does not ask for and that could be mistaken for a planned result.

**You may** run `python3 test_analysis.py` and write small throwaway scripts in a temporary directory (use `tempfile`, not this folder) that build made-up score files and call functions of `analysis.py` to confirm a suspected bug.

**Hard constraints:**
- Do not edit, create or delete any file in `/Users/monacelli/Documents/acic-eval`, and do not commit.
- Never read anything under `truth/` or `answers/`, never run `score.py score` on real arms, and do not read `~/acic-arms`. The measurement scores are closed until 29/11.
- Do not call other models or tools outside this machine.

**Report format.** A numbered list of findings, most serious first. For each: the plan sentence (quote it with its section), the code lines (function and line numbers), what differs, a concrete made-up example where the output would be wrong (or "confirmed by running: …" if you ran it), and the smallest fix. Then a short list "checked and found consistent". Mark each finding as CONFIRMED (you reproduced it) or SUSPECTED. If you find nothing in an area, say so; do not pad.
`````

## Report

`````text
REVIEW OF analysis.py AGAINST THE SEALED PLAN

I found no error in a verdict rule P1–P12, in the pooled RMSE ratio, or in the bootstrap. `python3 test_analysis.py` gives 70 of 70 passing. The findings below are gaps and inconsistencies, not wrong core arithmetic. The first and fourth are the ones most likely to change a reported number or verdict. I did not read `truth/`, `answers/` or `~/acic-arms`. I edited nothing in the repo and ran only a throwaway script in the scratchpad.

**Findings, most serious first**

1. **R-OLS unanswered on a dataset: the plan is silent, and the code decides some predictions on a reduced set and calls others "not decidable". CONFIRMED by running.**
   - Plan §2: "the numbers that decide a prediction use that dataset with R-OLS's error in its place". Nothing says what happens when R-OLS has no error either.
   - Code: `load_scores` L87 gives `err_fill = NaN` where the arm and R-OLS are both unanswered. `root_mean` (L105–107) then returns None for any arm with such a dataset, and `paired` (L162) silently drops it.
   - Example I built (77 settings × 3 datasets; B and R-OLS both unanswered on dataset 0):
     - B's `rmse` and R-OLS's `rmse` are NaN, while `rmse_answered` exists.
     - P3, P4 and P5 come out "not decidable".
     - P1 and P8 are still decided, on 230 datasets, with n_dropped = 1. The P1 row of `predictions_verdicts.csv` does not show this.
   - So some verdicts rest on a reduced set and others on none. The rule was not fixed in the sealed plan, so any choice is an after-the-fact one.
   - Smallest fix: leave the numbers as they are, but put `n_dropped` and "R-OLS also unanswered" in the verdict note for P1 and P8, and say in the report which rule was applied and that it was added after the seal. Keep the verdict "not decidable" for the others. Do not invent a fill.
   - At most 1 in 231 failures per arm makes this likely only if R-OLS fails somewhere.

2. **P4 sensitivity "the ratios arm by arm" is incomplete. CONFIRMED by reading.**
   - Plan §4 P4: "Sensitivity, also fixed now: the same without C (it duplicates B), and the ratios arm by arm."
   - Code `p4_contrasts` L235–236 has: pooled A1–A3+B+C, without C, "A (three runs)" pooled, B, C. A1, A2 and A3 never appear individually.
   - Fix: add `("A1", ["A1"]), ("A2", ["A2"]), ("A3", ["A3"])` to `sets`.

3. **`ludovico.md` and the plan: alignment ratio is inverted. CONFIRMED by reading.**
   - Plan §6: "alignment 0.25 against 0.75". The code uses `("alignment: 0.75 vs 0.25", "alignment", ["0.75"], ["0.25"])` (L61), so the ratio is the reciprocal of the planned one.
   - The other contrasts match the plan's order: high against medium, step against the rest.
   - Fix: swap to `["0.25"]`, `["0.75"]`.
   - `results/knobs.csv` counts: 0.75 has 39 settings, 0.25 has 36, and 0 (the thin level) has 2. The code's 0.75-vs-0.25 contrast excludes the 2.

4. **P7 has no script.**
   - Plan §4 P7 and the docstring call for a transcript search ("rerun once by script at T14", `p7_search.py`).
   - There is no `p7_search.py` or any `*p7*` file in the repo, and `analysis.py` only reads `results/p7_search.json` (L432–337).
   - Until the script exists P7 comes out "not decidable".
   - Beyond existence, the code trusts the key `runs_naming_the_benchmark`: any non-empty list gives "confirmed". Nothing checks that the exclusion rules were applied (the paths `acic-arms` and `acic-eval`, a name that only appears in a file the agent read, case-sensitive `ACIC`, `CPP` as a word).
   - The report must quote where the name first appears, and the JSON has no field for that.

5. **Planned outputs the code does not produce at all.**
   - §8 "Human context" (the paper's figures in `baseline/agreed.csv`) and "Costs" (tokens, cost, compute time, Ludovico's time, interventions). Nothing reads these.
   - §5: the share of numeric forecasts inside the 80% interval compared with 80% is not computed, only a row-level `inside_80`.
   - §5: the "tie" report for "C beats B" (a difference of exactly zero up to rounding) is not produced.
   - §5: the probability rows (the interval excludes zero, C beats B, recognition) have no observed key. A forecast row with such a key stops the run with `SystemExit` (L390–392).
   - §5: ratios that use a thin level are not marked thin in `forecasts_check.csv`. The thin flag exists only in `knob_levels_pooled.csv`.
   - §2: the pooled RMSE of A (`rmse_pooled`) is in `arm_summary.csv`. It is not in `comparisons.csv` "next to the comparison", but I count this as covered.
   - §11: `own_validation` puts the signed measured bias next to `plant_max_abs_bias`. The plan compares "the largest absolute plant bias next to the measured bias", so the absolute measured bias is missing. The column is named `measured_bias_sd_y` and the unit is named for the scorer's side, but the plant side is in SD of y(0), per the plan. Only `note` says so.

6. **Verdict label "not confirmed" for P3 is outside the plan's vocabulary.**
   - Plan §4: verdicts are confirmed / refuted / not decidable. For P3, C worse, the plan says "the report says 'small-difference condition not met; the stated refutation condition (C improves) not met', and the prediction is not rewritten".
   - The code writes a fourth label, `not confirmed` (L313–315), into the verdict column. It also lands in `headline.json`.
   - Not wrong, but a reader can take it as a new verdict. Consider keeping "not decidable"/"refuted" out of it and putting the message in the note only.
   - Edge: if S = 0 and RMSE_C = RMSE_B exactly, `abs(0) < 0` is false and `rn > ro` is false, so the code says "refuted". The plan's condition "fails with C better" does not cleanly apply; unlikely.

7. **CATT sensitivity and raw units use answered datasets only, unlike the headline RMSE.**
   - `run_summary` L124–128 uses `ans["sq_catt"]` and `ans["error_raw"]`. Headline `rmse` uses `sq_fill`.
   - Plan §8 says "RMSE and coverage per arm, one table", and §2 says the numbers that decide use the fill. The CATT row is not a decision number, so this is allowed, but for an arm with failures the RMSE-vs-CATT comparison mixes two datasets sets.
   - Coverage_catt is over all 231, so coverage and RMSE are on different denominators.
   - Fix: label the column `rmse_catt_answered`, or add a filled version.

8. **Scenario ratios for A are not the ratio of the A rows in the scenario table.**
   - `scenario_tables` L260–263 computes A's ratio by pooling the three runs (`ratio_with_bootstrap(frames, runs, …)`). The table value (L253–256) is the mean of three run-level RMSEs.
   - They differ slightly (the square root of a mean versus the mean of square roots), so a reader dividing two table cells gets a different number from the ratio column.
   - The plan says "A as mean of the three runs" for §6. Fix: either document it, or compute the ratio from the table cells and bootstrap the three runs separately.

9. **P8 percentage difference is on different dataset sets.**
   - Plan §4 P8: "The percentage difference of the mean PEHEs is reported next to it" and §2: "a dataset without a valid file ... is dropped".
   - Code L342–344: `pehe_B` and `pehe_A` are each run's mean over its own valid files, not over the complete-pair set the mean difference uses. With a missing file they disagree with `mean_diff`.
   - Fix: compute both means on the `both` set used by `paired`, or add a note.

10. **Minor.**
    - `ratio_with_bootstrap` resamples `len(per)` = the knobs table's setting count (77) including a setting with no dataset. Harmless while all 77 settings have 3 datasets.
    - The unused `ratio(..., axis)` branch; `col="pehe", root=False` is never called.
    - `observed_quantities` hardcodes three knob-ratio keys, so a forecaster row naming another ratio stops the run.
    - Coverage and the failure rate use plain float comparisons (`0.80 <= cov <= 0.90`, `fc == 0`). With 231 datasets the bounds cannot be hit by rounding, so I did not treat these as bugs.

**Checked and found consistent**

- **P1:** the filled B-vs-A row; strict mean < 0 and `ci_high` < 0. The complete-pair row equals `score.py compare` (the test checks mean and interval).
- **P2:** mean of three coverages, bounds included; unanswered counts as not covered.
- **P3 and P9:** `abs(diff) < S` strict, S = max − min of the three filled run-level RMSEs. C worse by more than S is the asymmetric branch; C-all vs C is symmetric, as in the plan.
- **P4:**
  - Squared errors are pooled before the root, with every dataset of every run weighing the same.
  - Group sizes are 32/45, 32/45, 43/34 (checked against `results/knobs.csv`), and `holds` is ratio > 1.
  - Only the "pooled A1–A3, B, C" rows decide.
  - The bootstrap resamples whole settings, and the masks are applied after resampling.
  - Reindexing is correct, and NaN values are excluded from the sum and the count. A missing squared error makes the ratio None, so P4 is "not decidable".
- **P5:** `min(B, C) < R-BART`, strict. P6: `0 < f < 0.05` on the mean of three failure rates. P10: `dist(C) − dist(C-all) > 0.02`. P11: settled. P12: `fc == 0`.
- **P8:** a PEHE paired loss with no fill, with the dataset dropped if any of A1–A3 lacks it.
- **A's definitions:** the mean of the three run-level numbers; the paired loss is the mean of three squared errors, NaN if any run lacks it; the three runs' estimates are never averaged.
- **Fill rule:** an unanswered dataset takes R-OLS's error (R-OLS itself is not filled). The complete-pair versions are written next to the filled ones, with `n_dropped`.
- **Scenario table:** the six arms, the six knobs, and n settings, RMSE, bias, coverage and length per level. The thin-level ratios are left out except `te.hetero` high vs med (43/32) and alignment (see finding 3).
- **Bootstrap:** it uses the same seed and draw shape as `score.paired_bootstrap`, so the confirmatory interval is reproducible with the plan's command.
- **Section 8:** C vs B, C-all vs C, and the agent arms vs R-BART and R-OLS (filled and complete pairs). `C-all vs C` has signed and absolute RMSE difference through P9.

**What the existing tests do not cover**

- The R-OLS-unanswered case (finding 1).
- Per-run A1/A2/A3 ratios (finding 2), the direction of the alignment contrast (finding 3), and any contrast that uses a missing squared error.
- A real p7 search file with the right provenance.
- The filled-versus-complete-pair choice in P1 when both B and R-OLS fail on the same dataset.
- The P3 branch where C is better but the margin is within S, or the S = 0 equality.
- CATT or raw-unit numbers with failures.
- The A-ratio-versus-table-cell inconsistency (finding 8).
- The absolute-bias and unit labelling in `own_validation` (the test only checks coverage).

Throwaway script: `/private/tmp/claude-501/-Users-monacelli-Documents-acic-eval/9ef180f3-1212-42e0-8ff0-a4439cce5f0f/scratchpad/t.py`.
`````
