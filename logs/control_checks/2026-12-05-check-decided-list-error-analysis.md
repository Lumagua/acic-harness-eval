# Check of the decided list of changes to the error analysis, before applying it (5/12)

- **When:** 2026-12-05 16:44 to 2026-12-05 16:51 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 30 Bash, 2 Read.
- **Asked to check, before anything was applied:** the list of changes to `report/error_analysis.md` that Ludovico
  decided on 4/12 in a review session (the list is kept outside the submission tree), against the rows and their
  sources.
- **What was done with it:** every fix the checker gives was taken into the text that was applied on 5/12; the
  record of the reading after the change says what was found then.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `ef5635d5b1cb66a6…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only checker with a clean context. Do not modify, create or delete any file in `/Users/monacelli/Documents/acic-eval` or `/Users/monacelli/acic-harness-eval`, do not commit, and run no script that writes there. Throwaway scripts and copies go only under `/private/tmp/claude-501/s/592274572521/scratchpad/chk-ea/`. Write your report in English.

Context. `/Users/monacelli/Documents/acic-eval` is a student's course project (an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets). Its document `report/error_analysis.md` carries the "Verification" axis of the mark (20%: "What you checked, how you checked it, and against what. Evidence that the agent's output was tested rather than accepted. The method is what is marked") and is the "Error analysis" the course asks for; the full rubric is `/Users/monacelli/acic-final-review/work/RUBRIC.md`. A review session wrote a list of changes that the student approved. The list is in Italian, in:
`/Users/monacelli/Library/Application Support/Claude/side-session-notes/local_bb62344a-b48f-4d8f-91ca-4560b4122c90/proposte-error-analysis.md`
The binding part is the section "Deciso da Ludovico", and inside it "Elenco finale (4/12, 23:28)" with its ten numbered points, its "Ordine della testa dopo le modifiche", its "Da non applicare", and the section "Per la sessione delle correzioni" that follows. The proposed English texts are in sections A–C of the same file (B1–B3, C1–C9). I am the session that will apply the list; before I do, I need an independent check of it. Do not take the list's own claims of "checked" for granted: open the sources.

For EACH of the ten points to apply:
1. Correctness: is every statement, number and row id in the proposed English text supported by the rows of `report/error_analysis.md` it summarises and by their sources (`notes.md`, `results/`, `scores/`, `logs/`, `checks_spreadsheet/`)? For the box "The errors that matter most" (seven entries: E11, E13, L1, L2, E28, TR1, E50) compare each line with its row, word by word.
2. Point 1 is a paragraph on a reading of check V52 that the student, Ludovico, did himself on the evening of 4/12 (three rows of the workbook `checks_spreadsheet/headline_recompute.xlsx`, a calculator, the headline formula). Verify everything in it that a file can verify: the three ids are rows 2, 117 and 232 of the sheet `work`; the values of column T for those rows (read the workbook with `openpyxl`, `data_only=True`, without saving it) against his three numbers, and the relative differences the paragraph states ("at most a relative 2.1e-8"); "six significant digits in rows 2 and 232 and the three digits displayed in row 117"; the formula of the headline cell (`=AVERAGE(work!T2:T232)`, sheet `results`); "the eight join checks"; `mean_diff_sq_error` in `scores/compare_B_vs_A1+A2+A3.json`; that `satt`, `sd_y` and the four estimates of the three ids in the input sheets equal the row. Say exactly which words of the paragraph rest only on his account (they must stay worded as his account). The paragraph must not say or imply that he ran V52 itself, and V52's own row must keep only its date: check that.
3. Does any new text say more than the rows support, or weaken a caveat?
4. Consistency with `report/analysis.md`, `README.md`, `report/reflection.md`, `docs/reflection_facts.md` as they are now and with the changes decided for them (sections "Deciso da Ludovico" of `proposte-analysis.md`, `proposte-readme.md`, `proposte-reflection.md`, `proposte-resto-repo.md` in the same notes folder). In particular: the summary at the head counts 52 checks by kind (28, 11, 8, 1, 4) and point B2 moves V41 between kinds: do the counts still add up to 52 after B2, and does every id list match?
5. Is it a real improvement for a grader with little time, neutral, or worse? One line of reason.
6. Mechanics: can the "text of today" each change quotes be found exactly once in the current file (HEAD `49fd01c`)? Would any change remove a row, renumber an id or change a row whose text the list does not mean to change? Section numbers (1.1–1.8, 2.1–2.5) must stay as they are: say if any change moves or renames a section and which cross-references in the four documents would then be wrong.

Then, for the whole list:
7. The order of the head that the list prescribes: write out the resulting first screen as headings and first words, and say whether a grader finds, in this order, what was checked, how and against what.
8. Standing rules, any conflict: no row of checks or errors removed, no id renumbered; no document says that Ludovico ran a check he did not run; who ran V52 is not added; the records that say who ran each check are not cut.
9. `report/error_analysis.md` ends with a section "When each part was written": the list should add a dated line for these changes. Say whether it does, and draft the line if it does not.

Report format: a numbered list, one entry per decided point, with a verdict OK / PROBLEM / RISK and, for every PROBLEM or RISK, the exact fix you recommend (in English, ready to use) and its source. Then points 7–9. Then what you did not check. Be specific and brief; no praise.
`````

