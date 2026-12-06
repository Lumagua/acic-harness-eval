# Source check of the changes of 30/11 in the error analysis

- **When:** 2026-11-30 20:40 to 2026-11-30 20:48 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `dfe8c4ec`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 97 Bash, 1 Read, 1 bash.
- **Used for:** the text changed on 30/11 in `report/error_analysis.md` after the final blind review (every added or
  changed statement, from `git diff`): 67 groups, about 120 statements, among them the 31 cells of the new column
  "Cause". **Every number of the new checks V47 to V50 and of the new rows E48 to E51 agrees with the receipts, the
  logs and the result files.** Not fully supported: V51 said that the readers had checked all 58 rows (they checked
  55, and for S1 to S3 located the passages only); the cause of E31 went beyond its source; the header listed V23,
  which was not edited, and left out three edits; "the other 25" copies a loose count of the notes; "the 18
  cell-by-draw values" did not say which 18; two optional points (A3's covariate table in V49, the cause of E34).
  Of the 31 causes: 22 stated in a source, 6 fair one-line readings, 2 loose, 1 beyond its source.
- **What was done with it:** all seven points were corrected with the reader's facts, and the same count was
  corrected in the decisions file and in the amendment's note. **The corrections were not checked again.**
- **Not checked by the reader:** its own list is at the end of the report; in particular `report/VERIFIED.md`, the
  amendment's note of 30/11, the rows of the error analysis that were not changed, and the first attempt of the A
  re-runs, whose log was not kept.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `c7f7fd96f129fd0f…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are an independent source checker. Write your report in English.

**Setting.** The repository `/Users/monacelli/Documents/acic-eval` holds a student's project: an experiment that compares AI-agent pipelines ("arms") on a causal-inference benchmark. One of the documents that will be handed in, `report/error_analysis.md`, was changed today (30/11/2026) by the session that coordinates the project, after two blind reviewers listed gaps. You did not write it. Your job is to check the changed text against its sources, statement by statement.

**You are strictly read-only.** Do not create, edit, move or delete any file anywhere. Do not run git commands that change anything. Do not run long computations (nothing over a minute) and no script that writes files (so do NOT run `posthoc_intervals.py`, `provenance/export_history.py`, `provenance/check_regeneration.py --write-hashes`, `model_calls_index.py` or anything under `~/.claude/skills/reference/ricevuta.py esegui`). Reading files, `git diff`, `git log`, `git show`, `grep`, and short read-only Python one-liners on CSV/JSON files are fine. In this shell `ls` needs a path (write `/bin/ls <dir>`), and in zsh never write `"$var:text"` (write `"${var}:text"`).

**What to check.** Run `git -C /Users/monacelli/Documents/acic-eval diff HEAD -- report/error_analysis.md` to see exactly what changed (the committed version is the text before today's changes). Check every added or changed statement, number, file name, date and attribution. The changes are:
- the second paragraph of the header ("Written on 30/11…");
- "Who is who" (five control sessions and their models, side session, Sol, the brief's rule 2) and "Where the evidence is" (what a freeze covers);
- rows V15, V20's note, V21, V22, V25, V33, V39, V40 and V42; the paragraph under 1.6; V45; the new column "By, when" in 1.6 and 1.7;
- two new paragraphs after table 1.4: "What the gate of V28 is" and "What was done with the findings";
- the new section 1.8 with rows V47 to V51;
- in part 2: E5, E19, E29, E39, E40, E43; the new column "Cause" in tables 2.2 and 2.3 (31 cells); the new rows E48, E49, E50, E51; the paragraph on arm A in 2.1; two bullets of 2.4; TR1 and TR4 and the closing paragraph of 2.5.

**Where the sources are.**
- `notes.md` (the project's log, long: search it; the last two sections are today's), `logs/model_calls.csv` and `model_calls_index.py` (the control sessions and their models), `logs/remedy-log.en.md`;
- receipts in `logs/verifiche/<time>-<id>-<pid>/` (`ricevuta.json`, `log.txt`): today's are `recompute-from-answers`, `recompute-from-answers-tests`, `posthoc-intervals`, `posthoc-intervals-tests`, `regeneration-r423`;
- the new scripts: `recompute_from_answers.py`, `test_recompute_from_answers.py`, `posthoc_intervals.py`, `test_posthoc_intervals.py`, `provenance/check_regeneration.py`, `provenance/export_history.py`; outputs `results/posthoc_intervals.csv`, `provenance/truth_units_sha256.csv`, `provenance/original_history/` (commit logs and `github_activity_private_repo.json`);
- `logs/reruns/2026-11-30/` (the scripts and logs of today's re-runs of the arms and of the two regenerations of the data, with R 4.2.3 and with R 4.4.0);
- the records of today's reviews and checks in `logs/control_checks/2026-11-30-*.md` (the final blind review, its decisions file, three source checks of the reviewers' rows, the revision of the Reflection);
- the arms' own repositories, read-only, in `~/acic-arms/<arm>/` (A1, A2, A3, B, B-try1, C, C-all): for V25 and E5 the receipts in `~/acic-arms/B/logs/verifiche/` and `~/acic-arms/C/logs/verifiche/`; for "What the gate of V28 is" `~/acic-arms/B/plan.md`, `~/acic-arms/B/results/06_gate_failure.md`, `06b_gate_diagnostics.csv`, `06c_gate_by_draw.csv`, `06c_gate_pooled.csv`, and `~/acic-arms/C/results/06_gate.csv`; for TR1 and E51 each A run's `results/report.md`; for V42 `checks_v42/`; for V22 `checks_d15/`;
- `results/`, `scores/`, `truth/datasets.csv`, `analysis_plan/analysis_plan.md`, `predictions/`, `docs/design/` (spec and amendment).

**Points that need particular care.**
1. Every number in V47 to V50 against the receipts' logs and the result files (for V50 compare each interval with `results/posthoc_intervals.csv`; for V48 and E49 the counts "66", "19", "17" and "0.0098" against `logs/reruns/2026-11-30/` and by comparing `truth/datasets.csv` with what those logs say — the regenerated folders themselves are in `~/acic-final-review/regen42` and `~/acic-final-review/regen`, read-only).
2. V49: what exactly `logs/reruns/2026-11-30/rerun_log.txt` and `rerun_A_log.txt` show, and whether the text claims more.
3. "What the gate of V28 is": each sentence against B's own files; in particular the probabilities 0.039 and "about 0.30", "0.935 and 0.974", "the lowest of the 18 cell-by-draw values is 0.909", "0.935 to 0.987", and whether C "ran the same eight cells with three draws from the start and passed".
4. "What was done with the findings": every count against `notes.md`.
5. The 31 "Cause" cells of tables 2.2 and 2.3: for each, say whether the cause is stated in a source, is a fair one-line reading of what the row and the sources say, or goes beyond them.
6. V15 and the note under V20: commit hashes and times against `provenance/original_history/*.tsv` and against `git log`; what `github_activity_private_repo.json` holds.
7. "Who is who": the five sessions, their dates and models.
8. Counts and cross-references inside the document: how many V rows and E rows there are, whether "Fifteen of the 51 errors" lists the right ids, whether every V and E id cited in the changed text exists and says what the citing sentence claims.
9. Any sentence that is stronger than its source, and any place where an attribution (who ran or wrote something, and which model) is not what the sources show.

**Output format.**
First a table with one row per statement or group of table cells checked: `#`, `where` (row id or paragraph), `statement (shortened)`, `verdict` (OK / STRONGER than the source / WRONG / NO SOURCE FOUND), `source` (path and line or field), `note` (for anything not OK: what the source says, with the exact numbers). Then a section "To correct", listing only the items that are not OK, most serious first, each with the fact that should replace it (facts, not rewritten sentences). Then "Counts" (how many statements checked, how many OK, stronger, wrong, no source). Then "Not checked", saying what you could not verify and why.

Be exact: OK means you opened the source and it says so. Do not mark OK from plausibility.
`````

## Report

`````text
SOURCE CHECK of the changes to `report/error_analysis.md` (the diff against HEAD, 30/11/2026). Read-only. I wrote and ran nothing except `git diff`/`git show`, greps, and short read-only Python one-liners. The one exception is `checks_v42/draw_sample.py`, imported only to call its `eligible()` function. Doc line numbers are those of the working file. A check of "OK" means I opened the source and it says so.

**Result in brief:** 4 items to correct, none of them a number in V47 to V50. All of V47 to V50 and E48 to E51 agree with the receipts, logs and result files. The four items:
- The header lists V23 as edited, but V23 is unchanged.
- V51 says all 58 rows were checked by the readers, but they checked 55 rows and read only the passages for S1 to S3.
- E31's cause goes further than its source.
- The "25" in "What was done with the findings" copies notes.md but is arithmetically loose.

Smaller notes are at the end.

## Table of checks

| # | where | statement (shortened) | verdict | source | note |
|---|---|---|---|---|---|
| 1 | Header, para 2 | Lists the edits made on 30/11: "V15, V20 to V23, V25, V33, V39, V40, V42, V45, E5, E19, E29, E39, E40, E43, 2.4, 2.5" | WRONG (minor) | `git diff` | V23 is unchanged (context line only). Edits not listed: the arm A paragraph in 2.1, the paragraph under 1.6, and the "By, when" cells of V41, V44, V46 (the column itself is listed). |
| 2 | Who is who | Five control sessions: 16–18/11 and 18–24/11 Opus 5.5; 24/11 Opus 5.5 then Fable 5.2; 24–30/11 and from 30/11 Fable 5.2 | OK | `model_calls_index.py:117-127`; `logs/model_calls.csv:74-82` | e836e272, 0b010367, 9ef180f3, 4c55500b, dfe8c4ec match. The side sessions (38fbebbc, d5daf79e, 24dbdaa9) and the fork 63c9fb95 are correctly not counted as control sessions. |
| 3 | Who is who | Analyst agent = Opus 5.5 | OK | `logs/model_calls.csv` arm rows | |
| 4 | Who is who | Sol (`gpt-6.1-sol`) used for probes and one transcription | OK | `logs/model_calls.csv:39-43` (probes), `:48` (transcription) | |
| 5 | Who is who | Terra ran V41 and V42 on 30/11 | OK | `model_calls.csv` row "Ludovico, in the Codex app…", `gpt-6.1-terra` | |
| 6 | Who is who | Brief rule 2 = "No personal data in any hosted model" | OK | Brief PDF (`~/Documents/Data_Science/20595-business-analytics/individual-ai-project/fonti/Individual-AI-Project-Brief.pdf`), item 2 | Exact wording. |
| 7 | Who is who | "A row that cites only notes.md was run inside the control session's own conversation" | NO SOURCE FOUND | — | A reading rule, not a fact in a source. Not checked. |
| 8 | Where the evidence is | The lock compares each arm's `answers/` with its frozen reference (V17); FREEZE.md lists the hashes of `answers/`, `src/`, `results/`; transcripts redacted so they no longer hash to the tag | OK | `provenance/build_repo.py:87-89, 369-435` | FREEZE.md is generated at build time and is not in the working tree. The build script writes exactly this. |
| 9 | V15 | P1–P8 and the two forecasts sealed 16/11 17:29 (`fb4dc4f`); A runs started 18:05; P9–P12 sealed 19/11 22:20 (`f47388e`); C-all folder created 22:34; P9–P12 are the control session's forecasts adopted by Ludovico | OK | `provenance/original_history/acic-eval.tsv` (fb4dc4f 17:29:41, f47388e 22:20:14, commit message); `~/acic-arms/A1/logs/runs.jsonl` (start 17:05:14 UTC = 18:05 CET); `arm-C-all.tsv` ("starting state" 22:34:52); folder birth time 22:34:52 | |
| 10 | V20 note | `original_history/` has the commit log of the evaluator and of each arm, with times and no author | OK | 9 tsv files, columns committer time and author time only | |
| 11 | V20 note | `github_activity_private_repo.json`: ten branch creations of 24/11 14:32–14:34 UTC with the frozen commits, plus that day's pushes; exported 30/11 | OK | The JSON has 22 entries: 10 `branch_creation` 14:32:09–14:34:25Z, 12 `push` (14:35–18:17Z). The hashes match the arm HEADs (A1 6b4e7b3, B 38ee8aa, C b44b93e, C-all 501299a). Exported 30/11 21:29. | |
| 12 | V20 note | "two days before the scores were opened" | OK | Scores opened 26/11 (receipt `score` 20261126-090240) | |
| 13 | V21 | Receipt `d15-checks`, outputs in `checks_d15/` | OK | `logs/verifiche/20261123-110756-…-d15-checks-23642` | |
| 14 | V22 | 10 claims drawn from 48 in B and 44 in C; seed and list in `checks_d15/` | OK | Claims logs at the tags: B 48, C 44; `checks_d15/{B,C}_claims_sample.jsonl` (10 each); README gives seed 20261123 | |
| 15 | V25 | Receipt `t7-rerun-identical` (exit 0, "232 … RERUN IDENTICAL"); the claim (C047) cites `results/07_hashes.txt`, not the receipt; C's rerun receipt compares nothing; both re-run on 30/11 (V49) | OK | `~/acic-arms/B/logs/verifiche/20261118-001847-…-t7-rerun-identical-56803` (log: `232`, `RERUN IDENTICAL`; command is cp, run, diff, `shasum -c`); B `claims.jsonl` C047 file = `results/07_hashes.txt`; C `…t7-rerun-66538`: command is only `uv run python src/07_measure.py`, no comparison | |
| 16 | V33 | Receipt `transcription` of 25/11; 104 of 104 | OK | `logs/verifiche/20261125-145535-…-transcription-42188/log.txt` ("agreed 104; to check 0") | |
| 17 | V39 | Record `2026-11-24-review-analysis-code.md`, Sonnet | OK | file exists; `model_calls.csv` | |
| 18 | V40 | The 7 probability rows were transcribed later from rows already in the sealed files, checked by text search; record file named | OK | `logs/control_checks/2026-11-24-check-transcribed-inputs.md:7, :98`; `notes.md:572` | The 7 = Astra's 3 plus Fable's 5b, 7, 8a, 8b, left out of the first CSV. |
| 19 | V41 and V42 | "By, when" cells | OK | receipts `recompute-97676`, `recompute-950`; `checks_v42/worksheet.md` | |
| 20 | V42 | 4 claims drawn from those not sampled before, with a numeric value and a cited file of at most 100 lines: B 1 of 31, C 1 of 22, C-all 2 of 35 | OK | `checks_v42/draw_sample.py` (rule); `eligible()` run: B 48/10/31, C 44/10/22, C-all 47/0/35; `worksheet.md` table | |
| 21 | Paragraph under 1.6 | No part-1 check was done by Ludovico himself; he decided, approved, and on 26/11 started the opening script; N9 provides for a check not done by its date; V41 shares its input with what it checks, V47 repeats it from the answers | OK | `notes.md` (26/11: "Ludovico ran `bash t13_open_scores.sh`", receipt `score`); `docs/design/design-spec-amendment-2026-11-25.md:104, 247`; `recompute_headline.py` header | |
| 22 | V44, V45, V46 | "By, when" cells | OK | `logs/verifiche/20261126-090240-…-score-17524`; `notes.md` 26/11 sections | |
| 23 | V45 | Plant coverage ranges B 93.5–99.6, C 90.0–98.7, C-all 94.4–100; max plant bias 0.003 / 0.002 / 0.019 SD of y(0); measured bias 0.006 in all three, in SD of the observed outcome; different scales | OK | `results/own_validation.csv` (0.9351–0.9957, 0.9004–0.987, 0.944–1.0; 0.0027, 0.0015, 0.0193; measured 0.005766 / 0.005766 / 0.005676 per the check record); `recompute_from_answers.py` (SD of observed y) | |
| 24 | "What the gate of V28 is" – setup | Plant built by the arm's agent from the 77 dev files only; real X and z kept; y(0) from a random forest on the real controls plus resampled residuals; the effect is added for the treated; 8 cells (4 shapes × sizes 0.25 and 1 SD of y(0)) plus a placebo with effect 0 | OK | `~/acic-arms/B/plan.md:28-43` | |
| 25 | Gate – rule | Written in the spec approved 17/11 before any plant run: fails if coverage <90% in any cell or the placebo, or if the mean error exceeds 0.1 SD of y(0) in any cell | OK | `~/acic-arms/B/docs/specs/2026-11-17-satt-aipw-design.md:74` (decision 12); `plan.md:46-48` | |
| 26 | Gate – B | One draw, 77 runs per cell; linear 0.25 covered 69 of 77 (0.896); the others 0.935 to 0.987 | OK | `B/results/06_gate_failure.md`; `B/results/06_gate.csv` (0.8961; other cells 0.935–0.987) | |
| 27 | Gate – B | Agent "not sure" if noise or under-coverage; ≥8 misses in 77 has p = 0.039 at 95% true coverage; at least one of nine cells <90% about 0.30 | OK | `06_gate_failure.md`; `06b_gate_diagnostics.csv` (0.0385; 0.2975) | |
| 28 | Gate – B | Two fixes proposed; Ludovico chose the first: two more draws, same thresholds and estimator, pooled over 3 × 77 = 231 | OK | `06_gate_failure.md`; `B/plan.md:52-56` ("Ludovico chose fix 1 exactly as proposed") | |
| 29 | Gate – B | Pooled lowest cell 0.935; added draws alone: that cell 0.935 and 0.974; "lowest of the 18 cell-by-draw values is 0.909" | OK | `B/results/06c_gate_pooled.csv` (linear_s0.25 = 0.93506); `06c_gate_by_draw.csv` (linear_s0.25 draws 1, 2 = 0.935, 0.974; min of draws 1 and 2 over 9 rows = 0.909, constant_s1.0 draw 2) | "18" is 9 rows × 2 added draws. Counting draw 0 as well (27 values) the lowest is 0.896. The sentence follows "On the two added draws alone", so it holds, but it is ambiguous. |
| 30 | Gate – limits | Rule met on a sample enlarged after a failure; the three draws share each file's forest and folds, not independent (choice 19 of `plan.md`); plant outcomes are the agent's model | OK | `B/plan.md:101-102` (choices 18, 19) | The first limit is the document's own reading. |
| 31 | Gate – C and C-all | C ran the same 8 cells with 3 draws from the start and passed; C-all added three stress cells (S-extrap, S-hetero, S-both) and a stricter rule | OK | `C/plan.md:23, 88` (77 × 8 × 3 draws); `C/results/06_gate.csv` (n_runs 231, min 0.9004); `C-all/plan.md:23, 32-37` | |
| 32 | "What was done with the findings" | Spec review of C: 12 findings, 4 accepted, 8 rejected (E28) | OK | `notes.md:285-288` (accepts 2, 9, 11, 12; rejects 1, 3–8, 10) | |
| 33 | same | B's audit: 13 findings, one fixed (E1), the others not acted on | OK | `notes.md:144-153`; E1 row | |
| 34 | same | C's audit and method review: 17 and 10; two fixed (audit's first two, one also a finding of the method review); "other 25" | OK | `notes.md:353, 501` ("the other 25 findings") | The text copies the notes' "25". 17 + 10 = 27 entries minus 2 fixed. But if audit #2 = Astra #4, then 3 of the 27 entries are the fixed ones, giving 24. The count is ambiguous. |
| 35 | same | C-all's audit: 14 findings, 13 confirmed and applied, 1 open; method review 10, 7 propose a change and all applied, 3 notes | OK | `notes.md:441-445, 462-480` | |
| 36 | V47 | Procedure: starts from `answers/satt.csv` and `truth/datasets.csv`, joins by id read as text, SD of the outcome computed from `agent_data/measure`, rewrites the plan's bootstrap, does not import `score.py` or read its per-dataset files as input | OK | `recompute_from_answers.py` (header and code; the scores files are opened only afterwards, for comparison); receipt log line 2 | |
| 37 | V47 | Nine arms, 231 ids each, none duplicate/missing/extra; RMSE, bias, coverage, length, the headline difference, interval and share agree within 1e-9; largest difference 2.4e-16 | OK | receipt `recompute-from-answers` log (table: max 2.4e-16 for C-all; headline 5.4e-19; exit 0) | |
| 38 | V47 | Fails with two answers exchanged, a row missing, two true effects exchanged; 4 of 4 | OK | receipt `recompute-from-answers-tests` log (4 PASS) | The fourth test is the positive case. |
| 39 | V48 | `generate.R` with R 4.2.3 and aciccomp2016 0.1.0 reproduces 308 agent files, 308 per-unit truth files and `truth/datasets.csv` byte for byte; `truth_units_sha256.csv` lists each hash | OK | receipt `regeneration-r423` log (77, 231, 308 identical; True); `check_regeneration.py` compares sha256 of the .gz files; `provenance/truth_units_sha256.csv` 308 rows; `~/Library/R/x86_64/4.2/library/aciccomp2016/DESCRIPTION` (0.1-0, built R 4.2.3) | |
| 40 | V48 and E49 | Under R 4.4.0, no file identical; default since 29/11 | OK | `logs/reruns/2026-11-30/regeneration_R440_check.txt` (identical 0, 0, 0; False); `Rscript --version` 4.4.0; `/Library/Frameworks/R.framework/Versions/Current` symlink dated 29 Nov 15:36 | |
| 41 | E49 | 66 of 308 true effects differ in stored digits; 19 datasets (17 measurement) change number treated; effect moves up to 0.0098 | OK | I compared `truth/datasets.csv` with `~/acic-final-review/regen/truth/datasets.csv`: satt strings differ 66; n_treated differs 19 (17 measure); max abs satt diff 0.0098456; the other 47 differ by ≤4e-14 | |
| 42 | E49 | README said only "rebuilds"; R version recorded for the reference arms (`r_freeze/`) but not for the generator; data generated 16/11, reference arms run 24/11, both under 4.2.3 | OK | `git show HEAD:README.md` line 82; `r_freeze/*_session_info.txt` (R 4.2.3); receipt `generate` 20261116-152249; `notes.md:862` | |
| 43 | V49 | B and C re-run at freeze tags in `git archive` copies on all 231 datasets; `satt.csv` + 231 ITE files identical byte for byte | OK | `logs/reruns/2026-11-30/rerun_log.txt` (C at c-freeze, B at b-freeze; "files: frozen 232, rerun 232"; "RERUN IDENTICAL (diff -r)"); `rerun_arm.sh` | |
| 44 | V49 | A1–A3 on three datasets each: the three `satt.csv` rows and three ITE files identical in each run; R 4.2.3; no receipt | OK | `rerun_A_log.txt` (all True, diff 0); `rerun_A.sh` (R42, `git archive HEAD` = the arm's HEAD); no receipt exists for these | The text does not say that A3's covariate matrix `data/derived/X.csv.gz` was copied from the arm's own stored copy, not rebuilt (`rerun_A.sh`, A3 branch). The claim does not say more than the log shows. |
| 45 | V49 | A first attempt on the A runs fitted nothing and still reported "identical" (E50); C-all not re-run, its agent's two runs compared in `arms/C-all/results/07_rerun_check.txt` | OK | `notes.md:~1545`; `rerun_A.sh` line 11 comment; `~/acic-arms/C-all/results/07_rerun_check.txt` ("RESULT: identical…") | |
| 46 | V50 | Plan's bootstrap, 77 settings resampled whole, 10,000 replicates, same seed, one arm at a time; tested on made-up values, 5 of 5 | OK | `posthoc_intervals.py` header; `test_posthoc_intervals.py`; receipts `posthoc-intervals-tests` | |
| 47 | V50 | Coverage with 95% intervals: A1 79.7 (74.0 to 84.8), A2 96.5 (93.9 to 98.7), A3 95.7 (93.1 to 97.8), A mean 90.6 (87.6 to 93.4), B and C 95.7 (92.2 to 98.3), C-all 98.3 (96.5 to 99.6), R-BART 87.4 (82.3 to 92.2), R-BART-plain 84.4 (79.7 to 88.7) | OK | `results/posthoc_intervals.csv` and receipt `posthoc-intervals` log; every value agrees. R-OLS is not in the text, and the RMSE intervals are in the CSV, as the row says. | |
| 48 | V51 | Astra 25 rows, Fable 42; 14 gaps flagged by both, 44 by one; prompt fixed on 25/11; Sonnet 5.5 readers; "none unfounded and 12 true only in part" | STRONGER | `notes.md:~1464, 1521`; `logs/control_checks/2026-11-30-check-review-gaps-{analysis,reflection,verification}.md` (headers) | The 12 "partly" count is right (4 + 4 + 4: B7, B11, S30, S31; S7, S8, S36, S43; B4, B6, S21, S22). But the readers checked rows B1–B14 and S4–S44 (55 rows). For S1–S3 "the passages only" (reflection record, line 9–10). So "of the 58 the readers found none unfounded" covers 55. |
| 49 | V51 | Fable same family as the author of three documents; Astra same lab as the Reflection's author (Terra) | OK | model records | |
| 50 | 1.8 intro | All run by the fifth control session (Fable 5.2) | OK | `model_calls_index.py:127`; script headers | |
| 51 | E48 | Added analysis; the plan gives intervals for the paired comparisons and the contrasts by setting only; the reviewers noted coverage called "nominal" or "over-covering" with no uncertainty; Ludovico chose intervals | OK | `analysis_plan/analysis_plan.md:44-45, 67-68, 81-85, 135-137`; `…-final-blind-review-decisions.md:36` (B9); `notes.md` decisions table (discarded: removing the statements) | The plan names no intervals for per-arm coverage or RMSE. |
| 52 | E50 | First re-run of A took four seconds, reported three identical; copies still held stored fits; two ids typed from memory and do not exist; fix: stored fits removed, log prints none left; 1–2 minutes per arm | OK | `notes.md` section 21:43 (on "four seconds", "typed from memory"); `rerun_A.sh:11-14`; `rerun_A_log.txt` (57 s, 91 s, 86 s) | The first attempt's own log is not kept. Only the notes and the script comment support it. |
| 53 | E51 | TR1 said arm A "has no check of its own"; each A run checked on simulated data; found by comparing the revised Reflection with the arms' reports | OK | `notes.md` (21:43 section); A1 report (18 datasets, 17/18); A2 (12 simulated, 11/12); A3 (30 simulated, 0.967); the 26/11 reader's record flagged nothing on it | |
| 54 | E5 | Wording change | OK | rows 15, 43 | |
| 55 | E19 | Remedy log (text search, 17/11, first recreation of B, before launch) vs notes (`make_arm` check, 18/11, B-try1's copy); cause = arm maker's README and a copied comment | OK | `logs/remedy-log.en.md` R1 error section; `notes.md:~124` | "Read together these are two findings of the same comment; neither source states it" is the document's own inference, and says so. |
| 56 | E29 | The two questions (main criterion; checking bias and coverage without truth); for the second he followed the recommendation and added a neutral question; the first answer is not recorded | OK | `notes.md:127-130` | The absence of a record agrees with what I read; I did not grep every other place for it. |
| 57 | E39 | C-all reuses C's review; Codex step keeps the full log only in the arm that ran it | OK | `notes.md:403`; C-all audit finding L3 (`C-all/docs/audits/2026-11-20-…audit.md:67`); directory listings (C-all spec-review folder: only `prompt.md`, `last_message.md`; C's folder: full set) | The second half is an inference from the listings. |
| 58 | E40 | Added: which test run showed `exit=0` is not recorded; V5, V18, V38 come from receipts | OK | `notes.md:679-683`; `remedy-log.en.md` R10; receipts `score-tests`, `prereg-check-tests`, `analysis-tests` exist | The "not recorded" claim is an absence. No source names the run. |
| 59 | E43 | Other drafts: 17 of 71 (3 wrong, 8 stronger, 1 no source, 5 incomplete); 9 of 58 (8 stronger, 1 wrong); 8 interpretive sentences of 123 with every number agreeing | OK | `logs/control_checks/2026-11-25-verify-analysis-draft.md:8, :155`; `…verify-readme-draft.md:8-10`; `…2026-11-26-verify-results-text.md:9-11` | |
| 60 | 2.1 arm A paragraph | mistakes.md empty "there"; each run's report describes a check on data it simulated | OK | see row 53 | |
| 61 | 2.4 bullet 1 | "Fifteen of the 51 errors": E16–E25, E37, E38, E41, E42, E49 | OK | counted from the tables: 10 + 4 + 1 = 15; 51 E rows | |
| 62 | 2.4 bullet 2 | Only the arms' own gates measured coverage, and none used the withheld truth | OK | V28 and the gate section | |
| 63 | TR1 | A1 79.7% length 0.029; interval 74.0–84.8 (V50); A1 17 of 18, A2 11 of 12, A3 0.967 on 30 datasets its rule was tuned on; A1's report says 17 of 18 "fits anything from about 0.73 to 1.0" | OK | `results/posthoc_intervals.csv`; A1 `results/report.md:71-76`; A2 `report.md:49`; A3 `report.md:53-54` | |
| 64 | TR4 | 9 of 12 refuted; confirmed = P3, P11, P12 | OK | `results/predictions_verdicts.csv`; `predictions/ludovico.md:11`, `ludovico_Call.md:18-19` | |
| 65 | Closing para of 2.5 | Plant bias and measured bias on different scales, not compared (V45) | OK | `own_validation.csv` column names; `recompute_from_answers` log (SD of observed outcome); reader record `check-review-gaps-analysis.md:137` | |
| 66 | Counts and refs | 51 V rows (V1–V51, no gap); 51 E rows (E1–E51, no gap); "51 errors"; every V/E id cited in the changed text exists | OK | counted by regex over the file | |
| 67 | Cause column, 31 cells | see below | see below | | |

### The 31 "Cause" cells (E16–E25, E37, E38, E41, E42 in 2.2; E26–E35, E39, E40, E43–E47 in 2.3)

**Cause stated in a source (22):**
- E17: skills started by hand, the spec skill's last step does not name them (`notes.md:111-120`).
- E18: "not traced" (`notes.md:121-124`; no cause given).
- E19: the README written by the arm maker, plus a copied comment (R1).
- E20: project root taken from the last call (`notes.md:84`).
- E21: the runner printed the first lines of the agent's final message (R2).
- E23: the read-only mode reads the truth file (`notes.md:496`).
- E25: idle sleep, no `caffeinate` (`notes.md:462`; R7).
- E26: no guard in the tools (R4).
- E30: the prompt did not say that ending the turn kills the jobs (R6).
- E37: the limit is account-wide (`notes.md:266-267`).
- E38: `cost_usd` is cumulative (`costs/README.md:108`; `notes.md:391`).
- E41: storage optimisation on the iCloud folder (`notes.md:766`).
- E42: the runner's clock stops during sleep; the two amounts "not traced" (`notes.md:606`; `costs/README.md`).
- E24: command log and bundled skills (`notes.md:190-193`).
- E27: "point" read as "edit" (`notes.md:363`).
- E28: one-sided presentation (`notes.md:280`; R8).
- E32: searched only out-of-date files (row itself, global rule).
- E35: one-sided prompt, as E28 (`notes.md:677-679`).
- E39: see row 57.
- E40: shell behaviour plus a memory note that did not hold (`remedy-log.en.md` R10).
- E43: written from memory (row itself).
- E45: decision of the person, plus the command written in chat before the preceding step (`notes.md:1255`; memory traps).

**Fair one-line reading of the row and sources (6):**
- E16: "the launcher loads project and local settings only" (`notes.md:96-98`) written as "of the project and of the folder only".
- E22: "the runner copied the main transcript only" (inferred from "had not copied the 4 subagent transcripts", `notes.md:~151`).
- E33: "code that runs but is wrong, and outputs left out".
- E34: the cause is the plan's command order (`notes.md:577-580`; the source's own point is that the plan's command fails for the fill arm, so "had not been run in their order" is loose).
- E44 (the cost script).
- E46, E47 (the person's delegation).

**Goes beyond the source (1):**
- **E31**, "a count reported without reading the receipt". `notes.md:510` says the receipt said 10 and "an assertion had been added, not a test". The notes give the mechanism as a miscount from an added assertion. "Without reading the receipt" is the document's inference.

## To correct (most serious first)

1. **V51: "Of the 58, the three readers found none unfounded and 12 true only in part".** The readers checked 55 rows (B1–B14, S4–S44). For S1 to S3 they read the passages only. The count of 12 is right.
2. **E31 Cause.** The source states the cause as "an assertion had been added, not a test" (count assumed). It does not say the receipt went unread.
3. **Header, para 2.** V23 was not edited. The edits to the 2.1 arm A paragraph, the paragraph under 1.6, and the "By, when" cells of V41/V44/V46 are not listed (or only through the column).
4. **"What was done with the findings", "the other 25".** The count follows `notes.md:501`. But audit #2 equals Astra #4, so the 27 entries hold 26 distinct findings and 24 distinct unfixed ones, or 24 entries. Say what is counted, or use 24.
5. **Gate paragraph, "the lowest of the 18 cell-by-draw values is 0.909".** Say that the 18 are the 9 cells × the two added draws. Over all 27 values the lowest is 0.896 (draw 0, linear 0.25).
6. **V49 (optional wording).** Say that for A3 the covariate matrix `data/derived/X.csv.gz` was copied from the arm, not rebuilt (`rerun_A.sh`, A3 branch).
7. **E34 Cause (optional).** The source says the plan's scoring command for the fill arm fails because that arm's own score file does not exist yet, so the fix was to order R-OLS first without `--fallback`. "The plan's commands had not been run in their order" is loose.

## Counts

- Statements or groups of cells checked: 67 table rows, covering about 120 individual statements. The 31 Cause cells are in row 67.
- OK: 59 rows.
- STRONGER than the source: 1 (V51), plus E31 within the cause cells and the "25" and "18" caveats, which are in "To correct".
- WRONG: 1 (header, V23 listed; minor).
- NO SOURCE FOUND: 1 (row 7).
- Cause cells: 22 stated in a source, 6 fair readings, 1 goes beyond (E31), 2 loose but acceptable (E34, E16).

## Not checked

- `report/VERIFIED.md` and the amendment's third note of 30/11; I did not open them.
- The Reflection revision (`logs/control_checks/2026-11-30-reflection-revision-by-codex.md`) and README text beyond the lines I grepped.
- The "A mean 90.6%" bootstrap: I read the code and the results, but did not re-run `posthoc_intervals.py` (forbidden).
- Whether the redaction in the built repository really makes transcripts stop hashing to the tag. I only read `build_repo.py`'s text.
- E4, E8, E10–E15, E36 and the unchanged rows (not in the diff).
- E29's "his answer to the first is not recorded". I found no record, but did not search every transcript.
- Dates of the individual "By, when" cells of V1–V37 (unchanged, not in the diff).
- Row 7 (the reading rule on `notes.md`-only rows). It is not a checkable fact.
- The first A re-run attempt (E50): its log is not kept, so the "four seconds" rests on `notes.md` alone.
`````
