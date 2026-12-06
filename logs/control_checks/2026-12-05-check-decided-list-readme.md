# Check of the decided list of changes to the README, before applying it (5/12)

- **When:** 2026-12-05 16:44 to 2026-12-05 16:51 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 39 Bash, 6 Read.
- **Asked to check, before anything was applied:** the list of changes to `README.md` that Ludovico decided on 4/12
  in a review session (the list is kept outside the submission tree), against the sources and against the lists
  decided for the other documents.
- **What was done with it:** every fix the checker gives was taken into the text that was applied on 5/12, except the
  optional ones it marks as such; the record of the reading after the change says what was found then.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `441b5f3380edafde…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only checker with a clean context. Do not modify, create or delete any file in `/Users/monacelli/Documents/acic-eval` or `/Users/monacelli/acic-harness-eval`, do not commit, and run no script that writes there. Throwaway scripts and copies go only under `/private/tmp/claude-501/s/592274572521/scratchpad/chk-readme/`. Write your report in English.

Context. `/Users/monacelli/Documents/acic-eval` is a student's course project (an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets). The course asks for "a clear README that explains how the repo is structured and where to find each part" (rubric and announcement: `/Users/monacelli/acic-final-review/work/RUBRIC.md`). The submission tree is built from the tracked files by `provenance/build_repo.py`; the last build is `/Users/monacelli/acic-harness-eval`. A review session wrote a list of changes to `README.md` that the student approved. The list is in Italian, in:
`/Users/monacelli/Library/Application Support/Claude/side-session-notes/local_bb62344a-b48f-4d8f-91ca-4560b4122c90/proposte-readme.md`
The binding part is the section "Deciso da Ludovico" (D1–D6: proposals 1 to 8 are applied, with the Reflection said to be Ludovico's own; the taste items of block C are not) and the section "Per la sessione delle correzioni" after it. The proposed English texts are in blocks A and B of the same file. I am the session that will apply the list; before I do, I need an independent check of it. Open the sources yourself.

For EACH proposal that is to be applied (1 to 8, as modified by D1–D6):
1. Correctness: is every statement, number, date and path in the proposed English text supported? Sources: the current `README.md`, `report/*.md`, `notes.md`, `results/`, `predictions/`, `costs/interventions.csv`, the arms' intervention logs under `/Users/monacelli/acic-harness-eval/arms/*/logs/`, `logs/control_checks/2026-11-30-final-blind-review-decisions.md`, `logs/model_calls.csv`, `docs/design/`.
2. Proposal 2 adds a list "What Ludovico decided" and a row saying that he wrote `report/reflection.md` himself. Check each entry of the list against its source, one by one. Flag any entry that says or implies that he ran a check he did not run (the documents deliberately do not say who ran check V52, and must never say that he ran a check he did not), and any wording stronger than "he wrote it himself" for the Reflection (not "alone", not "without an agent": `notes.md`, sections of 3/12, says that a session asked him questions and applied cuts he approved). A sister list adds to `report/error_analysis.md` a paragraph on a reading of V52 by sample that he did on the evening of 4/12 (three rows, a calculator): if the README list mentions it, the wording must match that paragraph (see "Elenco finale", point 1, in `proposte-error-analysis.md` in the same folder).
3. Proposal 4 regroups the map of the repository. By script: extract every backticked path from the current map and from the proposed one and report paths lost, added or changed; then check that every path of the proposed README exists in `/Users/monacelli/acic-harness-eval` (note what the sister lists will change: the two files `prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md` leave the public tree; new files `arms/README.md` and `logs/README.md` are added; `checks_ludovico/` is not in the tree).
4. Conflict to resolve: D1 keeps a map row for the two Codex prompt files, but the list for the rest of the repository (`proposte-resto-repo.md`, "Deciso da Ludovico", point 2) removes those two files from the public tree and says the README sentence about them goes. Write the exact README text that is right once the files are gone (their text remains inside the two records `logs/control_checks/2026-11-30-reflection-by-codex.md` and `…-reflection-revision-by-codex.md`).
5. Does any new text say more than its source, or drop something the current README declares (deviations from the sealed plan, what was written by models, what is not in the repository, the fact that the paragraph on the course's brief is the student's own statement with no written confirmation)? Quote what would be lost.
6. Consistency with `report/analysis.md`, `report/error_analysis.md`, `report/reflection.md` as they are and as the sister lists will change them (`proposte-analysis.md`, `proposte-error-analysis.md`, `proposte-reflection.md`): numbers in the headline section, the count of control sessions (seven), section numbers, the word "analyst"/"agent".
7. Is each proposal a real improvement for a grader who opens the repository on GitHub with two minutes, neutral, or worse? One line of reason. Write out the first 25 lines of the README as it would be.
8. Mechanics: can each "text of today" be found exactly once in the current `README.md` (HEAD `49fd01c`)? Markdown: will the proposed tables and headings render on GitHub (a heading inside the proposal text that would become a second H1, a table row with an unescaped `|`)?

Report format: a numbered list, one entry per proposal, with a verdict OK / PROBLEM / RISK and, for every PROBLEM or RISK, the exact fix you recommend (in English, ready to use) and its source. Then what you did not check. Be specific and brief; no praise.
`````

