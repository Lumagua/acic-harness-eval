# Coherence of the pushed build across documents (5/12, night)

- **When:** 2026-12-05 22:27 to 2026-12-05 22:32 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 33 Bash, 2 Read.
- **Asked:** read-only reading of the pushed build (head 8103bb0) in a fresh clone; consistency of numbers, dates, ids and names across the documents, recomputed from the result files: no contradiction, three minor points.
- **What was done with it:** the control session verified the proposals it kept on the sources; Ludovico chose five (A–E), applied late on 5/12 and checked by another reader; proposals that would add analysis after the scores, rewrite the Reflection or remove a limit were not taken.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `b18807a7419996b4…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only consistency checker with a clean context. Do not edit, create or delete files. Work in the clone at /private/tmp/claude-501/s/592274572521/scratchpad/clone_final5 (a submitted student repository, commit 8103bb0).

Task: find every inconsistency BETWEEN these documents: README.md, report/analysis.md, report/error_analysis.md, report/reflection.md, report/VERIFIED.md, arms/README.md, and the result files they cite (results/arm_summary.csv, results/comparisons.csv, results/predictions_verdicts.csv, provenance/FREEZE.md, logs/model_calls.csv).

Check in particular: every number that appears in more than one place (RMSE, coverage, costs, counts of checks/errors/findings, dates, word counts); names of arms, models and sessions; dates of seals, freezes, runs and score opening; ids (P, V, E, L, TR, T, R) and what each document says they are; counts like "52 checks", "50 errors", "12 findings, 4 accepted"; claims about who did what (do not add who ran a check where documents do not say). Recompute from the CSV files where a number is derived.

Report a list: for each inconsistency, the two (or more) places with file:line and quoted text, which one the source supports, and the minimal fix. Then a list of things you checked that are consistent (briefly). Report in English.
`````

## Report