## Report

`````text
CHECK OF THE "ELENCO FINALE (4/12, 23:28)" for report/error_analysis.md (HEAD 49fd01c). Read-only; scratch scripts only in /private/tmp/claude-501/s/592274572521/scratchpad/chk-ea/.

How I checked: the whole error_analysis.md, the notes file (sections B1-B3, C1-C9, Deciso, Elenco finale), the four other "Deciso" sections, TASK.md, notes.md, results/arm_summary.csv, scores/compare json, the workbook (openpyxl, data_only=True, not saved; git status empty, file mtime 1/12 12:38), and a whitespace-normalised count of every quoted "text of today" in the file.

== Point 1: paragraph on Ludovico's reading of V52 ==
Verdict: RISK (facts correct; three wording fixes).
Verified from files:
- Rows 2, 117, 232 of sheet `work` are 5136cd7c78, ce3297ab84, 9c9a4bacdd (first, middle, last row). Column T is `d`, formula `=P2-AVERAGE(Q2:S2)`.
- T2 = -4.636425518834988e-05, T117 = 1.4255547843371487e-04, T232 = -8.518537736843649e-06. Relative differences from his numbers: 6.2e-09, 4.0e-09, 2.076e-08. So "at most a relative 2.1e-8" is true.
- Rounding: his values and the cells agree at 6 sig digits in rows 2 and 232 (-4.63643e-05, -8.51854e-06) and at 3 digits in row 117 (1.43e-4). This is true, but weaker than the data: his numbers have 9 digits and agree to about 8.
- Sheet `results`: B3 = `=AVERAGE(work!T2:T232)`, value 0.00010516288158712572. Rows 13-20 are the eight join checks, and all equal their expected column (0 x6, 1, 1). scores/compare_B_vs_A1+A2+A3.json `mean_diff_sq_error` = 0.00010516288158712545 (relative difference 2.6e-15).
- For the three ids, `satt`, `sd_y` and the four estimates (also low/high) in the six input sheets equal columns B, C, D, G, J, M of `work`. This holds in headline_recompute.xlsx and in inputs.xlsx. The six sheets exist.
- V52's row stays "1/12". The paragraph does not say or imply he ran V52.
Rests only on his account: that he did any of it; "on the evening of 4/12" (his "11:15-11:23" read as 23:15-23:23 by the review session, not a file fact); that he looked the ids up (Cmd+F) and what he saw; that the three numbers were done with a calculator; that they "agree ... to six digits / the three digits displayed" (the cells are format General with default column width, so what the screen displays cannot be read from the file); that he read the formula and found the eight checks equal; that the headline "as displayed" was 0.000105163 (consistent with the stored value, but only his reading). "Four estimates" is the session's gloss of his word "values". The script comparison is the review session's, not his.
Fixes:
a) Make the script's author explicit: replace "Compared afterwards by script with the cells' stored values, his three numbers differ by at most a relative 2.1e-8." with "A script run afterwards by a Claude Code session, not by him, compared his three numbers with the cells' stored values: they differ by at most a relative 2.1e-8." Source: my recount above (6.2e-9, 4.0e-9, 2.1e-8).
b) Keep the 6-digit and "three digits displayed" claims inside his account: "…recomputed `d` for the three rows … and, by his account, they agree with the cells to six significant digits in rows 2 and 232 and to the three digits displayed in row 117." Source: the cells are General format, so the file cannot show the display.
c) Add "It is not counted among the 52 checks." The list says "Niente riga V53", and the head, README and facts card all say 52. Without the sentence a grader may see an uncounted check.
d) The sentence added to "Who is who" says "a person's reading of one of them", and "them" has no antecedent. Use "; a person's reading of one check, V52, on three of its rows, is under the table of 1.7." Do not write "the only" or "one check was run by a person": E11 and E32 were found by Ludovico.
e) Order of work: the paragraph says "what is kept of it is his account, in `notes.md`", but `grep` finds no trace of his account in notes.md today (the three ids are absent). Write the notes.md section first, with tools/note_section.py. It must carry the same limit: his account, not verified by a file, except the items I recounted.

== Point 2: B1, B2, B3 ==
B1: RISK (mechanics and wording).
- The list quotes "A check that shares its input with what it checks did not fail (L1, L2)." as the text of today for both places. It occurs exactly once (head, wrapped over lines 14-15). In 2.4 the sentence is different: "...did not fail: the in-sample gate (L1) and the agreement with Terra (L2)." and "did not fail" occurs exactly twice. Anchor the 2.4 replacement on that actual sentence.
- Wording for L1: "cannot show a fault in what the two share" fits L2. For L1 the weakness is that the widening constant was fitted on the runs that the gate scores. Optional clearer head wording: "…and such a pass cannot show whether what was fitted or implemented on the shared input holds beyond it: the plant runs for C-all's gate (L1), the spec for the agreement with Terra (L2)." Keep the proposed text if you prefer; it is not false.
B2: OK. Counts are unchanged: V41 stays among the 8 (see point 4). All three claims hold: V41 reads scores/<arm>/datasets.csv (recompute_headline.py); V47 and V52 start from the answers and the truth. Text of today (wrapped across lines 8-9) is found once. Keep the closing ";" of the bullet.
B3: OK. Row "A (mean of the three runs)" has rmse 0.018398 (the mean of 0.01750, 0.01857, 0.01913), pooled 0.018410. "0.018 ... 0.021 for B" is supported. Text found once. Improvement: small.

== Point 3: box "The errors that matter most" (E11, E13, L1, L2, E28, TR1, E50) ==
Verdict: RISK.
Line by line against the rows: E11, E13, L2, E28, TR1 and E50 match word for word. Nothing is added except short omissions, all harmless. Sections are right: E11/E13/L1/L2 in 2.1, E28/E50 in 2.3, TR1 in 2.5. E11's "Found by Ludovico, comparing plan.md with the files" is supported by the arm's own log (arms/C-all/mistakes.md, "How found: Ludovico, comparing plan.md with the files") and by the row. Problems:
1) Lead sentence "Seven rows of Part 2, each in one line: where it was, how it was found, what it was traced to." is wrong for three entries. L1 and L2 are bullet paragraphs, not rows, and Part 2 itself calls them "limits that are not coding errors". TR1 is a finding of the truth. None of the three has a "how found" or a cause (the notes file admits this). Fix: "**The errors that matter most.** Seven entries of Part 2, one line each; the id opens the row. L1 and L2 are limits, not coding errors, and TR1 is something only the truth showed; where a row gives how it was found and what it was traced to, the line says so."
2) L1 line omits that a prespecified fallback had already failed. The row says "A first prespecified fallback left both failing. The agent then widened…". Fix: "the arm's gate failed on two stress cells and a prespecified fallback left both failing; the agent then widened the intervals by a constant taken from the same plant runs the gate scores, and the gate passed. The agent said so. The pass is not an independent validation." This also matches the new Reflection sentence ("After the prespecified remedy failed…").
3) Order: E50 (2.3) comes after TR1 (2.5). Put E50 right after E28 so the entries follow the document order.
4) E28 line drops the row's "declared: the framing may have steered the choice". It does not claim steering, so this is not a weakened caveat. Optional: add "declared as possibly having steered the choice".
Improvement: yes, the strongest change of the list.

== Point 4 (C2, C3) ==
C2: RISK (overstates).
- "an independent re-implementation of C and of C-all (V26, V27)": L2 says the spec was an "executable contract", so independence is limited. V26 itself says "See L2 for what this does not show".
- "the answers run again from outside the arm (V49)": V49 covers B and C on 231 datasets, A1-A3 on three datasets each, and not C-all.
Fix: "a re-implementation of C and of C-all by a second lab from the same spec (V26, V27; L2 says what this cannot show); the answers of B and C run again from outside the arm on all 231 datasets, and those of A1-A3 on three datasets each (V49)". The V22, V42, V29, V30, V39, V51 and V47/V52 items match their rows. Optional, and not in the list: add "; one person's reading of V52 on three rows (1.7)" so the person is on the first screen.
C3: RISK (small). "Every arm received the same 231 simulated datasets" omits the 77 development datasets that TASK.md gives them to build and test on (TASK.md lines 14-15). SATT definition, 95% interval and per-unit estimate are TASK.md lines 18-24. Fix: "Every arm was given the same 77 development datasets to build and test on and answered for the same 231 measurement datasets, with the true effect withheld, and returned for each ...". Improvement: yes, since the file never says what the arms did.

== Point 5 (C4) ==
Verdict: PROBLEM for the "By term" sentence; OK for the two labels.
The id lists are exact against the rows (silent choice E2, E9, E12; code that runs but is wrong E6, E13, E20, E33, E44; early "done" E11 plus E7 and E10 once labelled; unclear instruction E27; missing context E30). The text-of-today anchors for E7 and E10 are found once each. But "The other causes fit none of the five" is a new classification claim stronger than the rows (E3, E5, E43, E50, E32 could be argued). "2.4 groups them" is also too much: 2.4 groups only some. Fix: "The other causes are given in the row's own words and are not forced into one of the five; 2.4 groups several of them by what caught them."

== Point 6 (C5) ==
Verdict: RISK, low.
2.3 sentence: 2.3 has 19 rows; "16 of 19" holds, but "three record a step or a decision of the person" is not exact: E28 (he rejected the group) and E29 (his question) also record the person. Fix: "…; some record a step or a decision of the person (E26, E45, E48)." 2.2: E16-E22 (7) and E23, E24, E25, E37, E38, E41, E42, E49 (8) is right. E37 is Codex's usage limit, not a default. Fix: "Codex's defaults and its usage limit". The head's "15 of the harness and the tools" is not contradicted.

== Point 7 (C9) ==
Verdict: RISK, low. Facts hold (E36 in 2.1, E37/E38 in 2.2, V43 before V41, E47 absent). "Ids were given in the order the rows were added" cannot be verified from the file (E43 versus E41/E42). Safer: "Ids were given as rows were added, not by section, so a table can skip numbers; E47 was removed on 1/12 and ids are not renumbered."

== Point 8 (PEHE gloss) ==
OK. First occurrence is V5 (the row text "values worked out by hand (RMSE, bias, coverage, PEHE, bootstrap)" occurs once). "the error on individual effects" is consistent with analysis "Measures".

== Point 9 (C7) ==
Verdict: RISK, medium.
Moving "Where the evidence is" (unnumbered, e.g. "### Where the evidence is" or a bold paragraph before 1.1) is harmless; do not number it 1.0. Moving the dates and models of the seven control sessions to the end loses what lets a reader resolve "control session, 16/11" in each row and "the fifth control session" in 1.8 (the list is the numbering). README line 155 uses "third to the seventh". Fix: keep in "Who is who" the sentence "'control session' in a row means the one of that date; the seven, numbered in order, with their dates and models, are in the note under 'When each part was written'", and move the list verbatim, keeping the order and `logs/model_calls.csv`. The records of who ran each check are kept. Improvement: neutral; slightly worse if the pointer is missing.

== Point 10 (C8, E43) ==
Verdict: RISK, low. The anchors are found once ("corrected, and five missing errors added (E36–E40). R9:"; "R9: `report/VERIFIED.md` says for each report file"; "…2026-12-01-verify-removals.md`)"). The short cell drops the caveat of the original, "The last rewordings follow the reader's own text and were not checked again", while saying "all are corrected in this version". Fix: end the cell with "; the last rewordings were not checked again (note E43)." The note must carry every sentence word for word. E43 is cited by analysis.md line 272 for "17 of 71", which stays in the note. Keep the note as a bold paragraph under table 2.3, not a heading. Improvement: marginal; skipping is safe.

