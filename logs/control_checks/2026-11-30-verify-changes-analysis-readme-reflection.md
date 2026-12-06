# Source check of the changes of 30/11 in the analysis and the README, and of the revised Reflection

- **When:** 2026-11-30 20:40 to 2026-11-30 20:46 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `dfe8c4ec`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 53 Bash, 3 Read.
- **Used for:** the text changed on 30/11, after the final blind review, in `report/analysis.md` and `README.md`
  (every added or changed statement, from `git diff`), and the whole of `report/reflection.md` as revised by Codex.
  74 statements or groups of table cells. **Every number agrees with the result files.** Not fully supported:
  in the analysis, the two sentences of "What this answers" (stronger: only the reference BART is not separated, and
  the arms also differ on individual effects) and a parenthesis that listed the forecast quantities incompletely;
  in the README, one statement that was wrong when the reader read it (the table said the changes of 30/11 were
  listed in `report/VERIFIED.md`, which had not been updated yet), one stronger than the design spec (the spec does
  not say who allowed Codex) and "with their tests" for a script that has none; in the Reflection, one wording
  narrower than the analysis's ("the three that would have changed the estimator") and the "next time" intentions,
  which no file attributes to Ludovico and which he has not read.
- **What was done with it:** the analysis and the README were corrected with the reader's facts, and
  `report/VERIFIED.md` was updated; the analysis stays at 2,499 words. **The corrections were not checked again.** The
  Reflection was not changed: it is Codex's text, and the two points are listed for Ludovico's reading.
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `147f7b667d8f9e53…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are an independent source checker. Write your report in English.

**Setting.** The repository `/Users/monacelli/Documents/acic-eval` holds a student's project: an experiment that compares AI-agent pipelines ("arms" A1–A3, B, C, C-all, and reference arms R-BART, R-BART-plain, R-OLS) on a causal-inference benchmark. Three of the documents that will be handed in were changed today (30/11/2026) after two blind reviewers listed gaps: `report/analysis.md`, `README.md` and `report/reflection.md`. You did not write them. Your job is to check the changed text against its sources, statement by statement.

**You are strictly read-only.** Do not create, edit, move or delete any file anywhere. Do not run git commands that change anything. Do not run long computations (nothing over a minute) and no script that writes files (so do NOT run `posthoc_intervals.py`, `provenance/export_history.py`, `model_calls_index.py`, `score.py`). `python3 tools/wc_sections.py report/analysis.md` only reads and may be run. Reading files, `git diff`, `git log`, `git show`, `grep`, and short read-only Python one-liners on CSV/JSON files are fine. In this shell `ls` needs a path (write `/bin/ls <dir>`), and in zsh never write `"$var:text"` (write `"${var}:text"`).

**What to check.**
- `git -C /Users/monacelli/Documents/acic-eval diff HEAD -- report/analysis.md README.md` shows exactly what changed in those two files (the committed version is the text before today). Check every added or changed statement, number, file name, date and attribution.
- `report/reflection.md` was rewritten by another model (Codex) from a prompt (`prompts/reflection_codex_revision.md`); check every statement and number of the page, and the line of attribution under it.

**Where the sources are.**
- `results/` (start from `results/report_tables.md`; `comparisons.csv`, `arm_summary.csv`, `predictions_verdicts.csv`, `p4_contrasts.csv`, `headline.json`, `forecasts_check.csv`, `forecasts_summary.csv`, `own_validation.csv`, and today's `posthoc_intervals.csv`), `scores/`, `costs/`;
- `analysis_plan/analysis_plan.md` (sealed rules), `predictions/ludovico.md`, `predictions/ludovico_Call.md`;
- `report/error_analysis.md` (as it is now: the analysis, the README and the Reflection cite its rows V1–V51, E1–E51, L1, L2, TR1–TR4 — check that each cited row says what the citing sentence claims);
- `score.py`, `analysis.py`, `generate.R`, `TASK.md`, `seeds.json`; today's scripts `recompute_from_answers.py`, `posthoc_intervals.py`, `provenance/check_regeneration.py`, `provenance/export_history.py` and their outputs (`provenance/truth_units_sha256.csv`, `provenance/original_history/`), `logs/reruns/2026-11-30/`, and the receipts in `logs/verifiche/` (`recompute-from-answers`, `posthoc-intervals`, `regeneration-r423` and the two `-tests`);
- the paper: `paper/dorie2019_arxiv1707.02641.pdf` (use `pdftotext -layout <pdf> -` and search; section 4.1 is cited for ignorability and overlap);
- `docs/design/design-spec.md` and its amendment `docs/design/design-spec-amendment-2026-11-25.md`; `notes.md` (the project's log, long: search it); `logs/model_calls.csv`;
- the arms' own repositories, read-only, in `~/acic-arms/<arm>/` (each has `results/report.md`, `src/`, `plan.md`); B's plant check is in `~/acic-arms/B/results/06_gate_failure.md`, `06c_gate_by_draw.csv`, `06c_gate_pooled.csv`;
- the records of today's reviews in `logs/control_checks/2026-11-30-*.md`.

**Points that need particular care.**
1. Every number in the analysis and in the README against the result files, rounded as the tables round: in particular the new table of coverage intervals; "an RMSE of B of about 0.017 or 0.024 against A's 0.018" (stated as arithmetic on the two ends of the stored interval: redo it from `results/comparisons.csv`, where `mean_y` is A's mean squared error); "0.018398 and 0.018411"; "above C's by 0.0026 … spread (0.0016)"; "−7.7e-07 to 0.000283"; "1.41" and "1.45"; the P4 intervals; "5.0e-10"; "22 numeric forecasts", "14" and "9".
2. The seven paired comparisons named in section 3 of the analysis against `results/comparisons.csv`: are they exactly those whose interval contains zero, and do the four against the linear reference all exclude zero?
3. The sentences on identification (analysis section 2 and the limits): what `generate.R`, the package's generator and the paper actually say; whether "overlap is enforced for the treated" and "section 4.1" are right.
4. The table of P9–P12 against `predictions/ludovico_Call.md` and the sealed rules; the sentence on when the rules were sealed and what was known then (commit `1d56e67`; `notes.md`).
5. The new descriptions of how each arm produces its individual effects (arms table) and the sentences on PEHE (its definition in `score.py`; A2 "built its unit effects from the observed outcome"; "C-all's PEHE equals C's in the mean only").
6. The bullet "B stopped at its own check" against B's files.
7. The limits and the paragraph "What this answers": is any sentence stronger than the numbers allow? In particular "cannot be told apart from a reference script on accuracy" and "no check made before the truth showed which".
8. The third column of the protocol table ("Did it flag a problem before the truth?"): each cell against the error analysis.
9. In the README: the paragraph "How this relates to the course's brief" against `docs/design/design-spec.md` (what the repository does and does not record; it must not claim a written agreement); the sentence on which predictions were sealed when; the paragraph on what a clone does not hold (R 4.2.3, the two lists of hashes, what was and was not tried); the map rows that were added (do the paths exist?); the table "Who wrote what" and the paragraph on the five control sessions (against `logs/model_calls.csv`).
10. The Reflection: each sentence against `report/error_analysis.md` and `report/analysis.md` as they are now, and the row ids it cites in brackets (L1, L2, E28, E29, TR1, TR2, V41, V47, E17, E43): does each row carry what the sentence says? Count the words of the page (title and the last attribution line excluded): the limit is 500. Is anything stated more strongly than the sources allow, or as the student's reason or feeling without a source?
11. The word count of the analysis with `python3 tools/wc_sections.py report/analysis.md` (limit: 2,500 words, table rows excluded).
12. Contradictions between the three files and `report/error_analysis.md` on the same quantity or date.

**Output format.**
First a table with one row per statement or group of table cells checked: `#`, `file and place`, `statement (shortened)`, `verdict` (OK / STRONGER than the source / WRONG / NO SOURCE FOUND), `source` (path and line or field), `note` (for anything not OK: what the source says, with the exact numbers). Then a section "To correct", listing only the items that are not OK, most serious first, each with the fact that should replace it (facts, not rewritten sentences). Then "Counts" per file (statements checked, OK, stronger, wrong, no source). Then "Not checked", saying what you could not verify and why.