`````text
Consistency check of /private/tmp/claude-501/s/592274572521/scratchpad/clone_final5 (commit 8103bb0, read-only). I found no contradiction in any headline number, count, date, id or model name. I found three low-severity points, below. I recomputed from the CSVs, receipts and logs rather than only comparing documents against each other.

## A. Inconsistencies and weak points (all minor)

1. **Reflection cites the wrong file for the RMSE.**
   - `report/reflection.md`, line 11 (the paragraph beginning "Before the first run"): "B's RMSE was 0.021 against A's 0.018 (`results/comparisons.csv`)".
   - `results/comparisons.csv` has no RMSE column. It holds mean squared errors: `mean_x`=0.000444 for B and `mean_y`=0.000339 for A, which give 0.0211 and 0.0184 on a square root.
   - The RMSEs are in `results/arm_summary.csv` (B 0.021074; "A (mean of the three runs)" 0.018398) and in the P1 row of `results/predictions_verdicts.csv` (`pooled_rmse_B`, `pooled_rmse_A`).
   - The values are right. Only the citation is loose.
   - Fix: cite `results/arm_summary.csv`. If the page is kept as Ludovico wrote it, leave it, since the numbers are derivable.

2. **The Reflection's word count depends on the counter.**
   - `report/VERIFIED.md` says "500 words (limit 500)". The rule behind that is in `test_report_verified.py`: whitespace split, without the title line.
   - `tools/wc_sections.py`, the counter the README points to, gives 509 for the same file, because it counts the title and the four `*` bullet markers.
   - Without markers the body is 496 words.
   - The page sits exactly at its limit under one rule and 9 over under another.
   - Fix: say in `report/VERIFIED.md` which rule the 500 uses (body only, bullet markers counted), or trim a few words.

3. **The README timeline omits V52 (minor).**
   - `README.md`, the "How the work ran" table, row "30/11" lists V41 and V47. V52 (1/12) has no row.
   - The README text elsewhere names V52 correctly, and `report/error_analysis.md` dates it 1/12.
   - Fix (optional): add "1/12 spreadsheet recomputation (V52)", or leave it.

## B. Checked and consistent

**Numbers**
- **Arm table, RMSE, coverage and interval length.** README, `report/analysis.md` (section 3 and the V44/V50 rows) and `report/error_analysis.md` agree with `results/arm_summary.csv` and `results/posthoc_intervals.csv` for every arm (A1, A2, A3, A mean, B, C, C-all, R-BART, R-BART-plain, R-OLS). That covers RMSE, bias, coverage with the 95% intervals, mean interval length and PEHE (0.437 vs 0.329 vs 0.351).
- **A1 coverage.** It is 79.7% everywhere. "95.7% or more for the other agent arms" is true: the smallest value is 95.7% (A3, B and C).
- **Headline difference.** 0.000105 with interval −0.0000637 to 0.000245 appears the same in the README, `report/analysis.md`, `report/error_analysis.md` (TR2) and `results/comparisons.csv`. The implied B RMSE bounds (about 0.017 and 0.024) recompute correctly.
- **PEHE comparison.** B minus A is 0.108 with interval 0.096 to 0.120, and "33% higher" matches 32.8%.
- **P4 ratios and intervals.** 0.64 (0.41 to 1.04), 0.63 (0.40 to 1.03) and 1.48 (0.89 to 2.29) match `results/p4_contrasts.csv`.
- **P3 and P9.** The C minus B difference of 2.6e-12 and the A spread of 0.0016 match `results/predictions_verdicts.csv`. The C-all minus C difference of 0.0026 matches too.
- **Verdict counts.** There are 9 refuted and 3 confirmed (P3, P11, P12), the same in the README, `report/analysis.md` and TR4.
- **Forecasts.** Astra 14 of 22 and Fable 9 of 22 match `results/forecasts_summary.csv`, and "about 18 expected" is 0.8 × 22.
- **Plant coverage vs measured coverage.** B 93.5–99.6%, C 90.0–98.7%, C-all 94.4–100%, and the plant biases 0.003, 0.002 and 0.019, all match `results/own_validation.csv`.
- **C-all stress cells.** In `arms/C-all/results/claims.jsonl` and `arms/C-all/results/06_gate_summary_fallbackAB.txt`, S-extrap goes 0.719 to 0.948 and S-both goes 0.771 to 0.944. `report/reflection.md` ("71.9% and 77.1% to 94.8% and 94.4%"), L1 and P11 all agree.
- **Interval ratios.** The 1.44 (L1, widening before vs after) and 1.45 (median C-all vs C, per dataset) are different quantities. The 1.41 ratio of mean lengths is the "1.4" in TR3. Each document names its comparison.
- **Costs.**
  - A runs cost 1.78 to 3.99 USD, B 10.04, B-try1 4.51, C 10.50 and C-all 33.62.
  - The 2.5 to 5.6 multiple is right.
  - The unlogged amounts are 0.20 USD (B-try1) and 1.55 USD (C-all) in `costs/per_arm.csv`.
  - Interventions are B 2 counted (8 minutes) and C 3 counted (4 minutes), with none for A and C-all, as the README says.
  - V37's 11 headless runs of A, B and C plus 5 of C-all match `logs/model_calls.csv`.
- **Counts of checks and errors.**
  - The 52 checks split 28 process, 11 independent, 8 recompute, 1 gate and 4 against the truth. I expanded the id ranges and they cover V1–V52 exactly once.
  - The 50 errors split 16 analyst, 15 harness and tools, 19 control session and protocol. That is E1–E51 minus the removed E47. The entries that matter most number 7, and the 106 rows equal 52+50+4 (the four TR rows).
- **Findings counts.** 12 findings on C's spec, 4 accepted and 8 rejected. The 3 rejected that would have changed the estimator are findings 1, 3 and 4. B has 13, C 17 and C-all 14 audit findings, and the method reviews have 10 and 10, as in V29, V30 and `report/analysis.md`. The residual "25" is 27 minus 2 fixed. The decisions file's "44 audit findings and 20 of the method review" equals 13+17+14 and 10+10.
- **Reviewer-quality counts.** "17 of 71", "9 of 58" and "8 of 123" are the same in `report/analysis.md`, E43 and `report/VERIFIED.md`, and the breakdown 3+8+1+5 = 17 holds.
- **V51 rows.** Astra 25 and Fable 42 give 67 rows. 14 gaps flagged by both plus 44 by one make 58. The 14 join 16 of Astra's rows and 15 of Fable's.
- **Recompute receipts.** Receipt `recompute` shows a largest difference of 2.78e-17 (V41). Receipt `recompute-from-answers` shows 2.4e-16 for C-all (V47), with its tests 4 of 4. `posthoc-intervals-tests` is 5 of 5, `analysis-tests` is 81 of 81, `prereg-check-tests` is 23 of 23 and `score-tests` is 18 of 18 then 20 of 20. `tests-pytest-modules` is 12 passed, matching "12 tests" and the 10 scripts plus 2 pytest modules (12 `test_*.py` files).
- **Truth distribution.** The median 0.668 and IQR 0.552–0.763 of the 231 measurement datasets recompute from `scores/A1/datasets.csv`.
- **Paper's reference numbers.** `baseline/agreed.csv` supports "coverage 0.81 to 0.88" for the plain BART variants, RMSE about 0.02, interval about 0.04 and linear model 0.14.
- **Arm A's own checks.** The 17 of 18 (A1), 11 of 12 (A2) and 0.967 on 30 datasets (A3), plus the A1 phrase "fits anything from about 0.73 to 1.0", match the arm reports (TR1).
- **Word counts.** The analysis is 2,992 words by `tools/wc_sections.py` and the test rule, matching `report/VERIFIED.md`.
- **sha256 values.** The head-table values for the four documents match the files actually shipped.

**Dates and freezes**
- **Seals and freezes.**
  - P1–P8 and the two models' forecasts were sealed 16/11 17:29 (`fb4dc4f`) and the A runs started 18:05 local. The prompt filename timestamp is 17:05 UTC.
  - P9–P12 were sealed 19/11 22:20 (`f47388e`), after C's freeze at 21:49 and before C-all's folder at 22:34.
  - The plan was sealed 24/11 14:49 (`1d56e67`). The R arms were frozen at 16:47. The freezes are A1–A3 16/11, B 18/11 08:37, C 19/11 21:49, C-all 22/11 07:36 and B-try1 17/11. README, `report/analysis.md`, V15, V16 and `provenance/FREEZE.md` all agree.
- **Opening of the scores.** It was 26/11, three days before 29/11. FREEZE gives 09:02:43 and the `score` receipt and `t13_log` match.
- **GitHub record.** Ten branch creations on 24/11 at 14:32–14:34 UTC match V20, and the pushes cover the R freeze.

**Names, models and sessions**
- The seven control sessions have the same dates and models in the README, in the end note of `report/error_analysis.md` and in `logs/model_calls.csv`, by session id.
- The five side sessions on 4–5/12 and the sixth side session (Fable 5.2, then Opus 5.5) have matching reader counts: 6 Sonnet and 4 Haiku in the first round, then 5 readers, and 5 of 7 proposals chosen in the second round.
- The 14 small changes are consistent in `report/VERIFIED.md` and `logs/model_calls.csv`.
- Codex model names are consistent: Astra reviews, Terra re-implements and wrote `recompute_headline.py`, Sol probes.
- The forecast models are `claude-fable-5-1` and `gpt-6-astra`. The final blind review used Astra and Fable 5.2.

**Ids**
- P1–P12, V, E, L, TR, T and R are used the same way everywhere. Every E, V and R id cited in the README and `report/analysis.md` exists. The R10–R12 guard proposals in the README match E40 and `logs/model_calls.csv`.

**`arms/README.md` against the repository**
- The prompt files exist and `arm_B_audit.md` is byte-identical to `arm_C_audit.md`.
- `mistakes.md` is the empty template in A1, A2, A3 and B-try1, and `plan.md` is the unfilled template in the A arms.
- B-try1 has no answers folder.
- The R arms have `run_log.csv` and `session_info.txt`.

**Who did what**
- The documents claim no check was run by anyone beyond what the receipts and `logs/model_calls.csv` show. V41 and V42 are Codex Terra on 30/11, V47 and V50 are the control session (fifth, Fable 5.2), and V52's by-sample reading is Ludovico's own account.

**Two things that look like conflicts but are not**
- The 5.0e-10 in `report/analysis.md` (absolute difference of the estimates, `results/headline.json` 4.99e-10) and the 2.7e-10 / 5.0e-10 in V31 (relative differences, the latter on the individual effects) are different quantities, as `notes.md` line 1526 says. The shared "5.0e-10" is only a coincidence of rounding.
- `report/VERIFIED.md` says the Reflection's earlier page was written by Codex on 30/11, while the README says Ludovico wrote it on 3/12. Both are true of different versions. `report/VERIFIED.md` records that the README's two lines were kept at his decision.
`````
