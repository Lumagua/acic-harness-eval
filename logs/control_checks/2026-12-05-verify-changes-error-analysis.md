# Reader's check of the changes of 5/12 in the error analysis

- **When:** 2026-12-05 16:55 to 2026-12-05 16:59 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 18 Bash, 2 Read.
- **Asked to check:** the text of `report/error_analysis.md` changed on 5/12 (working tree, before the commit),
  against the rows and their sources, without reading the checks made that day before the change.
- **What was done with it, the same day.** Corrected with the reader's facts: "Every agent arm" and "sample average
  treatment effect" in "The task", with the source of the numbers of datasets; the headline number defined at its
  first mention; V39 and V51 named as reviews of the evaluator's own code and documents, not of the agents' output;
  "the row, or the bullet for L1 and L2"; the sentence on the two checks that passed on a shared input now points to
  what the rows V41 and V52 say of themselves; the paragraph on the reading of V52 opens with "by his account" and
  names where the script's run is recorded; the note on the seven control sessions gives their ordinals and says that
  a row dated on a day with two sessions does not tell which ran the check; the paragraph "Changed on 5/12" says the
  last session's dates were extended; "Dates are day/month of 2026".
- **Not changed:** the title "The errors that matter most" (three of its seven entries are limits or a finding of
  the truth, as its first sentence says); terms the first screen uses before "Who is who" defines them; the 28 checks
  "about process" are not listed by id.
- **Not checked again:** the corrections above.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `20e3d5d7eac1a686…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only reader with a clean context. Do not modify, create or delete any file in `/Users/monacelli/Documents/acic-eval`, do not commit, run no script of the repository that writes files. Your own throwaway scripts go under `/private/tmp/claude-501/s/592274572521/scratchpad/reader-ea-5dec/` only. Write your report in English.

Repository: `/Users/monacelli/Documents/acic-eval` (a student's course project: an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets; arms A1–A3 = the agent alone, B = the agent in a harness, C = B plus a second lab, C-all = exploratory). The file `report/error_analysis.md` was changed today (5/12/2026) in the working tree; it is not committed. The diff against HEAD is `/private/tmp/claude-501/s/592274572521/scratchpad/ea_5dec.diff`, and `git show HEAD:report/error_analysis.md` gives the earlier text. I did not write the earlier checks you may find in `logs/control_checks/`: do not read the files there dated 2026-12-05, so that your reading is independent. Your job is to find what is wrong, stronger than its source, unsupported, dangling or unclear in the NEW text. Open the source each time.

1. By script: every row id (V…, E…, TR…) of the HEAD version is present exactly once; list the rows whose text changed (expected: V5, E7, E10) and say what changed in each; the headings are unchanged.
2. The head of the document, in order: "The task", "In short", "Where the agents' output was tested rather than accepted", "The errors that matter most", then "This document has two parts…" and "Who is who". For every sentence of the three new blocks ("The task", "Where … tested", the box of seven entries) say SUPPORTED, STRONGER THAN ITS SOURCE, WRONG or NO SOURCE FOUND, against `TASK.md` and against the rows of the document itself (E11, E13, L1, L2, E28, E50, TR1; V22, V26, V27, V29, V30, V39, V42, V47, V49, V51, V52) — compare each line of the box with its row.
3. The counts in "In short" (52 checks: 28, 11, 8, 1, 4; 50 errors: 16, 15, 19) still agree with the rows; the reworded sentence on the three recomputations of the headline number (V41, V47, V52) against those rows; the two reworded sentences on checks that passed while sharing their input with what they check (head and section 2.4) against L1 and L2.
4. The new paragraph under the table of section 1.7, on a reading of check V52 by sample that the student, Ludovico, did on the evening of 4/12. Verify everything a file can verify: rows 2, 117 and 232 of the sheet `work` of `checks_spreadsheet/headline_recompute.xlsx` (read it with `openpyxl`, `data_only=True`, never save it) hold the three ids; column T of those rows against the three numbers quoted, and the relative differences ("at most a relative 2.1e-8"); the headline cell's formula in the sheet `results` (`data_only=False`); the eight join checks; `mean_diff_sq_error` in `scores/compare_B_vs_A1+A2+A3.json`. Then judge the wording: does anything in the paragraph, in "Who is who" or elsewhere in the document say or imply that he ran check V52 itself, or any other check he did not run? (The row V52 must still give only a date, "1/12", in its last cell: check.) Is it clear which statements are his account and which were verified by a script? The paragraph says his account is kept in `notes.md`: say whether `notes.md` has it yet (it is being written today; if it is missing, just report it).
5. Part 2: the new opening sentences (the course's terms by row: "silent choice E2, E9, E12; code that runs but is wrong E6, E13, E20, E33, E44; early "done" E7, E10, E11; unclear instruction E27; missing context E30"; the order of ids), the new first sentences of 2.2 and 2.3, and the changed cells of E7 and E10: check each id against the "Cause" cell of its row, and each count ("the first seven rows (E16–E22)", "the other eight", "(E26, E45, E48)").
6. "Who is who" and the note "The seven control sessions, in order, with their dates and models" under "When each part was written": the same seven, dates and models as `README.md` (section "Who did what") and `logs/model_calls.csv`? (The last session's dates are 3–5/12.) Does a reader still find, from a row that says "control session, 16/11", which session it was?
7. The last paragraph of "When each part was written" ("Changed on 5/12 …"): does it list every change in the diff, and nothing that is not in it?
8. Cross-document: compare the new text with `report/analysis.md`, `report/reflection.md` and `README.md` as they are in the working tree now (they are also being changed today): any contradiction in numbers, names of things, section references or in what is said of who did what?
9. Read the first screen (the first 45 lines) as a grader with two minutes who has not seen the project: is anything unclear, undefined or misleading? List at most six points, the most serious first.

Report format: numbered as above; for each statement the verdict and the file and line (or the command and its output) you relied on; for every problem, the smallest correction that would make the text true, in English. Then what you did not check. Brief; no praise.
`````

