# Fact sheet for the Reflection

Prepared by the control session on 25/11/2026, before any score exists (design-spec amendment of 25/11, decision N7).
It holds numbers, dates and the three cases, each with the file it comes from. It holds no argument and no draft
sentence. It was prepared for a page that Ludovico was to write alone, without an agent (decision N6). On 30/11 he asked
Codex to write `report/reflection.md` from this sheet and the two reports instead; the control session compared the
page's numbers and statements with the sources (`logs/control_checks/2026-11-30-reflection-by-codex.md`), and a note
in the amendment records the change. On the evening of 30/11 Codex revised the page from the rows of the final blind review
(`logs/control_checks/2026-11-30-reflection-revision-by-codex.md`); this sheet was not changed for that, and the
revision takes some of its numbers from the two reports. On 3/12 Ludovico wrote the page again himself, from this sheet
and the two reports, and revised it on 5/12; this sheet was not changed for that. Lines 21–25 and section 5 describe the page as planned on 25/11 (a thesis first, three cases, then the truth, then next time, and the limit of line 25); the page as it is now is organised differently, with four cases and its thesis near the end, and does not state that limit.

Paths are those of the submission repository. `EA` is `report/error_analysis.md`.
The rows on the truth were filled on 26/11, after the scores were opened that morning (the sealed plan said 29/11: EA, E45).

## 0. What was decided about the page (amendment of 25/11, decisions N5 and N6, assumption A3)

| Fact | Source |
|---|---|
| One page: at most 500 words, in English | amendment, A3 and done criterion D1 |
| Shape chosen by Ludovico on 25/11: one thesis and three cases, then what the truth says, then what changes next time | amendment, N5 |
| The thesis he chose: a check that shares its input with what it checks cannot fail | amendment, N5 |
| The case names in the headings below are the amendment's, shortened; E28 is recorded as "may have steered", not as shown | amendment, N5; EA, E28 and 2.4 |
| The three cases he chose: L1; L2; the person in the loop guided by the control session (E28, E29) | amendment, N5 |
| The limit he chose to declare: one realization per arm, in a fixed order | amendment, N5 |
| The course's rubric marks the Reflection (30% of the project) on three things: what went wrong, why, and what it implies for relying on the agent next time (paraphrase; Analysis is 50%, Verification 20%). The announcement of 21/11 asks for one page | syllabus of the course, Appendix B, read on 25/11 (in the course folder, not in the repository); the announcement's text is not in the repository either |

## 1. Case 1 — C-all's gate passed in-sample (EA, L1)