Be exact: OK means you opened the source and it says so. Do not mark OK from plausibility.
`````

## Report

`````text
SOURCE CHECK, 30/11/2026. I changed nothing in the repository. I ran `git diff`, `grep`, `pdftotext`, short read-only Python on the CSV files, and `tools/wc_sections.py`.

Verdicts: OK / STRONGER / WRONG / NS (no source found). `EA` = report/error_analysis.md, `CMP` = results/comparisons.csv, `PH` = results/posthoc_intervals.csv.

## Table

| # | File and place | Statement (shortened) | Verdict | Source | Note |
|---|---|---|---|---|---|
| 1 | analysis, header | 1–2 written 25/11; clause on date 26/11; plan said 29/11 (E45); 30/11 changes (V51); intervals not in plan (E48) | OK | EA E45, V51, E48 | rows say this |
| 2 | analysis §1 | P9–P12 adopted unchanged; sealed 19/11 before C-all, when A, B, C existed | OK | predictions/ludovico_Call.md header; EA V15; `git log`: f47388e = 2026-11-19 22:20; C-all folder 22:34 (notes.md) | |
| 3 | analysis §1, P9–P12 table | the four "refuted if" cells | OK | predictions/ludovico_Call.md; analysis_plan.md lines 86–89 | P11's "first run" = file's "passes at the first run"; plan: settled in build 2 |
| 4 | analysis §1 | rules sealed 24/11 after every agent arm was frozen, when C = B and C-all's check had failed was known | OK | `git log`: 1d56e67 = 2026-11-24 14:49; notes.md (C-all tag 23/11; "C-all build 2" gate FAIL; "C = B" 19/11); EA V15, V16 | |
| 5 | analysis §2 | treatment depends only on covariates; ignorability throughout; overlap enforced for the treated; "section 4.1" | OK | paper §4.1 "We assumed ignorability throughout" and "Overlap for the inferential group"; `body(aciccomp2016::dgp_2016)`: `z <- rbinom(..., p.score)`, p.score from x; generate.R | the paper also says "enforced for the treatment observations" in the knobs section, which is not 4.1; the 4.1 text on overlap is the "inferential group" paragraph (counterfactuals exist for all treated), which supports the claim |
| 6 | analysis §2 | task sheet tells the agent to assume no unmeasured confounding | OK | TASK.md line 9 | |
| 7 | analysis §2 | dev and measurement datasets share rows and settings, only seed differs | OK | generate.R (same `input_2016`, `p$dev` vs `p$measure`) | |
| 8 | analysis §2 arms table, A1–A3 | individual effects: A1, A3 = difference of two predicted means; A2 = observed outcome minus predicted other | OK | ~/acic-arms/A1 report l.38,50; A3 l.25,57; A2 l.32–33,67 | |
| 9 | analysis §2 arms table, B | interview/spec are B-try1's; B built again; effects = two boosted regressions, treated and controls | OK | EA E17; ~/acic-arms/B/src/aipw.py l.60–83 (T-learner mu1−mu0), B report l.22 | |
| 10 | analysis §2 bullet 1 | B's check: planted data, ≥90% in each of 8 cells + placebo; one cell 0.896; no answers; first fix approved; pooled; weaker than a first pass | OK | B results/06_gate_failure.md; 06c_gate_pooled.csv (placebo 0.974, lowest cell 0.935); EA 1.4 | |
| 11 | analysis §2 bullet 2 | C's answers equal B's to the 10th digit; 12 findings, 4 accepted, 8 rejected; three would change estimator, interval or diagnostics | OK | EA V29–V31, E28; max abs diff of estimates 4.99e-10 (my recompute from scores/B, scores/C) | |
| 12 | analysis §2 bullet 3 | C-all passed only in-sample; median 0.24 of C's SE; interval-length ratio median 1.45 | OK | EA L1; notes.md l.433 (0.24) and l.476 (1.45) | |
| 13 | analysis §2 Measures | RMSE 0.018398 and 0.018411 | OK | arm_summary.csv (A mean 0.018398; rmse_pooled 0.018410502); P1 `pooled_rmse_A` 0.018410502 | |
| 14 | analysis §2 | PEHE definition: RMS difference over all units vs realised difference of the two potential outcomes, noise included; SD units; averaged | OK | score.py l.65–80, 130–134 (`pehe_raw/sd_y`); paper §"Precision in Estimation…" | |
| 15 | analysis §3 | B minus A 0.000105 [−0.0000637, 0.000245]; rule asked interval entirely below zero | OK | CMP row 1; analysis_plan P1 | |
| 16 | analysis §3 | "RMSE of B about 0.017 or 0.024 against A's 0.018" | OK | CMP: mean_y 0.00033895 = A's MSE; +(−6.37e-5) → RMSE 0.0166; +0.000245 → 0.0242; A 0.0184 | |
| 17 | analysis §3 | seven paired comparisons whose interval contains zero are exactly: B/A, C/B, C-all/C, A/R-BART, B/R-BART, C/R-BART, C-all/R-BART; four vs R-OLS exclude zero | OK | CMP | C-all/C lower end −7.7e-07; nothing else non-OLS (and the PEHE row is separate) |
| 18 | analysis §3 | coverage interval table, 7 rows | OK | PH: A1 .7403/.8485, A2 .9394/.9870, A3 .9307/.9784, A mean .8759/.9336, B=C .9221/.9827, C-all .9654/.9957, R-BART .8225/.9221 | all round as printed (R-BART lower .8225 → 82.3) |
| 19 | analysis §3 | "one run below 95%, two compatible, B compatible; P2's 90% inside A-mean interval; rule refutes P2 on the value" | OK | PH; analysis_plan P2 | |
| 20 | analysis §3 | bootstrap: 77 settings, one arm at a time | OK | posthoc_intervals.py docstring; receipts `posthoc-intervals` and `-tests` (5 of 5) | |
| 21 | analysis §3 PEHE | A2 0.284 (unit effects from observed outcome); A1, A3 level with R-BART 0.351; "C-all's PEHE equals C's in the mean only" | OK | arm_summary.csv; my recompute from scores/C, scores/C-all: per-dataset PEHE differs (mean abs 0.0082, max 0.107), means 0.43667 vs 0.43666 | no EA/notes row says this; supported by the score files |
| 22 | analysis §3 P4 | ratios 0.64/0.63, intervals 0.41–1.04, 0.40–1.03; 1.48 (0.89–2.29) | OK | p4_contrasts.csv (pooled A1..C) | |
| 23 | analysis §3 second lab | 5.0e-10; 0.0026 vs spread 0.0016; 1.41×; −7.7e-07 to 0.000283 | OK | headline.json 4.986e-10; P9 verdict (diff 0.0025675, spread 0.0016267); 0.12108/0.08584 = 1.4106; CMP | |
| 24 | analysis §3 | "differs from C in three things at once…" | OK | notes.md C-all rules; EA L1 | |
| 25 | analysis §3 | P11 numbers 0.719 and 0.771 in second build | OK | notes.md l.427 | |
| 26 | analysis §3 | 22 numeric forecasts each; 14 Astra, 9 Fable inside | OK | forecasts_check.csv (22+22; 23 True split 14/9), forecasts_summary.csv | the parenthetical "(errors, coverage and failure rates, some differences and ratios)" leaves out PEHE (both) and interval lengths (Fable); minor |
| 27 | analysis limits 3 | "data grant identification…; results extend to new seeds of same 77 settings on same rows" | OK | #5–7 | |
| 28 | analysis limits 5 | B-try1 read the name once in a README; spec does not contain it; control session had seen A1's method before the interview (E19, E21) | OK | EA E19, E21; grep for ACIC/Dorie in ~/acic-arms/B/docs returned nothing; notes.md l.122 | "once" is not stated as a count; notes say the agent "read README.md" |
| 29 | analysis limits 6–7 | rules sealed after answers existed (V15); scores opened 26/11 (E45); headline recomputed twice by models (V41, V47, E47) | OK | EA rows | |
| 30 | analysis, "What this answers" | "the pipelines the agent built, alone or in the harness, cannot be told apart from a reference script on accuracy" | STRONGER | CMP | Only the reference BART is not separated (A, B, C, C-all vs R-BART all contain zero). The linear reference script IS separated (4 intervals exclude zero, about −0.0153 to −0.0236). Also "cannot be told apart" is not equivalence: B vs R-BART interval −0.000179 to 0.000243 (B's MSE allowed 0.000195 to 0.000617, RMSE about 0.014 to 0.025) |
| 31 | analysis, "What this answers" | "What differed was the interval" | STRONGER | CMP P8 row; arm_summary.csv | Individual effects also differed (B, C vs A: PEHE 0.437 vs 0.329, interval 0.096 to 0.120 excludes zero; exploratory), as did cost and bias (0.006 vs 0.001) |
| 32 | analysis, "What this answers" | "one of the three runs of the agent alone covered too little, and no check made before the truth showed which" | OK | EA TR1 (A1 74.0–84.8; own checks "None … showed A1's shortfall") | |
| 33 | analysis protocol table col. 3 | row 1 "yes: B failed once, C-all twice" | OK | EA V28, L1; notes.md l.427–429 (primary FAIL + fallback A FAIL, then AB passes) | |
| 34 | analysis protocol table col. 3 | row 2 "no" (R-BART) | OK | EA 2.4 last bullet; notes.md l.537 (correlation 0.998) | |
| 35 | analysis protocol table col. 3 | row 3 "no: which run was right needed the truth" | OK | EA TR1 | |
| 36 | analysis protocol table col. 3 | row 4 "in part" (agent declared in-sample pass; cost needed truth) | OK | EA L1, TR3 | |
| 37 | analysis protocol table col. 3 | row 5 "yes" (17 of 71; E43) | OK | EA E43 | |
| 38 | analysis protocol table | plant range 93.5–99.6, measured 95.7, "as in C and C-all" | OK | results/own_validation.csv (C 0.9004–0.987; C-all 0.944–1.0; all inside) | |
| 39 | analysis §3 cost, "Context from paper" (unchanged) | – | OK (not re-checked in depth) | costs/per_arm.csv: A 1.783 / 2.208 / 3.995, B 10.039, C 10.502, C-all 33.618; interventions.csv | |
| 40 | analysis, citations | V8–V12, V15–V19, V26, V31, V41, V46, V47, V51, E19, E21, E28, E29, E43, E45, E47, E48, L1, L2 | OK | EA | each row says what the sentence claims |
| 41 | analysis, word count | limit 2,500, tables excluded | OK | `tools/wc_sections.py`: 2,499 | one word to spare; any addition breaks it |
| 42 | README, header | version of 30/11, V51 in the same file | OK | EA V51 | |
| 43 | README, "predictions sealed" | P1–P8 before first run; P9–P12 control session's, adopted, before C-all, when A, B, C existed; plan sealed before any score | OK | EA V15, V16; #2, #4 | |
| 44 | README, "How this relates to the brief" | brief gives each student a dataset and OpenCode over four sessions; B vs A is the brief's workflow vs agent alone | OK | ~/Documents/Data_Science/20595-…/fonti/Individual-AI-Project-Brief.pdf ("You get one dataset and a free AI agent, OpenCode. Over four sessions…"); design-spec l.125 | the brief is not in the repository either |
| 45 | README, same paragraph | "design spec records the last two [dataset, Codex] as he reported them on 12/11 (New facts)" | STRONGER (minor) | design-spec l.25–28 | Spec attributes only the dataset to "the instructor in class, as reported by Ludovico on 12/11". "Codex is allowed and runs on the ChatGPT Edu account" has no attribution or date there; the "reported by Ludovico 12/11" for Codex is in the course folder's README (outside the repository) |
| 46 | README, same paragraph | nothing in the repository records the OpenCode change; no written confirmation | OK | grep "OpenCode" in repo: only logs/control_checks review files; design spec; amendment l.43, l.169 | |
| 47 | README headline | "does not separate…; refuted; allows small advantage of B and larger disadvantage; B one frozen run" | OK | #15–16 | |
| 48 | README headline table | coverage intervals, RMSE, lengths | OK | PH, arm_summary.csv | |
| 49 | README headline | three confirmed: P3, P11, P12 | OK | predictions_verdicts.csv | |
| 50 | README reproduce | `recompute_from_answers.py` starts from answers and truth, joins by id, recomputes headline, interval, RMSE and coverage, no scorer; test shows it fails on a wrong truth | OK | EA V47; receipts `recompute-from-answers` (agrees within 1e-9) and `-tests` (4 of 4) | |
| 51 | README "what a clone does not hold" | R 4.2.3, aciccomp2016 0.1.0; R 4.4.0 gives other data (E49); two hash lists; `check_regeneration.py <folder>`; regeneration identical on 30/11 (V48); scoring individual effects from regenerated truth not tried | OK | logs/reruns/2026-11-30/regeneration_R423_log.txt, `_R440_check.txt` (identical 0 of 77/231/308, DIFFERENT); receipt `regeneration-r423` (exit 0, "REGENERATION IDENTICAL"); provenance/truth_units_sha256.csv (308 rows); build_repo.py l.339, 404–413; check_regeneration.py docstring | `provenance/agent_data_sha256.csv` and `FREEZE.md` do not exist in this working tree; `provenance/build_repo.py` writes them into the built submission tree (l.339, 435), which I did not build |
| 52 | README, map rows added | `logs/reruns/`, `provenance/original_history/`, `check_regeneration.py`, `truth_units_sha256.csv`, `posthoc_intervals.py`, `recompute_*`, `tools/`, `prompts/reflection_codex.md` / `final_review.md` | OK | paths exist | |
| 53 | README, map row | "`recompute_headline.py`, `recompute_from_answers.py`, `posthoc_intervals.py` … with their tests" | STRONGER (minor) | no `test_recompute_headline.py` exists | tests exist for the other two only (`test_recompute_from_answers.py`, `test_posthoc_intervals.py`) |
| 54 | README, map | `provenance/original_history/` holds commit logs with times, no author, and the GitHub activity export | OK | dir listing: acic-eval.tsv, arm-*.tsv, github_activity_private_repo.json (branch_creation 2026-11-24T14:32–14:33Z …) | |
| 55 | README, Who wrote what (analysis, error_analysis, README rows) | authors by control session (4th, 5th; 3rd–5th); checked by | OK / NS for the exact split | logs/model_calls.csv rows; EA "Who is who" | error_analysis authorship by "third, fourth and fifth" is consistent with the sessions listed but no row says who wrote which part |
| 56 | README, Who wrote what, analysis and README rows | "the changes of 30/11 are listed in `report/VERIFIED.md` with what was checked" | WRONG (as the file stands) | report/VERIFIED.md | The rows for analysis.md and README.md carry only the earlier 30/11 note (V41/V42 reworded). The post-review changes are not listed. The analysis row still says 2,115 words (now 2,499) and the old sha256. The reflection row still says 438 words and describes only the first version. `test_report_verified.py` will fail until the rows are updated; I did not run it |
| 57 | README, five control sessions | 1–2 on Opus 5.5 (16–24/11); 3rd Opus then Fable on 24/11; 4th (24–30/11) and 5th (from 30/11) on Fable 5.2 | OK | logs/model_calls.csv, group "control session" | |
| 58 | README, Reflection row | written by Codex terra on 30/11; first version approved same day; revision on the evening of 30/11; Ludovico has not read it; records exist | OK | logs/control_checks/2026-11-30-reflection-revision-by-codex.md (20:36–20:38 UTC, `gpt-6.1-terra`, "Not done: Ludovico's reading"); git log 52b7039; prior record file exists | the page equals the answer in the record, byte for byte |
| 59 | README, "What is not in this repository" | original histories' logs and GitHub record now in provenance/original_history | OK | #54 | |
| 60 | Reflection p.1 | thesis: check independent only as far as nothing shared; tuning on check data vs implementing a shared spec | OK | EA L1, L2, 2.4 | |
| 61 | Reflection p.3 | C-all: check on planted data, stress cases, failed, planned fallback failed, widened by constant from same data, passed on those data (L1) | OK | EA L1, V28 | |
| 62 | Reflection p.4 | C: second lab wrote from a spec fixing seeds, splits, settings; 76 of 77 bit for bit (L2) | OK | EA L2, V26 | |
| 63 | Reflection p.5 | followed control session's recommendation on checking bias and coverage without truth (E29) | OK | EA E29 | |
| 64 | Reflection p.5 | 12 findings; rejected "the three that would have changed the estimator" after seeing costs, no gains (E28) | STRONGER (minor) | EA E28, analysis §2 | Analysis says the three would have changed "the estimator, its interval or its diagnostics" (E28: "the group that would have changed the estimator"); costs only is right |
| 65 | Reflection p.6 | prediction refuted by its rule; interval includes zero, allows either arm better (TR2); not evidence of no benefit; one frozen run | OK | EA TR2; CMP | |
| 66 | Reflection p.6 | "The design cannot say why: estimator, process and person all differed at once" | OK (derived) | analysis §2 arms table (A: BART, one prompt; B: AIPW, harness, Ludovico) | no row states it in these words (the "three things at once" sentence in analysis is about C-all vs C) |
| 67 | Reflection p.7 | first recomputation began from scorer's files, later one from answers and truth incl. pairing; both agreed; models ran both; "I have not independently checked them myself" | OK | EA V41, V47, 1.6 | |
| 68 | Reflection p.8 | agent alone "cost a fraction as much", no intervention, not separable on accuracy | OK, with caveat | costs/per_arm.csv; interventions.csv | per run: A 1.78–3.99 USD vs B 10.04; the three A runs together cost 7.98 USD, and the interview is in B-try1 (4.51) |
| 69 | Reflection p.8 | one run covered too little; "its own checks did not identify which run" (TR1) | OK | EA TR1 (after E51) | |
| 70 | Reflection p.8 | "Next time I would consider its estimates, but would not accept its intervals without an independent coverage check; reserve fresh data…; decide findings with gains and costs; perform my assigned checks myself" | NS | none | the student's stated intentions. The prompt gave them to Codex (point 3, 6); no file records Ludovico holding them. He has not read the revision. R8 (EA E28) does record the "gains and costs" rule |
| 71 | Reflection p.9 | leaves out errors in harness, tools, model-written reports (E17, E43); B, C one run, fixed order, "while I was learning"; C-all one later run, no human decision | OK | EA E17, E43, 2.4; analysis limits | "while I was learning" is analysis wording |
| 72 | Reflection, ids | L1, L2, E28, E29, TR1, TR2, V41, V47, E17, E43 | OK | EA | each carries what the sentence says |
| 73 | Reflection, word count | ≤ 500, title and last line excluded | OK | `sed -n 3,19p report/reflection.md \| wc -w` = 493 | Codex's own count 494 |
| 74 | Reflection, attribution line | Terra, 30/11, "from docs/reflection_facts.md, error_analysis, analysis"; revised evening of 30/11 at Ludovico's request after two models read blind; Ludovico has not read it | OK | revision record (the prompt also had the decisions file among its five inputs, which the line does not list) | |
| 75 | Contradictions, three files vs EA | same quantity or date | none found | EA V15/V16/V44–V50, TR1–TR4, E45–E48 | numbers, dates (26/11, 24/11, 19/11) and session counts agree |

## To correct (most serious first)

1. **README, who-wrote-what table, analysis and README rows** (and the lines on the Reflection): "listed in `report/VERIFIED.md`" is false for the post-review changes. VERIFIED.md still gives analysis 2,115 words and a stale hash, and the reflection at 438 words (first version only). Update the rows (words now 2,499 for the analysis, 493 for the Reflection, today's changes, "not checked by a reader") or reword the README.
2. **Analysis, "What this answers", sentence 1.** Facts: only the reference BART is not separated from A, B, C and C-all on squared error (all five intervals contain zero). The linear reference is separated from all four (about −0.0153 to −0.0236). The intervals are wide (B vs R-BART: −0.000179 to 0.000243), so "cannot be told apart" is not equivalence.
3. **Analysis, "What this answers", sentence 2.** Facts: on individual effects B and C differ from A (PEHE 0.437 vs 0.329, interval 0.096 to 0.120, exploratory). Cost and bias also differ. The interval length and coverage are not the only differences.
4. **README, brief paragraph.** The design spec attributes only the dataset change to Ludovico's report of 12/11. "Codex is allowed" has no attribution or date there. The attribution for Codex is in the course folder's README, which is outside the repository.
5. **README map row.** Tests exist for `recompute_from_answers.py` and `posthoc_intervals.py`, not for `recompute_headline.py`.
6. **Reflection p.5.** The three findings would have changed the estimator, its interval or its diagnostics (analysis §2). Costs only were shown (E28).
7. **Reflection p.8.** The next-time intentions have no source naming Ludovico as the holder, and he has not read the revision. Keep them flagged for his reading. Per-run cost: the three A runs together cost 7.98 USD vs B's 10.04 USD, and the interview cost sits in B-try1 (4.51 USD).
8. **Analysis, forecasts parenthetical.** Add PEHE (both models) and interval length (Fable) to the list of forecast quantities, or drop the parenthesis.
9. **Analysis word count.** 2,499 against a limit of 2,500. Any added word breaks it.

## Counts (statements or groups checked)

- **analysis.md**: 41 groups. 36 OK (including 1 OK with a caveat), 2 STRONGER (#30, #31), 0 WRONG, 0 NS. Rows #26 and #28 are OK with minor notes. The word count is in the OK total.
- **README.md**: 18 groups. 14 OK, 2 STRONGER (minor: #45, #53), 1 WRONG (#56), 1 partly NS (#55, who wrote which part of error_analysis).
- **reflection.md**: 15 groups. 12 OK (2 with caveats), 1 STRONGER (minor, #64), 1 NS (#70), 1 OK derived (#66).

## Not checked

- **Not rebuilt or run:** I did not build the submission tree, so `provenance/agent_data_sha256.csv`, `FREEZE.md`, `arms/` and `harness/` could not be seen. They are made by `provenance/build_repo.py`. I also did not run `test_report_verified.py` or any script that writes files.
- **Not recomputed:**
  - The RMSE intervals in `PH` (only the coverage intervals were compared).
  - The R-BART-plain interval in V50.
  - The paper-context numbers in `baseline/agreed.csv`.
  - The 0.998 correlation (read in notes.md only).
  - The E49 details (66 of 308, 19 datasets, 0.0098), which no checked file cites.
- **Not verified independently:** the rows of EA outside those the three files cite; the content of `docs/reflection_facts.md`; the course folder's README beyond the lines quoted; the count of ten GitHub branch creations.
- **Not run:** `score.py` and `analysis.py`; I used the stored CSVs plus a read-only recomputation from `scores/{B,C,C-all}/datasets.csv`.
- **Reflection:** I could not tell from any file whether Ludovico holds the "next time" stance.
`````

*5/12/2026, at Ludovico's request: in this file the surname of the course's instructor was replaced by "the instructor" (1 place); no other word was changed and no line above moved. The text as it was is in this repository's history, which goes to the private history repository.*
