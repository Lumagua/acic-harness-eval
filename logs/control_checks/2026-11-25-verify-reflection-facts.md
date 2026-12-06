# Source check of the fact sheet for the Reflection, then of its corrections

- **When:** 2026-11-25 18:03 to 18:07 UTC (two turns of the same subagent).
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `4c55500b`), started
  with a clean context: it saw only the first prompt below. It was resumed once with the follow-up prompt.
- **Tool calls it made:** 23 Bash, 8 Read.
- **Used for:** `docs/reflection_facts.md`, written on 25/11 before any score. The first report checked the sheet as
  written: 67 rows, 62 supported, 3 stronger than their source, 1 wrong (a percentile copied from `notes.md`, where
  it was wrong: corrected there too), 1 with no source; it also listed the cells that argued instead of stating a
  fact. All were corrected. The second report checked the 12 changed items: none wrong, and four more wording points,
  then fixed with its wording. Those last four changes were not checked again. The source of the R8 row stays
  `logs/remedy-log.md`: in the submission repository that path holds the English text the reader checked.
- **Not checked by the reader** (its own list is at the end of each report): the commit times of the seal, the
  numbers of C against B and of C-all against C beyond `notes.md`, and the text of the Blackboard announcement.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `fe073ce282c98f66…`). Prompts and reports are copied unchanged by a script.

## Prompt

