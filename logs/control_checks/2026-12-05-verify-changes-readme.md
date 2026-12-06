# Reader's check of the README restructured on 5/12

- **When:** 2026-12-05 16:57 to 2026-12-05 17:04 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 48 Bash.
- **Asked to check:** the README restructured on 5/12 (working tree, before the commit), against the sources and the
  built tree, without reading the checks made that day before the change.
- **What was done with it, the same day.** Corrected with the reader's facts: "Neither A (its three runs pooled), B,
  C nor C-all is separated from the reference BART on squared error", in both places, and the coverage of A1 against
  the other agent arms on the first screen; "C's answers equal B's, up to rounding"; the plan was sealed before any
  score but after the arms' answers existed (V15); the rows of `logs/control_checks/` and `logs/guard_proposals/`;
  in "What Ludovico decided", E29 in the entry of arm B, "may have steered the choice" in that of arm C, and the
  sentence on the interventions (none counted for A and C-all; C's minutes are an estimate); the table "Who wrote
  what" points to the paragraph on the changes of 5/12; the figure's row moved to "Scoring and analysis". The two
  pointers it found dangling (`report/VERIFIED.md` and `notes.md` for 5/12, `logs/model_calls.csv` for the sessions
  of 4–5/12) were written the same day, after this reading.
- **Not changed, at Ludovico's decision of 4/12:** the entry and the table row that say he wrote the Reflection
  himself. The reader finds that "himself" leaves out the part of the session in which he wrote it (it put questions
  to him and applied the cuts and corrections he approved) and the earlier page written by Codex; both are in
  `notes.md`, in `report/VERIFIED.md` and in the records of 30/11 and 3/12.
- **Not changed:** the titles of groups 2, 3 and 5 of the map; terms used on the first screen before "Words used
  here".
- **Not checked again:** the corrections above.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `538ec16a64c4db19…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only reader with a clean context. Do not modify, create or delete any file in `/Users/monacelli/Documents/acic-eval` or `/Users/monacelli/acic-harness-eval`, do not commit, run no script of the repository that writes files. Your own throwaway scripts go under `/private/tmp/claude-501/s/592274572521/scratchpad/reader-readme-5dec/` only. Write your report in English.

Repository: `/Users/monacelli/Documents/acic-eval` (a student's course project: an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets). The course asks for "a clear README that explains how the repo is structured and where to find each part". `README.md` was restructured today (5/12/2026) in the working tree and is not committed. The diff against HEAD is `/private/tmp/claude-501/s/592274572521/scratchpad/readme_5dec.diff`; `git show HEAD:README.md` gives the earlier text. The submission tree is built from the tracked files by `provenance/build_repo.py`; the last build, made BEFORE today's changes, is `/Users/monacelli/acic-harness-eval` (use it to check paths under `arms/` and `harness/`, which do not exist in the source repository). Do not read the files dated 2026-12-05 in `logs/control_checks/`: your reading must be independent. Your job is to find what is wrong, stronger than its source, unsupported, dangling or unclear in the NEW text.

1. Every new or changed statement in the diff, one by one: SUPPORTED, STRONGER THAN ITS SOURCE, WRONG or NO SOURCE FOUND. Sources: `results/*.csv`, `predictions/*.md`, `docs/design/*.md`, `notes.md`, `report/*.md` (working tree), `costs/interventions.csv`, `/Users/monacelli/acic-harness-eval/arms/B/logs/interventions.md` and `…/arms/C/logs/interventions.md`, `logs/control_checks/2026-11-30-final-blind-review-decisions.md`, `logs/model_calls.csv`, `report/VERIFIED.md`.
2. The section "Who did what", entry by entry (the list "What Ludovico decided", the table, the paragraph on the control sessions and on who drafted and applied the changes of 5/12). For each entry: is it supported by the file it cites? Does any entry say or imply that Ludovico RAN a check, or that he wrote the Reflection "alone" or "without an agent"? (The documents deliberately do not say who ran check V52, and must not say that he ran a check he did not run; `notes.md`, sections of 3/12, says a session asked him questions and applied the cuts he approved.) Is anything said about the models' part that understates it?
3. The first screen (title, "What this is", "The result", "Where to find each part", "How this relates to the course's brief"): each number and each statement against the result files and the reports; is the result stated with its limits (not separated is not the same as equal)?
4. The map in six groups. By script: (a) every backticked path of the HEAD README is still named in the new one, except `prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md` (removed on purpose: the two files leave the submission tree); (b) every path the new README names exists in the working tree or in `/Users/monacelli/acic-harness-eval` — expected exceptions, to be reported but not judged wrong: `arms/README.md` and `logs/README.md` (being added today), `figure_arms.py` and `results/figure_arms.png` (added today, in the working tree); (c) every top-level entry of `/Users/monacelli/acic-harness-eval` is covered by a row. Is each row's description true of what the path holds (open the path)? Is the title of each group true of all its rows?
5. "The headline result": the table and "How to read the table" against `results/arm_summary.csv` and `results/posthoc_intervals.csv`; "Reproduce the headline number": are the three commands and what is said of them unchanged in substance, and is the receipt named (`reproduce-clone-trial`) in `logs/verifiche/`?
6. What the HEAD README declared that the new one no longer declares: deviations from the sealed plan (the opening of the scores on 26/11, the intervals added after the scores), what was written by models, what is not in the repository, that the paragraph on the course's brief is the student's own statement with no written confirmation. Quote anything lost or weakened.
7. Cross-document: `report/analysis.md`, `report/error_analysis.md`, `report/reflection.md` in the working tree (changed today too). Contradictions in numbers, in the count and dates of the control sessions (seven; the last one 3–5/12), in how the result is worded, in the names of sections the README points to (it points to "Who did what", "Reproduce the headline number", "Map of the repository", and to rows of the error analysis by id: check each id says what the README says).
8. Markdown: exactly one H1; every table has the same number of cells in each row; no unescaped `|` inside a cell; headings in a sensible order. Anything that would render badly on GitHub.
9. Read the first 60 lines as a grader with two minutes who has not seen the project: can they tell what the project is, what it found, and where the analysis, the error analysis, the reflection and the code of the agents are? At most six points that are unclear or misleading, the most serious first.

Report format: numbered as above; for each statement the verdict and the file and line (or the command and its output) you relied on; for every problem, the smallest correction that would make the text true, in English. Then what you did not check. Brief; no praise.
`````

## Report

`````text
READER REPORT on README.md (working tree, 5/12). Read-only. I wrote nothing in either repository. My scripts are in /private/tmp/claude-501/s/592274572521/scratchpad/reader-readme-5dec/.
One disclosure: a repo-wide grep for section names printed a few lines from logs/control_checks/2026-12-05-*.md. I did not read those files and did not use the lines.

Most serious findings first:
A. Two pointers to records that do not exist yet: report/VERIFIED.md and notes.md (items 1.7, 2.7 and 7.1).
B. The 5/12 session story is unsourced and inconsistent (items 2.6 to 2.8).
C. The Reflection line understates the model session's part (item 2.5).
D. analysis.md is now about 2,886 words by the repo's own counter against its own 2,500 limit (item 7.7).

1. STATEMENT BY STATEMENT

First screen
- Opening paragraph (A/B/C, 231 datasets, Opus 5.5, TASK.md): SUPPORTED by TASK.md and report/analysis.md l.100-106. One nuance: every arm run in logs/model_calls.csv lists claude-haiku-5-5 next to opus (rows 2-4, 5 and others). "The same agent (Claude Opus 5.5)" matches analysis.md l.100, so this is only a footnote.
- "Does not separate the harness from the agent alone; P1 refuted": SUPPORTED. results/comparisons.csv gives mean_diff 0.000105 with interval -6.37e-05 to 2.45e-04. results/predictions_verdicts.csv gives P1 refuted. P1's rule in predictions/ludovico.md l.9 refutes on "interval includes zero".
- "No agent arm is separated from the reference BART in RMSE": SUPPORTED only for the pooled A. comparisons.csv has A (A1+A2+A3 pooled), B, C and C-all against R-BART, all with intervals that include zero. A1, A2 and A3 are never compared with R-BART one by one. The analysis wording ("seven paired comparisons ... on squared error", l.185) is exact. The README's "No agent arm" and "in RMSE" are looser.
  Smallest fix: "No comparison of A (the three runs together), B, C or C-all with the reference BART separates them on squared error (results/comparisons.csv)."
- "Which is not proof that they are equal": good, SUPPORTED.
- "The arms differ in their intervals": SUPPORTED but vague. The clearest finding is missing from the first screen. A1 covered 79.7% (results/posthoc_intervals.csv) and every other agent arm covered 95.7% or more (A2 96.5, A3 95.7, B and C 95.7, C-all 98.3). R-BART is not an agent arm. analysis.md "In short" says this.
  Fix: add "(one run of A, A1, covered 79.7% of the datasets; the other agent arms 95.7% or more)".
- Table of 7 arms: every number matches results/arm_summary.csv and results/posthoc_intervals.csv. Checked RMSE, coverage, both ends of the coverage interval and mean length for all 7 rows; the rounding is correct. SUPPORTED. The table has no row for the mean of A's three runs (RMSE 0.018, coverage 90.6%). The Reflection and analysis.md use that mean.
- "How to read the table" (RMSE, coverage target 95%, units of outcome SD): SUPPORTED by arm_summary.csv and results/report_tables.md l.3-4.
- "Intervals of the coverage added after the scores, not in the sealed plan (E48)": SUPPORTED by E48 and V50 (error_analysis.md l.353 and 248).
- Bullet "B and C are worse on individual effects (exploratory)": SUPPORTED. PEHE is 0.437 against A's 0.329. P8 is refuted and its interval is 0.096 to 0.120.
- Bullet "C's answers equal B's": slightly STRONGER THAN ITS SOURCE. analysis.md says the largest absolute difference between their estimates is 5.0e-10, and V31 covers the other files.
  Fix: "equal to rounding".
- Bullet "C-all was not more accurate": SUPPORTED. RMSE is 0.0236 against 0.0211. The paired interval -7.7e-07 to 2.8e-04 reaches zero, so "not more accurate" holds. "Less accurate" would be too strong, and the README does not say it.
- Bullet "Three of twelve predictions confirmed": SUPPORTED. P3, P11 and P12 are the confirmed rows in predictions_verdicts.csv.
  "That C would add nothing over B": P3 says "little or nothing", and analysis.md says "confirmed only in the sense that nothing changed". Acceptable.
- "B is one frozen run, made in a fixed order by a person who was learning": SUPPORTED by the arms/B/logs/interventions.md header.
- "The interval describes other datasets for these pipelines, not another run of the harness": SUPPORTED by analysis.md l.155-163.
- Brief section: see item 6. It is retained and Ludovico confirmed it on 3/12 (decisions file, S5).
  One imprecision: row 1 says "data generated locally: a dataset chosen by the student". The spec (docs/design/design-spec.md "New facts") records only "the student chooses the dataset, from Hugging Face or elsewhere". "Generated locally" is the project's own step.
  Fix: put the spec's own phrase in the third column.
- "The design" section:
  - "Scores of all arms were opened together on 26/11, three days before 29/11 (E45)": SUPPORTED.
  - "Plan sealed before any score, every arm frozen before any score": SUPPORTED by E45.
  - One-sided, as in HEAD. analysis.md l.308-309 and V15 say the decision rules were sealed after the arms' answers existed.
    Fix: add "(after the arms' answers existed, V15)".
  - "P9-P12 forecasts of the control session that he adopted unchanged": SUPPORTED (predictions/ludovico_Call.md; V15).

"Who did what" list (item 2 has the detail)
- Predictions: SUPPORTED.
- Design: SUPPORTED.
- Arm B: SUPPORTED. Interview and spec approval of 17/11 are those of B-try1 (analysis.md l.105; notes.md l.612). He chose fix 1, which the agent marked "Recommended" (arms/B/results/06_gate_failure.md). One of 13 audit findings applied (B log).
- Arm C: 4 accepted (2, 9, 11, 12) and 8 rejected (1, 3-8, 10), in arms/C/logs/interventions.md. Findings 1, 3 and 4 shown with costs only (E28). SUPPORTED, but see 2.3.
- Opening of the scores: SUPPORTED (E45; notes.md l.1232).
- After the blind review: SUPPORTED (decisions file l.19-21; B9 row "the intervals").
- Reflection "wrote it himself": see 2.5.
- Two reports approved on 4/12: SUPPORTED by notes.md l.1932 ("Sì, approvo") and by VERIFIED.md. "The changes decided after that are listed in report/VERIFIED.md": WRONG at present. See 1.7.

Other changed rows
- guard_proposals row says "three proposed shell-guard rules". WRONG or inexact. The folder's own README is titled "Two rules proposed for the global Bash guard, and one fix at the root" (R10 and R11 proposed, R12 the root fix).
  Fix: "two proposed shell-guard rules and one fix at the root (R10-R12)".
- Reproduce section: see item 5.
- logs/control_checks row, "prompts and reports of the checks run by subagents": narrower than the content. logs/README.md says "subagent or blind reviewer", and the folder also holds the Codex records and the two blind reviews.
  Fix: add "and of the blind reviews".

1.7. report/VERIFIED.md and notes.md are not updated for 5/12
- sha256 of the working tree against the rows of VERIFIED.md, which is unmodified (last commit 8717b45, 4/12):
  - README.md: file 01a927f2..., row 96d86b94... (mismatch)
  - analysis.md: file 6cefad6f..., row 17486466... (mismatch)
  - error_analysis.md: file cfd72c9c..., row eedfb6db... (mismatch)
  - reflection.md: file 5338b315..., row 9616ca3d... (mismatch)
  So the sentence "the changes decided after that are listed in report/VERIFIED.md" and the section "State of this version" ("what was checked since then ... is in report/VERIFIED.md") point at nothing. test_report_verified.py would presumably fail; I did not run it.
- error_analysis.md l.421 cites "notes.md, section of 5/12". notes.md has no 5/12 section: the last is "04/12, 20:45", and the only other "5/12" hit is old l.879. Dangling.
- Smallest fix before submission: add the 5/12 rows to VERIFIED.md with the new hashes, say what was and was not read by a reader, and add the notes.md section. Or reword the README to "the changes of 5/12 are not yet listed in VERIFIED.md".

2. "WHO DID WHAT", ENTRY BY ENTRY

2.1 No entry says or implies that Ludovico ran a check.
- The list says "decided", "answered", "approved", "chose" and "wrote".
- The table gives recompute_headline.py to Codex and recompute_from_answers.py and posthoc_intervals.py to the fifth control session.
- V52 is stated without an author ("is rerun with compare.py").
- Nothing about V52 or V41/V42 attributes the run to him. Good.

2.2 error_analysis.md (changed 5/12) now says, at l.221, that "by his account, Ludovico read the workbook of V52 and checked it by sample" on 4/12. It is labelled his account and not counted among the 52 checks.
- The README does not mention it, so there is no conflict.
- If the README is meant to say what he did himself, this is the only entry he could arguably add.

2.3 Arm C and arm B entries leave out a qualifier the sources carry.
- E28 adds "declared: the framing may have steered the choice". It was a "one-sided presentation by the control session".
- E29 (17/11): in B's interview he asked the control session about two questions, it recommended an option for each, and he followed the recommendation for one. His answer to the other is not recorded.
- The README line "Arm B ... he answered the harness's interview" omits E29.
  Fix: append to the Arm C item "(E28 says the one-sided presentation may have steered the choice)", and to the Arm B item "in two questions he asked the control session for a recommendation (E29)".

2.4 "A and C-all had none" (interventions) is STRONGER THAN ITS SOURCE.
- costs/interventions.csv counts 0 for both, but C-all's log has 5 setup rows: amendments 1 and 2, the standing rule, the reused review.
- E11 (error_analysis l.278): Ludovico found C-all's early "done" on 21/11 and a continuation rerun followed.
  Fix: "A and C-all have none counted (C-all's log holds only setup rows: his amendments and the standing rule)".
- Also "logged with its minutes": C's 4 minutes are "estimated" (notes.md l.610).

2.5 Reflection, "He wrote report/reflection.md himself, on 3/12 (report/VERIFIED.md)": STRONGER THAN ITS SOURCE and understates the model's part.
- Sources:
  - notes.md l.1743-1748: written "in a separate Claude Code session"; the session "asked him questions block by block", "applied only the cuts and corrections he approved one by one", and "compared the numbers with docs/reflection_facts.md and the analysis".
  - logs/model_calls.csv row 103: session 54c04ec5, "with questions put to him block by block and the cuts and corrections he approved".
  - decisions file S2: same.
- The table row "report/reflection.md | Ludovico, on 3/12" has the same problem. "Himself" reads as alone.
- An earlier page was written by Codex on 30/11 and revised after the blind review. The README no longer says this anywhere. HEAD said it only through the prompt row.
- reflection.md was edited again on 5/12 (git diff: three sentences, covering the expectation, the C-all rule and "next time"). Nothing in the README says who made these edits or that the page changed after 3/12. VERIFIED.md has no row for them.
- Smallest fix:
  - List: "He wrote report/reflection.md on 3/12 in a Claude Code session that put questions to him block by block and applied the cuts and corrections he approved one by one (notes.md, 3/12; decisions file, S2). It replaced a page written by Codex on 30/11 (logs/control_checks/2026-11-30-reflection-*.md)."
  - Add a sentence stating who made the 5/12 edits, or say there were none by a model.

2.6 The table row for analysis.md says the seventh control session wrote "the changes of 3/12 and of 5/12". The paragraph below says the 5/12 changes were drafted in five side sessions (Fable 5.2) with Ludovico, and applied by Sonnet subagents of the seventh. The two attributions conflict.
- The row also names README.md as "the fourth to the seventh". Today's restructure is not covered by a checked-by entry.
- Fix: make the row say "the seventh, applying the list decided with Ludovico in five side sessions (below)".

2.7 "(logs/model_calls.csv)" is cited for the side sessions and the Sonnet subagents of 4-5/12. NO SOURCE FOUND.
- logs/model_calls.csv has no row dated 4/12 or 5/12 (grep gives 0). Its last rows are 3/12.
- Its row for the seventh session (9287f035) says "3/12". The README, and error_analysis.md l.400 (also citing model_calls.csv), say "3-5/12".
- model_calls_index.py's diff adds nothing for 4-5/12.
- notes.md covers the seventh session up to 4/12 20:45 only.
- Either add the rows to model_calls_index.py and regenerate, or drop the citation and the "(Claude Sonnet 5.5)" and "five" details until they have a record.

2.8 Counting: "seven control sessions" agrees with error_analysis.md l.61 and 400, with model_calls rows 90-100, and with the decisions. Models agree: 1st and 2nd Opus; 3rd Opus then Fable; 4th and 5th Fable; 6th Opus; 7th Fable. Dates agree except "3-5/12" (see 2.7). The first two sessions' "16-23/11" is fine (16-18 and 18-23).

2.9 Other attributions in the table are SUPPORTED.
- recompute_headline.py by Codex Terra on 30/11, with receipt "recompute": supported by V41.
- recompute_from_answers.py and posthoc_intervals.py by the fifth session: supported by V47 and V50.
- Analysis and error-analysis checked-by cells: supported by the VERIFIED.md history, but stale (see 1.7).

3. FIRST SCREEN
See item 1. Limits are present: "not proof that they are equal", the single frozen run, the interval wording and the post-hoc intervals. Gaps:
- "The arms differ in their intervals" gives no direction.
- "(P1)" and "BART" appear before they are defined (P1 at l.12, defined at l.58; BART undefined until the table row).
- The sealed-plan caveat in 1 (rules sealed after the answers existed) is missing.

4. MAP
(a) Every backticked path of the HEAD README is still named, in full-path form (FREEZE.md became provenance/FREEZE.md, verifiche/ became logs/verifiche/, VERIFIED.md became report/VERIFIED.md, and so on), except the two intended: prompts/reflection_codex.md and prompts/reflection_codex_revision.md. Checked by script.
(b) Every path the new README names exists in the working tree or in /Users/monacelli/acic-harness-eval.
- Expected exceptions: arms/README.md, logs/README.md, figure_arms.py, results/figure_arms.png.
- Others flagged by the script are in-arm relative names (src/, answers/, codex/, logs/codex/, tests/, plan.md, mistakes.md and logs/interventions.md): all present in arms/B, arms/C and arms/C-all.
- data/derived is declared as left out.
- checks_ludovico/ is named only as excluded.
- gpt-6.1-terra is a model name.
- test_*.py is a glob.
(c) Every top-level entry of acic-harness-eval is covered by a row: test_*.py by glob, harness/ and the rest by name. Not covered: .gitignore and .built_by_build_repo, which are trivial.

Row descriptions and group titles, checked against the files:
- Each row is true of its path. I opened the arms, harness/ (README.md, SHA256SUMS, my-analysis, reference, skills), the checks_* folders, costs/, r_freeze/ and logs/.
- arms/B/docs holds the spec and the audit. C/codex/terra holds Codex's code. logs/probes holds one raw probe transcript, so "the logs" is plural.
- Group 3 title "The agents: the arms and the harness" is not true of every row.
  - It includes the R arms ("no agent"), arms/probe and the tools that make arms.
  - Fix: "The arms and the harness".
- Group 5 title "Checks and recomputations" is not true of figure_arms.py and results/figure_arms.png.
  - These are a figure.
  - export_knobs.R and model_calls_index.py are an export and an index.
  - Fix: add "and their outputs" or move the figure row to group 4.
- Group 2 title "fixed before the runs and before the scores" is slightly off for P9-P12. These were sealed before C-all, after A, B and C had run. The row says so.
- The predictions row says "predictions of Ludovico and of two models". P9-P12 are the control session's forecasts that he adopted, per ludovico_Call.md.
- Group 4 holds scores/, truth/ and costs/ and is fine.
- The figure row is true: the script reads only results/posthoc_intervals.csv; it needs matplotlib and writes only the PNG.

5. HEADLINE AND REPRODUCE
- The table is correct (item 1). The three commands are identical to HEAD. The paragraph on the first, second and third command is unchanged in substance.
- Trial-run paragraph: SUPPORTED.
  - logs/verifiche/20261203-121446-...-reproduce-clone-trial-60186 and ...-124335-...-70900 exist and are in the built tree.
  - Both have exit 0 and the log line "clone unchanged after the three commands: yes".
  - The scorer-rewrites-same-bytes claim comes from tools/reproduce_in_clone.py's docstring.
  - A later receipt, reproduce-clone of 4/12 on the final build, exists in the evaluator repo and not in the submission tree. The README rightly cites the trial one.
- The R 4.2.3, E49 and V48 text is unchanged and matches the rows.
- One caution: the 3/12 trial ran on an older tree than the 5/12 text. "Final version, 5/12" with receipts of 3/12 is acceptable only if the tree is rebuilt. notes.md says the final build (4/12, f1cd81a) predates today's edits.

6. WHAT WAS LOST OR WEAKENED
Kept: the 26/11 opening (E45); the post-hoc intervals (E48); the sealed-plan wording; the "no written confirmation from the instructor" sentence, with the three allowed-in-class items confirmed 3/12; "What is not in this repository" unchanged except the removed prompts; the three-command receipt.
Lost or weakened:
- HEAD's prompts row said an earlier Reflection page existed and was replaced on 3/12 (two prompt files). The new README says nothing about a Codex-written Reflection of 30/11. Fix: see 2.5.
- HEAD's "the control session" sentence "seven control sessions" kept. HEAD's "(the seventh 3/12)" became "3-5/12" with no source (2.7).
- HEAD's header sentence "The commands ... were tried in a fresh clone of a trial build on 3/12" moved into Reproduce: kept.
- The statement that the arms' rows say what was written by models: kept in "Who did what", but the Reflection line weakened (2.5).
- The sealed-plan caveat that the decision rules were sealed after the answers existed (V15; analysis.md l.308) was not in HEAD either; add it.
- "The README said only that the script rebuilds the files" etc.: n/a.
- No quote is lost beyond the above.

7. CROSS-DOCUMENT
1. VERIFIED.md hashes and the notes.md 5/12 section: see 1.7.
2. Section names the README points to ("Who did what", "Reproduce the headline number", "Map of the repository", "The headline result") match the headings. Old name "Who wrote what" survives only in docs/design/design-spec-amendment-2026-11-25.md l.296, notes.md and PROJECT_MEMORY.md. These are history, not pointers.
3. Row ids checked against error_analysis.md:
   - E28: findings 1, 3 and 4, costs only.
   - E45: opening on 26/11, decided by Ludovico.
   - E48: post-hoc intervals.
   - E49: R 4.2.3 against 4.4.0.
   - V41, V42, V47, V48, V50, V51, V52: each says what the README says.
   - Counts agree: 52 V rows and 50 E rows against the summary's "52 checks" and "50 errors".
4. Numbers agree across README, analysis.md, error_analysis.md and reflection.md: B 0.021 against A 0.018; coverage 79.7, 95.7 and 98.3; 76 of 77 files; 12 findings, 8 rejected, 3 of them; 1.44. No contradiction found.
5. Control sessions: seven everywhere. error_analysis.md says "3-5/12 ... (logs/model_calls.csv)", which the file does not support (2.7).
6. The error analysis calls Ludovico's V52 reading "his account". The README's silence on it is consistent.
7. analysis.md is now 2,886 words by tools/wc_sections.py (non-table lines), against 2,499 at HEAD. It still states a 2,500 limit at l.71, and so does the design amendment (D1).
   - The limit may have been waived on 4/12. If so, say it.
   - Otherwise this is a visible self-contradiction.
   - I checked the word count only, not whether the limit was waived.
8. reflection.md: raw `wc -w` gives 501 (HEAD 507). Without title and bullet marks about 488. VERIFIED.md says 498 against a limit of 500. Count method differs; confirm the rule.
9. reflection.md's new sentence "I expected B to outperform A due to my harness ... which I have used in many complicated projects" has no source in the repository. It is the author's own account, as VERIFIED.md says of such statements.

8. MARKDOWN
Script-checked:
- Exactly one H1 (l.1).
- Every table has a consistent cell count per row.
- No unescaped "|" inside cells, and no pipe inside code spans.
- Headings run H2, then H3 (groups 1-6 under "Map of the repository"), in sensible order.
- No trailing-whitespace problems.
- Nothing that should render badly on GitHub, assuming the tables render. I did not render it.
- Nit: the arm-contents table sits between a paragraph and the line "`src/`, `answers/` and `results/` are the parts ...", which is fine.

9. TWO-MINUTE GRADER, FIRST 60 LINES
Not at all clear:
1. The finding is hedged, with no direction. A grader reads "does not separate", "not proof that they are equal" and "the arms differ in their intervals". They cannot tell that one run of A under-covered (79.7%) or that B and C are worse on individual effects, until later.
   Fix: add the A1 sentence. See 1.
2. Undefined terms before first use: P1, "reference BART", "RMSE", "coverage", "harness", "second lab". They are defined only at l.58-64 and l.76-78. "Harness" is only glossed at l.41.
   Fix: expand each on first use, or move "Words used here" ahead of "The headline result".
3. "acic" in the title is never expanded on the first screen (it appears at l.55 as the 2016 Atlantic Causal Inference Conference data). Add "(Atlantic Causal Inference Conference 2016 data)" to the opening line.
4. The brief section (l.27-37) sits before the design and result table. The table of results starts at l.80. Consider moving the brief below "The design", or at least the three-row table to the end.
5. The "Code of the agents" row packs six paths in one cell and defers to "harness/" inside it. The Reflection row says "what went wrong, why" but not its thesis.
   Fix: for the Reflection row, say "checks that share their input with what they check".
6. The version and date ("Final version, 5/12/2026") appear only at l.307. HEAD had them at the top. The date matters because the final build predates today's text.

NOT CHECKED
- Whether test_report_verified.py fails (I did not run it; it may write nothing, but I stayed read-only).
- Whether "five side sessions" and "Sonnet subagents" exist: no record in the allowed sources.
- Whether Ludovico has read or approved today's README restructure.
- Whether the 2,500-word limit was waived.
- GitHub rendering (no render).
- Any numbers in analysis.md and error_analysis.md beyond those the README cites and the ones listed.
- Contents of the 2026-12-05 control_checks files (deliberately).
- results/knobs.csv, scenario tables, by-setting numbers.
- The exact content of logs/probes and reruns beyond file listings.
`````