## Report

`````text
CHECK OF THE README LIST (proposte-readme.md, D1-D6). Read-only. Nothing was written in either repo. Scratch scripts are in /private/tmp/claude-501/s/592274572521/scratchpad/chk-readme/ (paths.py, top.py, anchors.py, tbl.py).

Checked against: README.md @49fd01c (identical byte for byte to the build), /Users/monacelli/acic-harness-eval, the five proposte-*.md files, notes.md, report/VERIFIED.md, error_analysis E28/E45, arms/B/C logs/interventions.md, arms/B/results/06_gate_failure.md, the final-blind-review-decisions record, results/*.csv, predictions/*.md, docs/design/*.

SUMMARY: no wrong number, date or path. There are 4 PROBLEMS (a dangling cross-reference, a false sentence in the map, content that could be lost in proposal 1, and missing map rows for sister-list files) and 6 RISKS. All fixes are below.

---
1. FIRST PAGE REORDER (proposal 1 + D6): PROBLEM

a) PROBLEM, content that could be lost. The proposed "What this is" is a one-paragraph abbreviation. It replaces the current 14-26 block, so the list does not say where these go:
   - "**A**: alone, from one prompt (three independent runs, A1-A3); **B**: inside a harness of interview, written spec, build with a check fixed in advance, and audit, with a person answering and approving; **C**: as B, plus models of a second lab (Codex) that re-implement the computation and review the method;"
   - "A fourth, exploratory arm, **C-all**, is C with every finding of the second lab accepted and no human decision inside; three reference arms (**R**) are computed by script with no agent."
   Fix: say in D6 that these two blocks stay verbatim as the first paragraphs of the design section (6), before the "The predictions were sealed..." paragraph and the E45 sentence. The opening paragraph stays short.

b) PROBLEM, dangling reference. "Words used here" ends with: The *control session* is defined under "Who wrote what". The heading becomes "Who did what" (D5).
   Fix: `The *control session* is defined under "Who did what".`
   Nothing else in the tree parses README headings. tools/reproduce_in_clone.py only names "Reproduce the headline number" in its docstring, and that heading is kept. The README also points to "Reproduce the headline number" in "What is not in this repository". The old "Start here" is cited nowhere else.

c) RISK, consistency with the analysis list. Both README places that say "All agent arms are close ... in RMSE" (the opening and the bullet of proposal 5) contradict proposte-analysis.md, C1 and item 11 of 7.2. That list replaces "All agent arms are close to the reference BART" with "No agent arm is separated from the reference BART". Reason: C-all RMSE is 0.0236 against R-BART 0.0193 (+22%), results/arm_summary.csv.
   Fix, opening: "No agent arm is separated from the reference BART, a computation with no agent, in RMSE, which is not proof that they are equal; the arms differ in their intervals (`results/arm_summary.csv`)."
   Fix, bullet: "- No agent arm is separated from the reference BART in RMSE (not proof that they are equal); they differ in their intervals."

d) RISK, minor. "(P1)" is used before "Ids" is defined. The refuted verdict is in results/predictions_verdicts.csv (P1, refuted); comparisons.csv holds only the interval. Cite both: "(`results/comparisons.csv`, `results/predictions_verdicts.csv`)".

e) OK. All facts of the old lines 5-8 are placed:
   - "Dates are day/month" goes in the header.
   - E45 goes in the new sentence.
   - V51 goes in "State of this version".
   - The clone trial is already in "Reproduce".
   The E45 sentence matches E45: opened 26/11, three days before the plan's 29/11. The numbers of "The result" match comparisons.csv and arm_summary.csv.

Verdict for the reader: improvement. The result and the code location appear by line 25 instead of lines 53 and 124. Fix (c) is needed for consistency.

---
2. "WHO DID WHAT" (proposal 2 + D1 + D5): RISK, with two wordings to change. No entry says or implies that he ran a check.

Entry by entry:
- Predictions: OK. predictions/ludovico.md ("Elicited by Claude as multiple-choice questions with neutral options. No recommendation was given"; written 16/11; P1-P8). ludovico_Call.md ("adopted all four recommendations unchanged"; P9-P12).
- Design: OK. design-spec.md ("Summary confirmed by Ludovico"). Amendment: "Approved by Ludovico on 25/11 ('Approvo')", interview of 25/11, "twelve choices, summary confirmed".
- Arm B, RISK of imprecision. Interview and spec approval of 17/11 took place in the session of the archived first attempt: notes.md T10 ("15 answers", "approved with 'ok' at 17:05"), analysis.md line 88 ("The interview and the approved spec are those of B-try1"), interventions.md ("kept outside this folder"). The gate-failure choice and the "one of 13" audit finding are correct (log rows 17/11 23:27 and 18/11 08:30). 06_gate_failure.md lists two fixes and marks fix 1 "Recommended", so the entry omits that he took the recommended one. Fix:
  "- **Arm B.** On 17/11, in the session of the first attempt (B-try1), he answered the harness's interview and approved the spec from which B was built (`notes.md`; `report/analysis.md`, section 2). When the arm's check failed he chose the first of the two fixes the agent proposed, the one it recommended, and after the audit he had one of its 13 findings applied (`arms/B/logs/interventions.md`)."
- Arm C: OK. The log gives accepts 2, 9, 11, 12 and rejects 1, 3-8, 10, so four and eight. E28 names findings 1, 3 and 4 as the estimator-and-interval group, "only costs were listed". Those three are among the rejected.
- Opening of the scores: OK. E45: "Ludovico decided it".
- After the blind review, RISK (stronger than the source). The decisions file says the sentence "redo a detailed check, then apply what is recommended" covers "the rows of section 2 whose proposal is to correct, and for B9 the intervals". S1-S3 he answered separately, and S13 and S15 are other decisions of his. "a detailed check of each gap" is not in the source. Fix:
  "- **After the blind review of 30/11.** For the gaps that the review's rows proposed to correct he decided in one sentence, not row by row: redo a detailed check, then apply what is recommended; for the coverage he chose the intervals. The rows about his own part he answered separately (`logs/control_checks/2026-11-30-final-blind-review-decisions.md`)."
- Reflection (D1 wording "He wrote `report/reflection.md` himself, on 3/12 (`report/VERIFIED.md`)"): OK. It matches VERIFIED.md ("a page Ludovico wrote himself"), the amendment note and facts line 10-11. It does not say "alone" or "without an agent". notes.md says the session asked questions and applied approved cuts; this is not contradicted because the README does not deny it.
  Table row "Ludovico, on 3/12": OK, but the row's third cell omits the clean reader of 3/12. Fine. Note the row re-adds an attribution that the 1/12 removal took out; the course contact's answer says only that attribution need not be declared. Allowed, and it is his decision (D1).
- Two reports, RISK. VERIFIED.md says he approved both on 4/12 "as the document stands after these changes". The analysis and error-analysis lists change both documents afterwards (14 changes plus a figure; many edits), so "He approved ... on 4/12" would be read as covering the shipped text. Fix:
  "- **The two reports.** On 4/12 he approved `report/analysis.md` and `report/error_analysis.md` on the list of what had changed; the changes decided after that are listed in `report/VERIFIED.md`."
  This requires the corrections session to put those changes in the VERIFIED rows, which it already must.
- Final sentence, RISK of overclaim. "Every intervention of his inside an arm is logged ... in the arm's `logs/interventions.md` and counted in `costs/interventions.csv`" is false for A1-A3 and C-all, which have no human intervention and no such log or none counted (csv: 0 for A1-A3 and C-all). B's interview is outside B's log. In C's log, "setup" rows are recorded but not counted. Fix:
  "Every intervention of his during the build and audit of arms B and C (A and C-all had none) is logged with its minutes in the arm's `logs/interventions.md` and counted in `costs/interventions.csv`; the interview and spec approval of 17/11 are not in that log."
  The log also shows that on 19/11 he started the Terra step early, a declared deviation. It is not in the list and the sentence above lets the reader find it.

V52 and the sister paragraph: the eight entries do not mention his reading of V52, and D5 says so. This is consistent with error_analysis "Elenco finale" point 1. If the applier decides to add an entry, it must follow the paragraph:
"- **A reading of V52.** On the evening of 4/12 he read the workbook of V52 and checked it by sample, on three of its 231 rows, with a calculator. This is a person's reading, not a fourth recomputation; what is kept of it is his account in `notes.md` (`report/error_analysis.md`, under table 1.7)."
Conditions: the sister paragraph is applied, and the `notes.md` section is written first. Never "he checked V52" or "recomputed". The list also keeps "a person" in "The result" while the list says "Ludovico"; the lines-17/58 edit was not requested, so leave it.

Verdict for the reader: improvement (Reflection 30% and Verification 20%). The list shows accept/reject decisions, including the unflattering ones.

---
3. BRIEF PARAGRAPH TABLE (proposal 3 + D2): OK

Every fact matches the current paragraph:
- The first row (dataset) matches "the second ... as he reported it on 12/11" (design-spec line 26).
- The Claude Code row says "nothing" (matches the current text).
- The Codex row matches "allowed without saying who said so" (design-spec line 27).
- "no written confirmation from the instructor" is kept.
- "B against A" is kept.
Minor: in row 3, "(same place)" is not self-contained when the row is read alone. Use "(same place: `docs/design/design-spec.md`, "New facts")".
The current VERIFIED.md has the confirmation of 3/12 only; the 4/12 confirmation of the new form must be written in its row, as D2 says.

---
4. MAP (proposal 4 + D3): PROBLEM, 4 fixes

Script result (paths.py): lost 19 names and added 19, one-to-one prefix changes only, and every added name exists in the build. Lost to added:
- A2, A3, B, C, C-all, R-BART-plain, R-OLS become `arms/...`
- control_checks/, guard_proposals/, probes/, reruns/, verifiche/ become `logs/...`
- model_calls.csv becomes `logs/model_calls.csv`
- final_review.md becomes `prompts/final_review.md`
- reflection_codex.md and reflection_codex_revision.md become `prompts/...`
- original_history/, check_regeneration.py, truth_units_sha256.csv become `provenance/...`
No real path was lost. Every top-level entry of the build is covered by the proposed map. The only non-covered names are `.gitignore`, `.built_by_build_repo` and `README.md`. All 6 new tables have consistent column counts and contain no unescaped `|`. In proposal 4 the headings are H2/H3 only. The only H1 is the proposal-1 title, which replaces the existing one.

Problems:
a) PROBLEM: "Every path is relative to the top of the repository" is false. The rows use bare `VERIFIED.md`, `FREEZE.md`, `build_repo.py`, and the table "Inside each of the six agent arms" is relative to the arm.
   Fix: "Paths are relative to the top of the repository, except in the table of an arm's contents, where they are relative to the arm's folder." Also write `report/VERIFIED.md`, `provenance/FREEZE.md`, `provenance/build_repo.py` in the rows.
b) PROBLEM: group 2 is titled "What was fixed before the runs and before the scores" but holds `prompts/final_review.md` (the prompt of the review of 30/11, after the scores) and (before item 5) the Reflection prompts. Fix: move to group 6:
   "| `prompts/final_review.md` | the prompt of the final blind review of 30/11; the review itself is in `logs/control_checks/` |"
   The `prompts/` row stays in group 2 as it is.
c) PROBLEM: missing rows for files that the sister lists add.
   - `arms/README.md` and `logs/README.md` (resto-repo voice 8, "una riga del README in radice li cita").
     Group 3: "| `arms/README.md` | an index of the arms: which prompts launched which arm, and where each arm's code, answers and logs are |"
     Group 6: "| `logs/README.md` | what each part of `logs/` is and how to read a record |"
   - If the analysis list's figure is built: "| `figure_arms.py` | draws `results/figure_arms.png` (RMSE and coverage per arm, in `report/analysis.md`) from `results/posthoc_intervals.csv`; it computes nothing new |"
d) The four new descriptions are supported: plan.md and mistakes.md (headers read), `tests/` (B/tests/test_aipw.py), "and its logs", `check_R_answers.py` (a format check of the reference answers, "Reads the agent data, never the truth"). The latter could read "the format check of the reference arms' answers". The arms' contents statements checked: docs/ and tests/ only in B, C, C-all; codex/ and logs/codex/ only in C, C-all; interventions.md in B, C, C-all.
e) The A arms say "Code of the agents: each arm's `src/`". C and C-all also hold Codex's re-implementation in `codex/terra/`. This is covered in the table; optional: append "(C and C-all: also the second lab's `codex/`)" to the "Code of the agents" row.

Verdict for the reader: improvement (no row longer than about 200 characters; the agents' group is named).

---
5. CONFLICT D1 vs resto-repo point 2: resolved

Once the two prompt files are not in `prompts/`, DELETE the row
`| prompts/reflection_codex.md, prompts/reflection_codex_revision.md | ... |` entirely, with no replacement row. Do not add any sentence about the Reflection to the README.
Keep the `prompts/` row as it is ("every prompt the arms were launched with, and the fixed prompts of the Codex steps") and the `final_review.md` row.
Their text is in `logs/control_checks/2026-11-30-reflection-by-codex.md` and `2026-11-30-reflection-revision-by-codex.md`. The pointer belongs to the new `logs/README.md`. That file's proposed text still says "(see `README.md`, row `prompts/`)". It must be changed as resto-repo voice 8 says: "The two prompt files `prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md`, named in older notes and records, are no longer in `prompts/`; their full text is in the two records of 30/11."
VERIFIED row of the README must drop its current sentence "the row of `prompts/` says that the two Reflection prompts are those of the page replaced on 3/12".

---
6. NEW TEXT vs CURRENT DECLARATIONS (item 5)

Dropped: nothing, with these conditions.
- The A/B/C/C-all/R definitions go only if fix 1a is applied (quoted in 1a).
- Kept: E45 deviation (new sentence), post-hoc coverage intervals "not in the sealed plan", P9-P12 "adopted ... when A, B and C already existed" (in the design paragraph, which must stay), who wrote what, "What is not in this repository" (unchanged), the brief paragraph (3 above), "one frozen run ... by a person who was learning".
- More than its source: only 2-RISK items above, plus "close" (1c). "Coverage (95% interval of the coverage)" (proposal 5 header) reads ambiguously. Use "Coverage of the 95% interval (95% interval for the coverage in brackets)". Keep "Mean interval length" (ci_length is the mean). The definitions in "How to read the table" match analysis_plan lines 39-40 and 108.
- Proposal 5: the current line 71 "Errors and lengths are in units of the outcome's standard deviation, over 231 datasets (...)" is not in any replaced block. The "How to read" sentence repeats it. Delete line 71 to avoid a duplicate.

---
7. CONSISTENCY WITH THE SISTER DOCUMENTS (item 6)

- Headline numbers of the README table: all re-derived from results/arm_summary.csv (RMSE 0.017/0.019/0.019/0.021/0.021/0.024/0.019, coverage 79.7/96.5/95.7/95.7/95.7/98.3/87.4, lengths). Fine. "Three of twelve confirmed": P3, P11, P12 in predictions_verdicts.csv. Fine. Reflection final text (0.021 vs 0.018, 79.7%, "eight of twelve", 76 of 77) and the analysis "In short" agree with the README.
- Seven control sessions: unchanged by any list. Section numbers (analysis sections 1-3, error analysis ids E28/E45/E48/E49/V41/V47/V48/V50/V51/V52): no list renumbers anything. The word "analyst" does not occur in the README (the arms' `analyst` file is not named).
- Gap: "close" (1c) and the missing rows (4c).
- Proposal 8 (Reproduce): the moved paragraph also contains the V52 sentence ("rerun with `python3 checks_spreadsheet/compare.py`, which also needs `openpyxl`"). Moving it above the three explanations separates it from the commands. Fix: move only "On 3/12 the three commands ... receipt `reproduce-clone-trial` in `logs/verifiche/`)." and leave the V52 sentence after the explanatory paragraph.

---
8. VERDICTS FOR THE GRADER (item 7), one line each

- 1: improvement (result and code location in the first 25 lines).
- 2: improvement (shows human decisions, including the unflattering ones), with the wording fixes above.
- 3: improvement (the reassurance "B against A" moves up, no ambiguity).
- 4: improvement, modest.
- 5: small improvement (RMSE and coverage defined).
- 6: neutral to small improvement.
- 7: neutral.
- 8: neutral.

First 25 lines as proposed, before the fixes:
```
1  # acic-harness-eval
3  Individual AI Project, course 20595, 2026. Ludovico Monacelli. Dates are day/month of 2026.
5  **What this is.** An experiment on one question: how far can one trust a causal estimate that an AI agent built? The
6  same agent (Claude Opus 5.5) estimates the average effect of a treatment on the treated in 231 simulated datasets
7  whose true effect is known to the evaluator and hidden from the agent (`TASK.md`). It works in three ways, called
8  *arms*: alone (**A**), inside a harness with a person answering and approving (**B**), and as B with models of a
9  second lab, Codex, that re-implement the computation and review the method (**C**).
11 **The result.** The confirmatory test does not separate the harness from the agent alone; the prediction that the
12 harness would clearly win (P1) is refuted (`results/comparisons.csv`). All agent arms are close in RMSE to a
13 reference computed with no agent; they differ in their intervals (`results/arm_summary.csv`). The numbers are under
14 "The headline result".
16 ## Where to find each part
18-25 | Part | Open | table: Analysis, Error analysis, Reflection, Code of the agents (arms/*/src, harness/), VERIFIED.md, Everything else (the map)
```
After fixes 1c, 1d and 4c the table gains no row, and the brief section starts at about line 27.

---
9. MECHANICS (item 8)

- Anchors: each "text of today" that the proposals replace occurs exactly once in README.md (normalized for line breaks): the brief paragraph, the old header cell, the lines 72-78 block, the bold sentence, "every arm was frozen before any score existed.", the `report/error_analysis.md` table row, the three "Who wrote what" etc. headings. Counts from anchors.py: 1 each.
- GitHub rendering: all 7 proposed tables have equal column counts and no unescaped `|`. `test_*.py` in backticks is fine. The proposal-1 opening contains the only H1, and the old H1 must be removed. No heading appears inside a proposal text other than those intended. I did not see them rendered.
- test_report_verified.py needs the README row updated (new sha256) plus the 2800 change from the analysis list; both are in the corrections list already.

---
NOT CHECKED
- Rendering on GitHub (only structure checked).
- The time order of the seals ("P1-P8 sealed before the first run"), taken from the existing README and VERIFIED, not re-derived from original_history.
- The brief PDF, the course announcements, Ludovico's oral statements and the 4/12 confirmation of the new brief form.
- That the `notes.md` section for the V52 reading and `figure_arms.py` exist (they come from sister lists not yet applied).
- The contents of arms/README.md and logs/README.md beyond the paths and sentences read in proposte-resto-repo.md.
- No clean-context rereading of the full eight-entry list by a second reader, only my own reading of each source.
`````