`````text
You are an independent source checker. You did not write the document under check. Work read-only: do not create, edit or delete any file, and do not run git commands that change anything (no checkout, no commit, no stash). Write your report in English.

**Document under check:** `/Users/monacelli/Documents/acic-eval/docs/reflection_facts.md`. It is a fact sheet: tables of rows "Fact | Value | Source". Your job: for EVERY row of sections 0, 1, 2, 3, 5 and 6, open the source(s) the row names and decide whether the row is supported by them. Section 4 and any cell marked *after 29/11* or *to do* hold no value yet: for those, only check that the named file is a plausible future location (skip `results/*.csv` and `results/headline.json`, which do not exist yet), and do not count them.

**Hard limits (the experiment's scores are not open yet):**
- NEVER open anything under `/Users/monacelli/Documents/acic-eval/truth/`, never run `score.py`, `analysis.py`, `t13_open_scores.sh`, and never compute any accuracy of an arm against a truth. You only compare text and numbers in the sheet with text and numbers in the sources.
- Do not read `PROJECT_MEMORY.md` as a source (it is not one).

**Where the sources are.** The sheet uses the paths of a future public repository. Map them like this:
- `notes.md`, `report/error_analysis.md` (called `EA`), `predictions/…`, `analysis_plan/…`, `analysis_inputs/…`, `calibration/…`, `costs/…`, `logs/remedy-log.md`, `docs/design/…` → the same relative path under `/Users/monacelli/Documents/acic-eval/`.
- "amendment" → `/Users/monacelli/Documents/acic-eval/docs/design/design-spec-amendment-2026-11-25.md`.
- `arms/<ARM>/<path>` → the file `<path>` of the git repository `/Users/monacelli/acic-arms/<ARM>` AT ITS FREEZE TAG: `b-freeze` for B, `c-freeze` for C, `c-all-freeze` for C-all. Read it with `git -C /Users/monacelli/acic-arms/<ARM> show "<tag>:<path>"`. Shell trap: the shell is zsh; if you put the tag in a variable write `"${tag}:path"` with braces, never `"$tag:path"`.
- `notes.md` is long (about 1,070 lines): find the section a row names with grep for the heading (e.g. `## T10`, `## T11`, `## Exploratory arm C-all`) and read that section in full; do not rely on a keyword hit alone.
- Shell traps: use `/bin/ls <folder>` (never a bare `ls`), `/usr/bin/find` instead of `find`; do not read an exit code after a pipe.

**What to report for each row.** One of:
- `OK` — the source says this (numbers equal after rounding as shown; dates and times equal; a quotation in double quotes must appear in the source word for word).
- `STRONGER` — the row says more than the source supports (give the source's own wording).
- `WRONG` — the source says something else (give what it says, with file and line or heading).
- `NO SOURCE` — the named source does not contain it; say where you did find it, if anywhere.
Also check the arithmetic the sheet itself contains (for example 77 × 11 × 3 = 2,541; the split of the 44 errors into 16 + 14 + 14 against the three tables of part 2 of the error analysis; the count of checks V1–V42).

Also answer two questions about the sheet as a whole:
1. Does any cell contain an argument, a conclusion or a ready-made sentence for the Reflection rather than a fact with a source? (The sheet must hold facts only: the page is written by the student alone.) Quote any such cell.
2. Is any fact stated in the sheet contradicted elsewhere in `notes.md` or the error analysis (for example a later correction)?

**Format of your final message (it is the whole deliverable, returned as text; write no file):**
- a first line with counts: rows checked, OK, STRONGER, WRONG, NO SOURCE;
- a table: section, row (first words of the Fact cell), verdict, and for every non-OK row the evidence (file, heading or line, the source's wording) and a proposed corrected wording;
- the answers to the two questions;
- a last section "Not checked", listing anything you could not open or did not verify, and why.
Be exact; do not soften a verdict, and do not mark a row OK that you did not open the source for.
`````

## Report

`````text
67 rows checked: 62 OK, 3 STRONGER, 1 WRONG, 1 NO SOURCE. (The 3 "after 29/11" rows, row 64 of section 2 and row 86 of section 3 were skipped. In section 1, row 46 was checked only for the plant-side ranges already fixed.)

I did not open truth/, scores, or PROJECT_MEMORY.md. I ran no scorer. No file was written or changed.

**Arithmetic in the sheet**
- 77 × 11 × 3 = 2,541, and the notes (C-all build 1) agree.
- V1–V42 count is 42. The two Ludovico rows are V41 and V42.
- Errors: table 2.1 holds E1–E15 and E36, which is 16. Table 2.2 holds E16–E25, E37, E38, E41, E42, which is 14. Table 2.3 holds E26–E35, E39, E40, E43, E44, which is 14. Total 44, with no gaps or repeats. The 16 + 14 + 14 split is right.
- The six cost figures equal `costs/per_arm.csv` after rounding (A3 3.9945 rounds to 3.99).

**Non-OK rows**

| Section | Row (first words) | Verdict | Evidence | Proposed wording |
|---|---|---|---|---|
| 0 | The syllabus asks: what went wrong, why… | NO SOURCE | `notes.md` 24/11 only says the announcement of 21/11 was found in a Business-course session transcript (lines 588-591). It does not record what the Reflection must cover. The amendment ("It comes from") gives only "code, README, error analysis and a one-page Reflection". The wording is in the auto-memory file `~/.claude/projects/-Users-monacelli-Documents-acic-eval/memory/individual-ai-project-submission.md`: Reflection "following the reflection points of the syllabus (Appendix B: what went wrong, why, what it implies for relying on the agent next time)". That memory file is a paraphrase, not the announcement. | Cite the announcement's own text (Blackboard, the instructor, 21/11 08:06) or that memory file, and say it is a paraphrase. Do not cite `notes.md`. |
| 1 | Threshold: "coverage of at least 90% in every cell (stricter in C-all … because of the added cells)" | STRONGER | EA V28 says only "90% coverage per cell (B, C); stricter in C-all". The C-all spec (F7) says why it is stricter. The gate becomes "an uncertainty-aware assessment against 95%". A cell fails if the Bonferroni upper bound (K = 11) is below 0.95, or if coverage is below 0.90, "the floor of decision 12, kept". "Because of the added cells" is the sheet's own reading. | "Coverage of at least 0.90 in every cell (B, C). In C-all that floor is kept, and a cell also fails if the Bonferroni (11 cells) upper bound of its coverage is below 0.95 (spec F7)." Sources: EA V28; `arms/C-all/docs/specs/2026-11-17-satt-aipw-design.md`, F7. |
| 2 | What the rule was calibrated on: "95th percentile 0.82" | WRONG | `calibration/summary.csv` row q95, column pair_diff_over_se, is 0.8145, so 0.81. I recomputed it from `calibration/seed_pairs.csv` (1,155 rows) and got 0.8145. `notes.md` T11 says "q95 0.82", so the notes are the wrong side. The median 0.20, the maximum 2.38 and the 1,155 pairs are right. | "95th percentile 0.81 (0.8145)". The error is in `notes.md` line 232, so fix it there too. |
| 5 | A has three runs of the same prompt; the spread across them is the only measure of run-to-run noise | STRONGER | `analysis_plan.md` section 4 says nothing about noise. Spread is defined in section 2 (line 54): "S = max − min of the three run-level RMSEs". It is used in P3 and P9, which sit in section 4. "The only measure of run-to-run noise" appears nowhere. `calibration/` is a second seed-noise measure, for B's code. | "A has three runs of the same prompt. The spread of A is defined as the max minus the min of the three RMSEs (`analysis_plan/analysis_plan.md`, section 2)." Drop "the only measure…". |
| 5 | B, C and C-all are one run each, in a fixed order, by a person who was learning along the way | STRONGER | `design-spec.md` decision 8 says: "B and C are a single realization each, in a fixed order, and Ludovico learns along the way". C-all is not in it, since the spec predates C-all. The notes say C-all has no human decision inside it (and so does row 3 of the same section). | "B and C are one run each, in a fixed order, with Ludovico learning along the way (design-spec decision 8). C-all is one run, made after them, with no human decision inside (`notes.md`, C-all)." |

**Minor wording points on rows I marked OK**
- Section 3, "R8: every option is shown…". The remedy log says "ogni gruppo di opzioni" (each group of options). EA E28 says "every option". The public file is `remedy-log.en.md`; I checked only the Italian `logs/remedy-log.md`.
- Section 3, "C: 3 (4 min)". The notes say the 4 minutes are estimated. Add "(estimated)".
- Section 1, "C-all against C … 0.24". The 0.24 was measured in build 2, before the fix. The estimates did not change in the fix, so it still holds.

**Answers to the two questions**

1. Cells that argue or conclude instead of stating a fact with a source:
   - Section 1, Threshold: "(stricter in C-all than in B and C because of the added cells)". It is an explanation, and it is wrong, as above.
   - Section 5: "the spread across them is the only measure of run-to-run noise in the project". This is a conclusion about the design.
   - Section 3 heading, "The person in the loop was steered by the control session". EA 2.4 says he "may have been steered" (E28) and "received a recommendation" (E29). The heading asserts it as fact. Change it to "may have been steered".
   - Section 3, last row (a skipped row): "C-all against C is the only evidence, and it changes all 12 findings at once". It is an argument.
   - Section 2, "What the comparison shows, in the notes' words": it is a quotation, but it is the Reflection's own thesis in finished form. Consider dropping the quote or keeping only its source.
   - Section 1, "Where β comes from … the same plant runs that the gate then scores". It is factual in the plan (choice 35), but the phrasing already carries the in-sample argument.
   - Row 0.3 states the thesis, but as a record of Ludovico's decision N5, which is acceptable.

2. Facts contradicted elsewhere:
   - The q95 of 0.82 in the sheet comes from `notes.md` T11. `calibration/summary.csv` and `seed_pairs.csv` say 0.8145.
   - I found no other contradiction in `notes.md` or the error analysis. Later sections (24/11 and 25/11) correct other things, such as the V37 run count and the 42/40 check counts. None touches a sheet fact.
   - `notes.md` lines 597-603 still say "40 errors"; EA and the sheet say 44, and EA is the later and correct one.

**Not checked**
- Commit times (seal 17:29, run start 18:05) were taken from EA V15, the named source. I did not open the git history for them.
- I did not recompute V31's 2.7e-10 from the answer files, or the 1.10–2.15, 1.44, 0.24, 1.45 and 0.68–4.11 figures. I checked them only against the notes and the sheet.
- I did not open Astra's rollout to check the 98.7 s. I used `notes.md` T11.
- I did not check the remedy log's English public version.
- I did not check the future-file locations for the "after 29/11" cells beyond noting that `results/*.csv` and `results/headline.json` do not exist yet. I did check that `analysis_inputs/own_validation.csv` exists and holds the plant ranges (B 0.9351–0.9957, C 0.9004–0.987, C-all 0.944–1.000).
- The sheet's `arms/C-all/...` spec source is not a "start from" source for the first 143 lines of B's spec. I checked that B's, C's and C-all's specs begin with the same bytes as B's `b-freeze` spec (sha256 `0d0222a3…`).
`````

## Follow-up prompt

`````text
The coordinator sent a message while you were working:
Follow-up check of the rows changed after your report. The sheet `/Users/monacelli/Documents/acic-eval/docs/reflection_facts.md` was corrected; read it again from disk. Same rules as before: read-only, English, never open `truth/`, never run the scorer or the analysis, do not use `PROJECT_MEMORY.md` as a source.

Check ONLY these changed or added rows against their sources, with the same four verdicts (OK / STRONGER / WRONG / NO SOURCE):
1. Section 0: the row on the announcement of 21/11 (now declared a paraphrase whose source text is not in the repository). Verdict here: is anything in it presented as verified that is not?
2. Section 0: the new last row ("The case names in the headings below are the amendment's, shortened; E28 is recorded as 'may have steered' …").
3. Section 1: "Threshold" (now with the rule of C-all's spec, F7).
4. Section 1: "Where β comes from" (reworded).
5. Section 2: "What the rule was calibrated on" (95th percentile now 0.81).
6. Section 2: "The control session's reading of the result" (the quotation was removed; only the pointer is left).
7. Section 3: the heading of the section.
8. Section 3: "E28: the remedy" (now against `logs/remedy-log.en.md`, entry R8 — check the English file this time).
9. Section 3: "His interventions and minutes per arm".
10. Section 3: the last row ("C-all (all 12 findings accepted) against C (4 accepted)").
11. Section 5: all four rows.
Also: `notes.md` line 231 now reads "q95 0.81 (written here as 0.82 until 25/11; `calibration/summary.csv` has 0.8145)". Confirm it matches the file.

Then answer again, for the whole sheet as it is now: does any cell still contain an argument, a conclusion or a ready-made sentence for the Reflection? Quote each one.

Final message (text only, no file): a first line with counts; a table of the rows above with verdict and, for non-OK rows, evidence and a proposed wording; the answer to the question; a "Not checked" section.

Address this before completing your current task.
`````

## Follow-up report

`````text
Follow-up: 12 items checked (11 rows plus the notes.md line). 10 OK, 2 OK with a pointer to fix (items 1 and 9), 0 STRONGER, 0 WRONG, 0 NO SOURCE. Item 8 is OK on content, but the sheet still names the Italian file.

Items 1, 9 and 11 are in the "Minor findings" list below the table.

| # | Row | Verdict | Evidence / proposed wording |
|---|---|---|---|
| 1 | Sec. 0, announcement of 21/11 | OK, with a pointer to fix | The content matches the auto-memory file `individual-ai-project-submission.md`: one page, the syllabus reflection points, Appendix B, what went wrong, why, and what it implies for relying on the agent. The row says it is a paraphrase and that the text is not in the repository. Nothing in it is presented as verified. One imprecision: "kept in the control session's notes" is not `notes.md`, which only records that the announcement was found (lines 588-591). It is the memory file. Proposed: "kept in the control session's memory file". |
| 2 | Sec. 0, "case names … E28 'may have steered'" | OK | EA E28 says "the framing may have steered the choice". EA 2.4 says "may have been steered". Amendment N5 gives the three cases. |
| 3 | Sec. 1, Threshold | OK | EA V28 gives 90% per cell for B and C, and "stricter in C-all". The C-all spec F7 says: fails if the one-sided upper bound at level 1 − 0.05/K (Bonferroni over 11 cells) is below 0.95, or if ĉ < 0.90 ("the floor of decision 12, kept"). |
| 4 | Sec. 1, Where β comes from | OK | `plan.md` choice 35: "the largest \|pooled bias\| over the binding cells of the primary gate". Claim C019 gives 0.0193 (S-extrap), and C040 says β comes from the same plant runs. |
| 5 | Sec. 2, calibration 95th percentile 0.81 | OK | `calibration/summary.csv` gives 0.8145. I recomputed the same value from `seed_pairs.csv` (1,155 pairs) in the first pass. |
| 6 | Sec. 2, "control session's reading of the result" (pointer only) | OK | `notes.md` T11 build 2 has a "**Reading:**" passage. EA L2 exists. The row now holds no wording of its own. |
| 7 | Sec. 3, heading "The person in the loop and the control session" | OK | It is neutral, and consistent with EA E28 and E29. |
| 8 | Sec. 3, E28 remedy R8, "every group of options … costs … can gain" | OK on content | `logs/remedy-log.en.md` R8, "Remedy": "every group of options presented to Ludovico has both what it costs and what it can gain". "Group" is now correct. The source cell still reads `logs/remedy-log.md` (the Italian file). Change it to `logs/remedy-log.en.md`, since that is the file in the public tree. |
| 9 | Sec. 3, interventions and minutes per arm | OK, with a pointer to fix | `costs/interventions.csv`: B 2 and 8 min, C 3 and 4 min, C-all 0, A 0. "Estimated" is in `notes.md` line 610 ("C 3 (4 minutes, estimated)") and in the C interventions log note. `notes.md` T11 does not give these totals. Proposed source: `notes.md`, 24/11 ("Costs of C-all and interventions per arm"). |
| 10 | Sec. 3, last row "all 12 findings accepted against C (4 accepted)" | OK | It is an "after 29/11" row, so I did not count it. The facts are right: C accepted findings 2, 9, 11, 12, which is 4 (`arms/C/logs/interventions.md`). C-all accepted all 12 (notes). |
| 11 | Sec. 5, four rows | OK | Row 1 matches `design-spec.md` decision 8 (B and C, fixed order, "Ludovico learns along the way"). Row 2 matches notes C-all ("No human decision inside the arm"). Row 3 matches `analysis_plan.md` section 2, line 54: "S = max − min of the three run-level RMSEs". Row 4 matches the notes: C-all was decided on 19/11 after B and C were seen to give the same answers. |
| 12 | `notes.md` line 231 | OK | It reads "q95 0.81 (written here as 0.82 until 25/11; `calibration/summary.csv` has 0.8145)". That equals the file (0.8145). q99 1.15 and max 2.38 also match (1.1453, 2.384). |

**Minor findings outside the numbered list**
- Section 0, "The three cases he chose: … the person in the loop steered by the control session (E28, E29)". It still states "steered" as fact. It also sits next to the new "may have steered" row, and the amendment's N5 wording is "guided".
- Section 3, "The same error again, 24/11". EA E35 does not call it the same error. `notes.md` (24/11 errors) says "R8's kind of error, in a prompt to a model instead of a presentation to Ludovico".

**Do any cells still hold an argument, a conclusion or a ready-made sentence?**
- The sheet's preamble and section 1, 2 and 3 headings are largely clean.
- Remaining items, in order of weight:
  1. "The three cases he chose: L1; L2; the person in the loop steered by the control session (E28, E29)". It asserts the steering as fact. Proposed: use N5's words, "the person in the loop guided by the control session (E28, E29)".
  2. "The same error again, 24/11". It is a conclusion that the sources do not make. Proposed: "A similar error, 24/11 (the notes call it 'R8's kind of error')", or just "Another case, 24/11".
  3. "The thesis he chose: a check that shares its input with what it checks cannot fail". It is a thesis, but it is recorded as Ludovico's decision N5 and sourced, so it is acceptable as a record. Leave it, or mark it as quoted from N5.
  4. The section 2 heading "The agreement with Terra that the spec made certain" is EA's L2 title and is already a conclusion. Row 20 says the headings are the amendment's. Check whether you want a neutral title, for example "The agreement with Terra".
  5. The quotation "this PASS is in-sample and means 'not rejected by this gate', not evidence of 95% coverage on new files" is the agent's own sentence, so it is a fact about what the agent wrote. It is not the sheet's conclusion.
- No other cell contains a ready-made sentence.

**Not checked**
- I did not re-verify the unchanged OK rows from the first pass.
- I did not read `logs/remedy-log.en.md` beyond R8.
- I did not locate the original Blackboard text. It is in a Business-course session transcript outside this repository.
- I did not open the "after 29/11" cells beyond row 10's counts.
- I did not recompute the V31 or C-all/C figures from the answer files.
- I did not open `truth/`, run the scorer, or use `PROJECT_MEMORY.md`.
`````

*5/12/2026, at Ludovico's request: in this file the surname of the course's instructor was replaced by "the instructor" (1 place); no other word was changed and no line above moved. The text as it was is in this repository's history, which goes to the private history repository.*