== Cross-cutting checks ==
Point 4 (counts): after B2 the counts still add up: 28+11+8+1+4 = 52 and the sets are disjoint. The 11 are V2, V23, V26, V27, V29, V30, V31, V33, V39, V40, V51. The 8 are V1, V6, V22, V37, V41, V42, V47, V52. The 1 is V28. The 4 are V44, V45, V46, V50. The 28 are all others (I listed them). V1-V52 are all present (52 rows). B2 does NOT move V41 between kinds; it only describes it. The head counts, README, the facts card (52, 50 errors) and analysis T2 ("three times (V41, V47, V52)") stay consistent. Part 2 head: 50 E rows, 16+15+19 holds. The paragraph of point 1 says "not a fourth recomputation", consistent with "three routes" in 1.7.
Point 6 (mechanics): all text-of-today anchors are found exactly once except the 2.4 quote of B1 (see above) and the "did not fail" fragment (twice). No change removes a row, renumbers an id or changes a row beyond E7, E10, E43 and V5 (intended). Section numbers 1.1-1.8 and 2.1-2.5 stay if the moved paragraph and the E43 note are not headings. References that depend on numbers: analysis.md line 100 ("1.4"), reflection_facts lines 23 ("2.4"), 88 ("1.4 and 1.7"); none would break. The only name that moves is "Where the evidence is"; no other document cites it. VERIFIED.md row and test_report_verified.py must be updated (sha256).
Point 7 (first screen after the list): "# Error analysis" / "**The task.** Every arm received…" / "**In short.** Part 1 lists 52 checks (V1–V52). By what each one sets the work against:" with 5 bullets (28, 11, 8 with B2's three-route clause, 1, 4), then "Part 2 lists 50 errors…" and B1 / "**Where the agents' output was tested rather than accepted.** Claims drawn at random…" / "**The errors that matter most.** Seven rows of Part 2…" + 7 bullets / "This document has two parts. Part 1 lists what was checked, how, and against what…" / "**Who is who.** The analyst agent is…". A grader finds what was checked and against what in "In short" and the C2 line, and examples of how in C2. The sentence that says where the what/how/against-what columns are comes only after the box. The person appears on the first screen only as "Found by Ludovico" in E11. The V52 reading is in the last block (Who is who) and under table 1.7. Acceptable; the optional clause for C2 above helps.
Point 8 (standing rules): no conflict found. No row removed, no id renumbered (E47 stays absent). No new text says he ran a check he did not run: the box says "Found by Ludovico" only for E11, which the row and the arm's log support; point 1 says "read" and "checked by sample". Who ran V52 is not added, and V52's row keeps "1/12". The records of who ran each check are kept if C7 follows fix 9. README's "What Ludovico decided" list, if a V52 entry is added, must reuse the words "read the workbook of V52 and checked it by sample".
Point 9 ("When each part was written"): the list mentions "la riga in «When each part was written»" only in the last section and does not draft it. Draft (as a new paragraph after "Changed on 3/12"):
"**Changed on 5/12, after the scores, on the list of changes that Ludovico decided on 4/12** (`notes.md`, section of 5/12). Added at the head: the task, a line on where the agents' output was tested rather than accepted, and the box "The errors that matter most", each entry taken from its row. Reworded: the two sentences on checks that passed on an input they share with what they check (head and 2.4); the sentence on the three recomputations of the headline number (head); A's RMSE in 2.1 (the mean of its three runs); the first mention of PEHE (V5); the label early "done" in E7 and E10; the cell of E43, whose full text is in the note under table 2.3. Added: the opening sentences of Part 2 (the course's terms by row; the order of ids), of 2.2 and of 2.3; a paragraph under table 1.7 with Ludovico's reading of V52 by sample on the evening of 4/12, which is his account and is not counted among the 52 checks, and a clause in "Who is who" that points to it. Moved without change: the dates and models of the control sessions, to a note under this heading; "Where the evidence is", to the start of Part 1. No row was removed, no id renumbered, no section renumbered, and the row V52 is as it was. All of this text was written after the scores. `report/VERIFIED.md` says what was checked after this change."
(Delete the "Moved" sentence if C7 is skipped, and the E43 clauses if point 10 is skipped.)

== Not checked ==
- Whether notes.md or the Excel UI really show his displayed digits; who typed the pasted account ("L'ho scritto io" is his word) and the 23:15-23:23 time.
- The wording of README/analysis/reflection after their own changes, beyond the decided sections of the four proposte files; word counts; the other three documents' texts for sentences not named in those sections.
- "Ids were given in the order added" against notes.md; sentences of C5 beyond the row counts; the test run and VERIFIED.md row mechanics; the copy in ~/acic-harness-eval (not opened); Part-2 terms beyond a grep of the file.
`````