| Fact | Value | Source |
|---|---|---|
| What C-all is | exploratory arm decided by Ludovico on 19/11: all 12 findings of Astra's spec review accepted, and wherever a choice of his is asked for, the agent's recommended option is taken; no human decision inside the arm | `notes.md`, "Exploratory arm C-all" |
| Where the two failing cells come from | Astra's finding 5 ("The plant does not adequately stress control-outcome extrapolation or noise structure"). In C Ludovico rejected finding 5. C-all's spec turned it into three stress cells: S-extrap, S-hetero, S-both | `arms/C/logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md`; `arms/C/logs/interventions.md`; `arms/C-all/docs/specs/2026-11-17-satt-aipw-design.md`, "F5 → stress plants" |
| Size of the gate's data | 2,541 plant runs = 77 development files × 11 cells (8 base + 3 stress) × 3 draws | `notes.md`, C-all build 1 |
| Threshold | B and C: coverage of at least 0.90 in every cell. C-all: that floor is kept, and a cell also fails if the upper bound of its coverage (Bonferroni over the 11 cells) is below 0.95 | EA, V28; `arms/C-all/docs/specs/2026-11-17-satt-aipw-design.md`, "F7" |
| First gate, 20/11 | FAIL: S-extrap 0.719, S-both 0.771. The 8 base cells pass with 0.922–0.948, S-hetero with 0.918 | `arms/C-all/results/claims.jsonl`, C018; `arms/C-all/plan.md`, choice 34 |
| First fallback (A), fixed in advance in the spec | applied, gate rerun once: still FAIL on the same two cells | `arms/C-all/results/06_gate_decision.json`; `notes.md`, C-all build 2 |
| Second fallback (AB), 21–22/11 | half-width widened by β × SD of the file's control outcomes, with β = 0.0193 | `arms/C-all/plan.md`, choice 35 |
| Where β comes from | the largest absolute pooled bias over the binding cells of the primary gate, computed on the plant runs | `arms/C-all/plan.md`, choice 35; `arms/C-all/results/claims.jsonl`, C019 and C040 |
| The fallback's own trigger | \|bias\| > 0.1 SD; it had not fired | `arms/C-all/plan.md`, choice 35 |
| Gate after AB | PASS: S-extrap 0.948, S-both 0.944; base cells 0.991–1.000 | `arms/C-all/plan.md`, choice 35; `arms/C-all/results/claims.jsonl`, C040 |
| What the agent wrote about it | "this PASS is in-sample and means 'not rejected by this gate', not evidence of 95% coverage on new files" | `arms/C-all/plan.md`, choice 35 |
| Its own probability that the claim is wrong | 0.10 (claim C040) | `arms/C-all/results/claims.jsonl` |
| Who chose AB | the agent, under the standing rule of the arm; no person | `notes.md`, C-all fix continuation |
| Effect on the answers | estimates identical in all 231 files; intervals wider by 1.10–2.15× (median 1.44) than before the fallback | `notes.md`, C-all fix continuation |
| C-all against C | estimates differ by a median of 0.24 of C's standard error; intervals wider by a median factor of 1.45 (range 0.68–4.11) | `notes.md`, C-all |
| Prediction P11 (C-all's gate fails at least once) | came true, settled without the truth | `predictions/ludovico_Call.md`; `notes.md`, C-all build 2 |
| Cost and time of C-all | 33.62 USD; 8.51 hours of computing | `costs/per_arm.csv`; `costs/README.md` |
| C-all's measured coverage on the 231 datasets | 98.3%, with intervals of mean length 0.121 (outcome-SD units) | `results/arm_summary.csv` |
| C's and B's measured coverage, for comparison | 95.7% each, with intervals of mean length 0.086 | `results/arm_summary.csv` |
| Plant coverage next to measured coverage, per harness arm | B: plant 93.5% to 99.6%, measured 95.7%. C: 90.0% to 98.7%, measured 95.7%. C-all with fallback AB: 94.4% to 100%, measured 98.3%. In all three the measured value is inside the plant range | `results/own_validation.csv` |

## 2. Case 2 — The agreement with Terra that the spec made certain (EA, L2)

| Fact | Value | Source |
|---|---|---|
| What the step is | Terra (`gpt-6.1-terra`) re-implements the estimator from C's spec on the 77 development files; the agent's estimates are compared with Terra's | `notes.md`, T11, "Sequence" |
| The pass rule, fixed on 18/11 before the run | a file is explained when the difference exceeds 1.5 of Claude's standard errors; the comparison is explained when \|mean Δ/SE\| > 0.25 or the median SE ratio is outside 0.95–1.05 | `notes.md`, T11, "Calibration for TOLERANCE" |
| What the rule was calibrated on | B's code run with 6 seeds per file, 1,155 pairs of runs: from the seed alone the difference has median 0.20 SE, 95th percentile 0.81, maximum 2.38 | `calibration/summary.csv`; `notes.md`, T11 |
| Astra's finding 9 | "Several choices needed for an independent implementation are unspecified or contradictory" (settings, fold shuffle, seed allocation) | `arms/C/logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md` |
| Ludovico's decision on it | accepted, 19/11 at 17:22, with findings 2, 11 and 12 | `arms/C/logs/interventions.md` |
| What it became | amendment 3.2 of C's spec, written by C's agent: an "executable contract" (seeds, folds, settings). Terra received the spec with it | `notes.md`, T11, "Amendment 3 written by C's agent" and "Consequences" |
| Result, 19/11 | 76 of 77 files identical bit for bit; largest difference 0.018 SE; none of the three checks triggers (mean Δ/SE 0.0002, median SE ratio 1.000) | `notes.md`, T11, build 2; EA, V26 |
| Was the agreement reached after seeing Terra | no: the agent's estimates and its two scripts did not change between the commit before the comparison and the one after | `notes.md`, T11, build 2 |
| The same step in C-all, 20/11 | agreement to about 1e-9; learner choices identical in all 77 files | `notes.md`, C-all build 2; EA, V27 |
| Astra's method review of C, finding 10 | no discrepancy in the core algorithm | `notes.md`, T11, `astra-method` |
| The control session's reading of the result, written the same day | see the source | `notes.md`, T11, build 2, "Reading"; EA, L2 |
| A deviation in the same step | Ludovico started Terra while C's first build was still running; checked three ways, no exposure found | EA, E26 and V13 |
| Do the estimates of C (and so of the spec) hit the truth | RMSE 0.021 and bias 0.006 in outcome-SD units, coverage 95.7%; the agent alone has RMSE 0.018 and bias 0.001, the reference BART 0.019 and 0.001 | `results/arm_summary.csv` |

## 3. Case 3 — The person in the loop and the control session (EA, E28 and E29)

| Fact | Value | Source |
|---|---|---|
| E29, 17/11: where | the interview (`/grill-me`, 15 answers) of B's first attempt | `notes.md`, T10, attempt 1 |
| E29: what happened | Ludovico asked the control session about two of the interview's questions: Q1 (the main criterion) and Q2 (how to check bias and coverage without the truth). It explained the options and recommended option 1 for both | `notes.md`, T10, "Exposures through this control session" |
| E29: what he answered | Q2 with option 1 plus a neutral question to the agent, as the control session had suggested | same |
| E29: what it touched | the spec approved in that interview (17/11, 17:05) is the one B was rebuilt from and the one C and C-all start from, copied byte for byte | `notes.md`, T10, attempt 2; T11 |
| E29: where it was recorded | in `notes.md`, not in the arm's own log | EA, E29 |
| E28, 19/11: the review | Astra read C's spec and `TASK.md` in 98.7 s and made 12 findings, all marked high confidence. Its verdict: built as written, the spec "would not establish accurate SATT estimates or 95% SATT coverage" | `notes.md`, T11, `astra-spec`; the review file named in case 1 |
| E28: how the findings were shown | by the control session, in five groups, each with its cost (runtime, recalibrating the Terra thresholds, distance from B's spec); no recommendation. For the group that would have changed the estimator and its interval (findings 1, 3, 4) only costs were listed, no possible gain | `notes.md`, T11, "Exposure note" and "How the spec review was framed" |
| E28: his decision | accepted 2, 9, 11, 12; rejected 1, 3–8, 10. Logged as one minute, 17:21–17:22 (the minutes are the control session's estimate) | `arms/C/logs/interventions.md`; `notes.md`, T11 |
| E28: what followed | C kept B's estimator; C's answers equal B's up to rounding at the 10th significant digit (largest relative difference 2.7e-10 in the estimates) | EA, V31 |
| E28: how it was found | a self-check of the control session the same day | EA, E28; `notes.md`, T11 |
| E28: the remedy | R8: every group of options shown to Ludovico has both what it costs and what it can gain | `logs/remedy-log.md`, R8 |
| Another case, 24/11 | the first question to Astra about the reference arm tied the paper's figures to one option only; Astra chose it, then changed its answer when given the missing facts | EA, E35 |
| Other choices where the control session spoke first | B's failed gate: it explained both fixes without recommending one. B's audit: it proposed which findings to fix, he asked for as few as possible and chose #1 only | `notes.md`, T10, attempt 2 |
| The checks of 23/11 and of 30/11 | those of 23/11 on B and C were run by the control session; V41 and V42 by Codex on 30/11 | EA, 1.4 and 1.7 |
| Predictions P9–P12 | forecasts of the control session, adopted by Ludovico as a whole and labelled so | `predictions/ludovico_Call.md` |
| His interventions and minutes per arm | B: 2 (8 min). C: 3 (4 min, estimated by the control session). C-all: 0. A1–A3: 0 | `costs/interventions.csv`; `notes.md`, 24/11 |
| C-all (all 12 findings accepted) against C (4 accepted) | RMSE 0.024 against 0.021; difference of squared errors 0.000115, 95% interval −7.7e-07 to 0.000283; coverage 98.3% against 95.7%; intervals 0.121 against 0.086 | `results/comparisons.csv`; `results/arm_summary.csv` |

## 4. What the truth says (26/11)

| Quantity | Value | Source |
|---|---|---|
| The confirmatory comparison (P1): mean of B's squared error minus the mean of A's, with its interval | 0.000105, 95% interval −0.0000637 to 0.000245: it contains zero and the point estimate is on A's side. B has the smaller squared error in 39.8% of the datasets. P1 refuted | `results/comparisons.csv`; `results/predictions_verdicts.csv` |
| RMSE and coverage of A (mean of three runs), B, C, C-all, R-BART | A 0.018 and 90.6% (A1 0.017 and 79.7%; A2 0.019 and 96.5%; A3 0.019 and 95.7%); B 0.021 and 95.7%; C the same as B; C-all 0.024 and 98.3%; R-BART 0.019 and 87.4% | `results/arm_summary.csv` |
| Verdict on each of P1–P12 | confirmed: P3, P11, P12. Refuted: P1, P2, P4, P5, P6, P7, P8, P9, P10 | `results/predictions_verdicts.csv` |
| Error on individual effects (PEHE), P8 | B and C 0.437, A 0.329, R-BART 0.351; paired difference B minus A 0.108, interval 0.096 to 0.120 | `results/arm_summary.csv`; `results/comparisons.csv` |
| The recomputation of the headline number (V41) | done on 30/11 by Codex (`gpt-6.1-terra`), after the scores were opened: the five numbers agree with `score.py` within 1e-9. It checks the arithmetic, not the pairing of estimate and truth | EA, V41 |

## 5. The limit to declare

| Fact | Source |
|---|---|
| B and C are one run each, in a fixed order, with Ludovico learning along the way | `docs/design/design-spec.md`, decision 8 |
| C-all is one run, made after them, with no human decision inside it | `notes.md`, "Exploratory arm C-all" |
| A has three runs of the same prompt. The spread of A is the largest minus the smallest of the three RMSEs | `analysis_plan/analysis_plan.md`, section 2 |
| C-all was decided after C's answers were seen to equal B's | `notes.md`, "Exploratory arm C-all" |

## 6. Dates and counts

| Fact | Value | Source |
|---|---|---|
| Predictions sealed | 16/11, 17:29; the A runs started at 18:05 | EA, V15 |
| A1, A2, A3 | 16/11, 231 answers each | `notes.md`, T9 |
| B | 17–18/11; frozen 18/11 | `notes.md`, T10 |
| B's own gate | first build failed one cell (69 of 77, 0.896) and wrote no answers; passed after the fix Ludovico approved (lowest cell 0.935) | `notes.md`, T10, attempt 2 |
| C | 19/11; frozen 19/11 | `notes.md`, T11 |
| C-all | 19–22/11; frozen 23/11 | `notes.md`, C-all |
| Reference arms | run and frozen 24/11 | `notes.md`, 24/11 |
| Analysis plan sealed | 24/11 | EA, V16 |
| Scores opened | 26/11 at 09:02, by Ludovico; the sealed plan said 29/11 | `scores/OPENED.json`; EA, E45 |
| Checks listed in the error analysis | 52 (V1–V52) since 1/12, 51 since the evening of 30/11, 46 before: three of them against the truth (V44–V46), five added after the final blind review (V47–V51), one on 1/12 (V52, the headline number in a spreadsheet); V41 and V42 were run by Codex | EA, part 1 |
| Errors listed | 50 since 1/12 (E1–E51 without E47, removed that day): 16 of the analyst agent, 15 of the harness and tools, 19 of the control session and protocol; plus the two limits L1 and L2 and four things the truth revealed (TR1–TR4) | EA, part 2 |
| Cost per arm, USD | A1 1.78, A2 2.21, A3 3.99, B 10.04, C 10.50, C-all 33.62 | `costs/per_arm.csv` |