## Report

`````text
Reader report on report/error_analysis.md (working tree, 5/12). No file in the repository was touched. My scripts are in /private/tmp/claude-501/s/592274572521/scratchpad/reader-ea-5dec/. I did not open the 2026-12-05 files in logs/control_checks/.

**1. Rows and headings (script: b.py, x.py in that folder)**
- OK. 106 row ids (V, E, TR) in HEAD and in the working tree, each exactly once, none added or removed. L1 and L2 are bullets, not rows.
- Rows whose text changed: exactly V5, E7, E10.
  - V5: "PEHE" became "PEHE (the error on individual effects)".
  - E7: "early "done": " was prefixed to the cause cell.
  - E10: "early "done": " was prefixed to the cause cell.
- The headings are unchanged and in the same order.
- V52 is unchanged, and its last cell is still only "1/12".
- Counts by script: 52 V rows and 50 E rows.

**2. The new blocks, sentence by sentence**

*"The task" (lines 3–6)*
- "same 77 development datasets", "231 measurement datasets": SUPPORTED by `report/analysis.md` l.82. NO SOURCE in `TASK.md`, which gives no numbers. The paragraph cites only `TASK.md`.
- "true effect withheld", the SATT, the 95% interval, the per-unit estimate, "build and test": SUPPORTED by `TASK.md`.
- "Every arm was given…": STRONGER THAN ITS SOURCE. `TASK.md` is the brief given to the agent arms. The reference arms (R-BART, R-OLS, …) are scripts, not given a task. Smallest fix: "Every agent arm".
- "average treatment effect on the treated (SATT)": `TASK.md` says "sample average treatment effect on the treated". Minor; add "sample".
- "The scores compare those answers with the truth": SUPPORTED.

*"Where the agents' output was tested" (lines 26–30)*
- V22/V42 (claims against cited files): SUPPORTED.
- V26/V27 (re-implementation by a second lab; the pointer to L2): SUPPORTED.
- V49 (B and C on 231 datasets, A1–A3 on 3 each): SUPPORTED.
- V47/V52 (recomputation from answers and truth): SUPPORTED.
- "reviews by readers that did not do the work (V29, V30, V39, V51)": partly STRONGER.
  - The V29 row itself says "analyst-side reviewers (Claude)".
  - V39 tests the control session's analysis code (E33), not the agents' output. V51 tests the four documents.
  - Smallest fix: title "Where the work was tested rather than accepted", or move V39 and V51 out of the list.
- "What each kind caught is in 2.4": SUPPORTED.

*The box (lines 32–58), each entry against its row*
- E11: SUPPORTED. Date 21/11, background job, `plan.md`, found by Ludovico, early "done" all match the row.
- E13: SUPPORTED.
- L1 (22/11, stress cells, fallback, constant from the same plant runs, "agent said so"): SUPPORTED.
- L2 (19/11, 76 of 77, "executable contract", cannot show a shared error): SUPPORTED.
- E28 (19/11): SUPPORTED. The row also says "C's answers came out equal to B's"; the box leaves that out, which is acceptable.
- E50 (30/11, 4 seconds, stored fits, found from the run time, "could not fail"): SUPPORTED.
- TR1 (79.7%, 17 of 18, no threshold fixed): SUPPORTED.
- Intro "Seven entries of Part 2, one line each; the id opens the row": slightly WRONG. L1 and L2 are bullets, not rows.
- The heading "The errors that matter most": NO SOURCE. It is a judgment, and 3 of the 7 are not errors, as the paragraph itself says. Suggest "Seven entries that show the main kinds of finding".

**3. Counts and reworded sentences**
- 52 = 28 + 11 + 8 + 1 + 4. Checked by script and by hand: the id lists give 11, 8, 1, 4, and 28 is the remainder.
- 50 = 16 (E1–E15, E36) + 15 (E16–E25, E37, E38, E41, E42, E49) + 19. All agree with the rows.
- V41/V47/V52 sentence: SUPPORTED. V41 starts from the per-dataset files, V47 from `answers/satt.csv` plus `truth/datasets.csv`, and V52 from the answer tables plus the truth table. All three ran after 26/11 (30/11, 30/11, 1/12).
- "Two checks passed while sharing their input… (L1, L2)", in the head and in 2.4: STRONGER THAN ITS SOURCE, because it counts only two.
  - The document says the same of V41 (line 223) and of V52 ("Both share the inputs and the definitions").
  - E50's first re-run also passed on an input that already held the answer.
  - Smallest fix: "Two of the limits (L1, L2) come from checks that passed while sharing…; V41, V52 and E50 say the same of themselves."
- "such a pass cannot show a fault in what the two share" fits L2. For L1 the gap is that the constant was fitted on the data the gate scores, not a fault in a shared input. Smallest fix: "cannot show that it holds outside what it was fitted on".

**4. Paragraph under 1.7 (lines 226–236)**
- Verified by script (openpyxl, data_only):
  - Rows 2, 117, 232 of `work` hold 5136cd7c78, ce3297ab84, 9c9a4bacdd.
  - Column T: −4.636425519e-05, 1.425554784e-04, −8.518537737e-06.
  - Relative differences from his three numbers: 6.2e-9, 4.0e-9, 2.08e-8. "At most a relative 2.1e-8" is correct.
  - The six input sheets exist (truth_datasets, sd_y, B_satt, A1_satt, A2_satt, A3_satt).
  - The headline formula is `=AVERAGE(work!T2:T232)` (`results!B3`).
  - The eight join checks (B13:B20) equal their expected values.
  - `mean_diff_sq_error` is 0.00010516288158712545 and the cell is 0.00010516288158712572. "0.000105163 as displayed, against 0.00010516288…" is correct.
- Unverifiable by any file: that he did any of it, the calculator step, and "six significant digits" or "three digits displayed". The script shows agreement to about 8 digits, so "six" is safe. Nothing contradicts it.
- Does it imply he ran V52 or another check? No.
  - The row V52 still gives only "1/12".
  - The paragraph says "not a fourth recomputation" and "not counted among the 52".
  - The script is explicitly "not by him".
  - "Who is who" says "a person's reading of one check, V52, on three of its rows".
- Weak points in the wording:
  - Only the digit-agreement clause carries "by his account". All his other acts (looked up, found, read, compared) are stated as fact. Smallest fix: begin with "By his account,".
  - The script run is attributed to "a Claude Code session" with no session id and no kept file. The paragraph says only his account is kept.
  - The sentence "A check run by a model… is not the same as a check run by a person" suggests that checks run by a person exist. Every table row is run by a model or a script; the reading under 1.7 is the only person's reading.
- notes.md does NOT have his account yet.
  - `grep` for the three ids, "by sample" and "05/12" gives nothing.
  - The last section is "04/12, 20:45 — Final build…".
  - There is no 5/12 section, although the document cites "`notes.md`, section of 5/12" (line 429–430) and "his account, in `notes.md`" (line 236). Both references dangle until it is written.

**5. Part 2 openings**
- Course terms by row, checked against the Cause cells:
  - Silent choice E2, E9, E12: OK.
  - Code that runs but is wrong E6, E13, E20, E33, E44: OK.
  - Early "done" E7, E10, E11: OK.
  - Unclear instruction E27: OK.
  - Missing context E30: OK.
  - No other Cause cell uses these terms, and the ids are in order.
- "E47 was removed on 1/12": consistent with "Changed on 1/12".
- 2.2: "first seven rows (E16–E22)" is correct. "The other eight" are E23, E24, E25, E37, E38, E41, E42, E49, which is eight and matches the described topics.
- 2.3 "(E26, E45, E48)": SUPPORTED (a step launched by the person, a decision, a choice). E28 and E29 also involve him, but they are agent errors, so the list is acceptable.
- Changed cells of E7 and E10 are consistent with their causes.

**6. "Who is who" and the session note**
- The seven sessions, dates and models match README l.280–283 (Opus 5.5 ×2; Opus then Fable; Fable ×2; Opus; Fable 3–5/12).
- `logs/model_calls.csv` matches for the first six: e836e272, 0b010367, 9ef180f3, 4c55500b, dfe8c4ec, 95b60250. For the seventh, 9287f035, the CSV says only "3/12", not "3–5/12". The note cites the CSV for "3–5/12". Smallest fix: update the CSV date or drop the CSV citation for that date.
- Reader traceability is only partial.
  - "Who is who" says "the seven, numbered in order", but the note has no ordinals and no session ids.
  - A row "control session, 16/11" is unambiguous (first). Boundary dates are not: 18/11 (1st or 2nd), 24/11 (3rd or 4th), 30/11 (4th or 5th), 1/12 (5th or 6th), 3/12 (6th or 7th).
  - Smallest fix: write "1st (16–18/11) … 7th (3–5/12)" in the note.
  - Also, `model_calls.csv` says the notes and commits call the sixth session "seventh". That is not in the document.

**7. "Changed on 5/12" paragraph (lines 429–439)**
- It lists every change in the diff, with these points:
  - WRONG: "Moved without change: the dates and models of the control sessions". The date changed from "the last, on 3/12" to "the last, on 3–5/12". Fix: say it was moved and the last date was extended to 3–5/12.
  - Not listed: the new pointer sentences in "Who is who" ("the seven, numbered in order… in the note under…"). Its mention of "a clause in Who is who" covers only the V52 pointer. Add the second.
  - "Where the evidence is" is verified identical in text. The re-wrapping of the Arm A paragraph is not itself a change; only the "mean of three runs" wording is.
- Nothing is listed that is not in the diff.

**8. Cross-document**
- Every V, E, TR and L id cited in README, `analysis.md` and `reflection.md` exists. The section refs (1.4, E43) are valid.
- No numeric contradiction found:
  - 77 and 231 agree with `analysis.md` l.82.
  - A's RMSE 0.018 equals `arm_summary` "A (mean of the three runs)" at 0.01839.
  - Reflection: 76 of 77, 12 findings, 8 rejected, three changing the estimator and interval, all consistent with L2, V30 and E28.
  - `analysis.md` l.308 says the headline number was recomputed "three times (V41, V47, V52)", consistent with the head.
- README and `analysis.md` say nothing of his V52 sample reading. That is consistent, but it makes `error_analysis.md` the only place where he is credited with a check.
- README l.272–285 "who wrote what" is consistent with the note, except for the 3–5/12 vs CSV point in item 6.

**9. First screen as a grader (at most six, most serious first)**
1. The first screen never says what the project is (an AI agent estimating causal effects, trusted or not). "Arm", "A1–A3, B, C, C-all", "harness", "Codex/Terra/Astra", "control session" and "Ludovico" are used before they are defined. "Who is who" is at line 64, after the box.
2. "The headline number" appears at line 13 and is never defined on the first screen. It is B's squared error minus A's, defined only in V52 at line 221.
3. The box mixes errors, two limits and a truth finding under "The errors that matter most". It uses undefined terms (gate, stress cells, plant runs, "executable contract", "declared", early "done"). It reads as jargon to someone who has not seen the project.
4. The date format (day/month) is stated in README but not here. "4/12" and "5/12" are ambiguous for a US reader.
5. The "In short" list gives ids for categories of 11, 8 and 4 checks but none for the 28 "process" checks, which is a residual. The grader cannot see what the 28 are.
6. "Two checks passed while sharing their input" reads as the complete list, but V41, V52 and E50 are of the same kind (see item 3).

**Not checked**
- `report/VERIFIED.md` and the 5/12 control-check records (by instruction).
- Facts in the rows beyond what the box and openings cite, such as the arms' own reports (17 of 18, 11 of 12) and the E11 evidence in `notes.md`.
- Whether the 77 development datasets were given to every arm (no data in the repository).
- Whether Ludovico really did the three-row reading.
- Excel recalculation (I read stored values only).
- Any README or `analysis.md` text not touched by the cross-reference scan.
`````
