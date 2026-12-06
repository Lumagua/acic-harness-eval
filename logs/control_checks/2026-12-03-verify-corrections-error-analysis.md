# Reader's check of the corrections of 3/12 in the error analysis

- **When:** 2026-12-03 11:31 to 2026-12-03 11:37 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 35 Bash, 2 Read, 1 bash.
- **Asked to check:** the changes of 3/12 in `report/error_analysis.md` (working tree, before the commit): the
  summary at the head, the new order of the sections, the count of the control sessions, the reworded sentences, the
  chronology moved to the end.
- **What was done with it, the same day.** Corrected with the reader's facts: V31 is now covered by the summary's
  wording ("another arm's answers"); the summary's last sentence and the last bullet of 2.4 were narrowed (V2, V23,
  V29 and V30 are not about process or agreement between implementations); the second control session's dates are
  18–23/11, here, in the README and in the index; "who or what ran it" for "which session, model or script"; E43 says
  "every reading of a document"; the line of 1/12 in the chronology points to `notes.md`, not to `VERIFIED.md`; the
  introduction of 1.7 gives the date of the opening; "Ludovico started the script", as in V44; the row V52 cites
  `checks_spreadsheet/inputs.xlsx` (the inputs were moved there that day).
- **Not changed:** the sentence of 2.5 "The checks run before the scores were about whether each arm did what it
  said", older than these changes, which the reader finds stronger than the rows V1, V2, V5, V23 and V30; the sentence
  "A check run by a model on a model's work is not the same as a check run by a person"; "control session in a row
  means the one of that date", not unique on the days with two sessions.
- **Not checked again:** the corrections above.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `c3998d59882d61d2…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only reader with a clean context. Do not modify, create or delete any file in the repository, do not commit, and do not run any script of the repository that writes files. Your own throwaway scripts go under /private/tmp/claude-501/s/592274572521/scratchpad/readerA/ only. Write your report in English.

Repository: /Users/monacelli/Documents/acic-eval (a student's course project: an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets). The file `report/error_analysis.md` was changed today (3/12/2026) in the working tree; it is not committed yet. The diff against HEAD is /private/tmp/claude-501/s/592274572521/scratchpad/ea.diff, and `git show HEAD:report/error_analysis.md` gives the earlier text. I wrote the changes; your job is to find what is wrong, stronger than its source, unsupported or dangling in them. Do not take my word for anything: open the source each time.

What changed, and what to check for each point:

1. A summary "In short" was added at the head. (a) Classify the 52 rows V1–V52 yourself, from each row's own cells, into the five kinds the summary names (process: format, isolation, seals and freezes, repeatability, tests of the tools / an independent implementation, a reference or a reader that did not write the work / a number or a claim recomputed by another route / the harness arm's own gate on data its agent planted / the arms measured against the withheld truth). Then compare with the summary's counts (28, 11, 8, 1, 4) and its id lists, and name every row you would put elsewhere, with your reason. (b) Count the error rows per table of Part 2 (the summary says 50 = 16 + 15 + 19), the limits (L1, L2) and the rows TR1–TR4. (c) Each sentence of the summary's last paragraph must already be supported by the body (2.4, 2.5): say if any is stronger than the body.

2. Sections were reordered: the section against the truth is now 1.6 (it was 1.7); V41, V42, V47 and V52 are gathered in a new 1.7; 1.8 keeps V48–V51. (a) Verify by script that every row id (V…, E…, TR…) of the HEAD version is still present exactly once, and that the only rows whose text changed are V51, E28, E43 and TR3. (b) Find every reference to a numbered section ("1.6", "1.7", "1.8", "1.1 to 1.5" and so on) in `report/error_analysis.md`, `report/analysis.md`, `README.md`, `report/VERIFIED.md` and `docs/reflection_facts.md`, and say whether each points to the right section under the new numbering (in `report/VERIFIED.md` the long rows are a dated history: list the references there that use the old numbering, do not judge them wrong). (c) The two short introductions of 1.7 and 1.8: is every statement supported by the rows' "By, when" cells and by row E45?

3. "Who is who" now says there were seven control sessions, with dates and models: 16–18/11 and 18–24/11 on Claude Opus 5.5; 24/11 on Opus 5.5 and then Fable 5.2; 24–30/11 and 30/11–1/12 on Fable 5.2; 1–3/12 on Opus 5.5; the last, on 3/12, on Fable 5.2. Sources: the headings of `notes.md` (each carries a session id) and the transcripts. The transcripts are outside the repository: backup copies in ~/acic-evidence/control-transcripts/ (ids e836e272, 0b010367, 9ef180f3, 4c55500b, dfe8c4ec, 95b60250) and the running session ~/.claude/projects/-Users-monacelli-Documents-acic-eval/9287f035-*.jsonl. They are private working conversations: read from them, by script, ONLY the fields `timestamp` and `message.model` of each line, never the text, and quote nothing from them. Report the first and last timestamp and the models of each id, and whether the sentence agrees. Note that `README.md` (section "Who wrote what") must give the same seven with the same dates and models: compare the two.

4. Reworded sentences, each against its source:
   - "Each check below says when it was run and, in most rows, which session, model or script ran it." Check the last column of every row of Part 1.
   - The last bullet of 2.4: "Every check in 1.1 to 1.5 is about process, format, repeatability or agreement between implementations, except the arms' own gates (V28) … None compared an arm's answers with the withheld truth of the measurement data." Is it true of every row of 1.1–1.5?
   - End of row E43: "Every round up to 30/11 found something; the first that found nothing contradicted by the sources was the reading of the passages removed on 1/12". Sources: `report/VERIFIED.md` and the records in `logs/control_checks/` (list them and check each round).
   - Row V51: "for the other three, S1 to S3 of the decisions file, they only located the passages". Source: `logs/control_checks/2026-11-30-final-blind-review-decisions.md`.
   - Row E28: "the group that would have changed the estimator and its interval (findings 1, 3 and 4)". Sources: `notes.md` (section "T11 — how Codex enters arm C", the parts on the spec review and "How the spec review was framed"), `docs/reflection_facts.md`, and the review itself, ~/acic-arms/C/logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md. Also compare with how `report/analysis.md` (section 2, "C's answers equal B's") and `report/reflection.md` describe the same three findings.
   - Row TR3: "the intervals are on average 1.4 times as long as C's (mean length 0.121 against 0.086)". Source: `results/arm_summary.csv`.
   - L1, new sentence: "The widening left the 231 estimates as they were and made each interval 1.10 to 2.15 times as long as before it, 1.44 in the median". Recompute it: `git -C ~/acic-arms/C-all show 5df7926:answers/satt.csv` (before) and `git -C ~/acic-arms/C-all show 388dca7:answers/satt.csv` (after); check also that the second equals the frozen answers (tag `c-all-freeze`), and the source the sentence cites in `notes.md`.

5. The chronology that opened the document is now the last section, "When each part was written". Compare it with the two paragraphs it replaces (the HEAD version, lines 3–13): is any fact lost or changed, given the new section numbers? Check the new statements: "with V41 and V42 as rows still to do" (see `git show 9e72ec3:report/error_analysis.md`), "Changed on 1/12" and "Changed on 3/12" (against `report/VERIFIED.md`, `notes.md` and the diff).

6. Two things the document must not do. It must not state or imply who ran check V52 (its last cell says only "1/12"), and it must not say that Ludovico ran a check himself (row V44 says he started the script that opens the scores, which is true and stays). Flag any sentence, new or old, that does either.

Report format: one numbered list following the points above. For each statement: SUPPORTED, STRONGER THAN ITS SOURCE, WRONG or NO SOURCE FOUND, with the file and line (or the command and its output) you relied on. Then a short list of what you did not check. Be specific and brief; no praise, no summary of the project.
`````

## Report

`````text
READER A REPORT. Nothing in the repository was written, committed or modified. My scripts are in /private/tmp/claude-501/s/592274572521/scratchpad/readerA/. I did not open the four untracked `logs/control_checks/2026-12-03-readers-*.md` files, so my reading stays independent of other readers.

Verdicts use your labels: SUPPORTED, STRONGER THAN ITS SOURCE, WRONG, NO SOURCE FOUND. Line numbers are those of the working-tree `report/error_analysis.md` (EA) unless a file is named.

**1. The summary "In short" (EA 3–17)**

(a) Classification of V1–V52.
- The counts and id lists are internally consistent: 11 + 8 + 1 + 4 = 24, so 28 rows remain, and the 28 remaining ids are exactly the ones I would call process. I agree with all but a few placements:
  - **V31 (C against B) is misplaced.** It sits in the "independent implementation / reader" group, but C kept B's estimator by design (notes.md "B and C give the same answers"; E28; L2). It compares two arms' output files. It belongs under repeatability or "recompute by another route", not under an independent implementation. STRONGER THAN ITS SOURCE.
  - **V5 and V38 are borderline.** Their "Against what" cell is a hand-worked or plain-loop reference. The summary does say "tests of the tools" go under process, so this is a defensible overlap. V6 is similar, and sits correctly under "recompute".
  - **V23 and V25 are borderline but fine.** V23 compares the arms' estimates with an OLS fit, so it is a reference and not process. V25 was run by the agent itself and is classed as repeatability. Both are acceptable.
  - **V28, V44–V46 and V50 are placed correctly.**
- Summary line 8–9 ("three recompute the headline number, all after the scores: V41, V47, V52") is SUPPORTED. The By cells give 30/11, 30/11 and 1/12, and the scores opened 26/11.

(b) Error-row counts per table (script):
- 2.1 has E1–E15 plus E36 = 16.
- 2.2 has E16–E25 plus E37, E38, E41, E42, E49 = 15.
- 2.3 has E26–E35 plus E39, E40, E43, E44, E45, E46, E48, E50, E51 = 19.
- Total 50. SUPPORTED.
- E47 is absent from both versions, which matches "ids are not renumbered".
- L1 and L2 are two bullets. TR1–TR4 are four rows. SUPPORTED.
- The 2.4 bullet "Fifteen of the 50" (E16–E25, E37, E38, E41, E42, E49) matches the 2.2 table.

(c) Summary last paragraph (EA 13–17).
- "50 = 16 + 15 + 19", "L1, L2" and "TR1–TR4": SUPPORTED.
- "A check that shares its input with what it checks did not fail (L1, L2)": SUPPORTED by 2.4 (EA 301–302). It is incomplete as a general statement, because EA 183–184 also say V41 and V52 share inputs with what they check, and neither failed.
- "The checks run before the scores were about whether each arm did what it said": STRONGER THAN ITS SOURCE. The body says it only at EA 328. Several pre-score rows are not about whether an arm did what it said: V1, V2, V5, V23 and V30.
- "Whether its estimates are close to the truth and whether its intervals cover it could only be seen against the truth (2.4, 2.5)": SUPPORTED. EA 310–311 says "whether any arm's estimates are close to the truth and whether its intervals cover it". V28 checks coverage against a planted effect, which is not the withheld truth, as 2.4 says.

**2. Section reorder**

(a) Row ids, by script.
- 106 row ids (V, E and TR) in HEAD and 106 in the working tree. None is duplicated, missing or added.
- The only rows whose full text changed are V51, E28, E43 and TR3. SUPPORTED.

(b) Section-number references.
- Inside EA, every reference is correct under the new numbering. SUPPORTED. Specifically:
  - "Against the truth (1.6)" at EA 210 is correct.
  - "1.1 to 1.5" at EA 311 is correct.
  - "V47 in 1.7" at EA 188 is correct.
  - EA 337–356 are correct.
  - 2.4/2.5 and the "(2.5, TR1)" and "(2.5, TR3)" references are unchanged and correct.
- `report/analysis.md` line 100 cites `error_analysis.md`, 1.4. 1.4 is unchanged and still holds the B gate paragraph, so it is SUPPORTED.
- `README.md` has no section-number references to EA.
- `docs/reflection_facts.md` line 88, "EA, 1.4 and 1.7", is correct. The diff changed it from "1.6" (V41 and V42, which now sit in 1.7) and 1.4 holds V21–V23. SUPPORTED. The other `EA, part 1` and `part 2` references are fine.
- `report/reflection.md` has no section references.
- `report/VERIFIED.md` has two references in row 10 that use the old numbering, listed as history, not as errors:
  - "section 1.8 (V47 to V51)". Today V47 is in 1.7 and 1.8 holds V48–V51.
  - "the list is in the document's header". The chronology list is now the last section.
  - "table 1.4" and "first bullet of 2.4" are unaffected.
- Other history: the decisions file S22 says "Tables 1.6 and 1.7 have no By, when", also old numbering. This is not a defect.

(c) The introductions of 1.7 and 1.8.
- 1.7: "These four were run after the scores had been seen" is SUPPORTED. The By cells read 30/11, 30/11, 30/11 and 1/12, and E45 says V41 was written after the numbers were seen.
- 1.7: "V41, V47 and V52 recompute the headline number by three routes" is SUPPORTED by their rows.
- 1.7: "V42 is a second sample of the arms' claims, after V22" is SUPPORTED. V42 says "among those not sampled before".
- 1.8: "V48 to V50 and V47 were added because of what they found" is SUPPORTED. In `logs/control_checks/2026-11-30-final-blind-review-decisions.md`, B1 closes with V47, B3 with V48 and E49, B4 with V49, and B9 with V50 and E48.
- 1.8: "The fifth control session (Claude Fable 5.2) ran the four" is SUPPORTED. V47–V50 are all dated 30/11, and the session's transcript is all Fable on 30/11.
- Correction to note: E45 itself mentions only V41, so the claim for V42 rests on the 30/11 date alone, not on E45.

**3. The seven control sessions**

The transcripts hold UTC timestamps. I converted to local time (UTC+1) in brackets. I read only `timestamp` and `message.model`.

| id | first → last timestamp | model(s) |
|---|---|---|
| e836e272 | 2026-11-16T17:04Z → 11-18T07:49Z (16/11 18:04 → 18/11 08:49 local) | claude-opus-5-5 only |
| 0b010367 | 11-18T07:54Z → 11-23T19:32Z (last local 23/11 20:32) | claude-opus-5-5 (plus one `<synthetic>` line) |
| 9ef180f3 | 11-24T12:06Z → 11-24T18:18Z | opus-5-5 until 13:24Z, then claude-fable-5-2 from 13:27Z |
| 4c55500b | 11-24T18:18Z → 11-30T16:25Z (24/11 19:18 → 30/11 17:25 local) | fable-5-2 only |
| dfe8c4ec | 11-30T16:26Z → 11-30T21:53Z | fable-5-2 only (plus two `<synthetic>` lines) |
| 95b60250 | 12-01T10:04Z → 12-03T11:16Z | opus-5-5 only |
| 9287f035 (running) | 12-03T11:18Z → 11:32Z | fable-5-2 only |

Verdicts:
- 16–18/11 Opus; 24/11 Opus then Fable; 24–30/11 Fable; 1–3/12 Opus; 3/12 Fable: SUPPORTED.
- **"18–24/11" for the second session: STRONGER THAN ITS SOURCE.**
  - The last timestamped line of 0b010367 is 23/11 (20:32 local).
  - The notes' heading reads "control session 18–23/11".
  - The backup file's mtime is 24/11 13:05, which is just before the third session started. That makes 24/11 defensible only as a closing time.
  - The README's "first two (16–24/11)" has the same issue.
- **"30/11–1/12" for the fifth session: SUPPORTED, but not by the transcript.**
  - The backup of dfe8c4ec stops at 30/11 (22:54, the save-state time, and LEGGIMI says it was copied then).
  - The 1/12 part rests on the notes.md headings "01/12, 09:17" and "01/12, 10:46 (session dfe8c4ec)". The live copy no longer exists.
- "Control session in a row means the one of that date" is not unique on days with two sessions (24/11, 30/11, 1/12, 3/12). The two on 24/11 share Fable after 14:27, but the 18/11 changeover also falls on a shared date.
- README comparison ("Who wrote what", lines 160–164):
  - It gives the same seven with the same models.
  - The sixth (1–3/12) on Opus, the seventh (3/12) on Fable, the fourth (24–30/11) and the fifth (30/11–1/12) all match EA.
  - It differs only in grouping "the first two" as "16–24/11" without the 18/11 split.
  - The EA/README difference is not a contradiction.
- The `logs/model_calls.csv` citation: I did not check it.

**4. Reworded sentences**

- **"Each check below says when it was run and, in most rows, which session, model or script ran it" (EA 31–33).** SUPPORTED, with exceptions in the last column:
  - V5 has no date there, only "control session (receipt `score-tests`)". The dates are in its Result cell.
  - V15 dates only the re-reading (30/11). The original dates are in its Result cell.
  - V51 and V52 give no "who", only a date. V52 says only "1/12", which is what you want.
  - "Which session" is, in nearly every row, just "control session", so the particular session is only recoverable from the date.
- **The last bullet of 2.4 (EA 310–314).** STRONGER THAN ITS SOURCE for 1.1–1.5.
  - V2 compares the data's effect scale with the paper.
  - V23 compares the arms' estimates with an OLS fit.
  - V29 and V30 are audits and reviews of method content, such as Astra's statistical findings.
  - None of these is process, format, repeatability or agreement between implementations.
  - "None compared an arm's answers with the withheld truth" is SUPPORTED. V23 compares with an OLS fit, not the truth.
- **End of E43 (EA 284).** Checked against `report/VERIFIED.md` and `logs/control_checks/`: PARTLY SUPPORTED.
  - Every reading of text before 1/12 found something:
    - 11-24-verify-error-analysis and 11-24-recheck-error-analysis;
    - 11-25-verify-analysis-draft, 11-25-verify-readme-draft, 11-25-verify-reflection-facts and 11-25-check-analysis-shortening (a restoration was needed);
    - 11-26-verify-results-text (8 interpretive sentences stronger than the numbers);
    - 11-30 check-review-gaps (12 of 55 true only in part);
    - 11-30 verify-changes (several records, one WRONG).
  - 12-01-verify-removals says nothing contradicted. That is the first. It still lists three points about VERIFIED.md.
  - 12-01-verify-v52, run later, also found only wording points.
  - Caveat: `2026-11-24-check-transcribed-inputs.md` (V40, Haiku) ended with "Mismatches: none". It is a check of transcribed inputs, not a reading of a document, but "every round" could be read to include it.
- **Row V51 "for the other three, S1 to S3 ... they only located the passages".** SUPPORTED. The decisions file lines 14–16 say this, and 55 plus 3 is 58. The 12 listed ids (B4, B6, B7, B11, S7, S8, S21, S22, S30, S31, S36, S43) match "12 true only in part". The 25/42 split for Astra and Fable also matches the id ranges in the decisions file.
- **Row E28 "the group ... (findings 1, 3 and 4)".** SUPPORTED.
  - notes.md line 281 says "estimator and interval: 1, 3, 4".
  - notes.md lines 380–383 say the same.
  - reflection_facts line 81 says the same.
  - `~/acic-arms/C/logs/codex/.../last_message.md` supports it at group level, but the three findings differ:
    - Finding 1 replaces the variance formula (the interval).
    - Finding 3 asks for clipping sensitivity (the estimate and the interval).
    - Finding 4 asks for a learner library (the estimator).
  - `report/analysis.md` line 102 and the current `report/reflection.md` line 18 use "estimator and its interval(s)". Consistent.
  - Ludovico accepted 2, 9, 11, 12 and rejected 1 and 3–8 and 10 (notes.md line 287).
- **Row TR3.** SUPPORTED. In `results/arm_summary.csv`, C-all `ci_length` is 0.12108 and C is 0.08584, a ratio of 1.411. Coverage 0.9827 matches.
  - The analysis's "median per-dataset ratio 1.45" is a different quantity from this "on average 1.4".
- **L1's new sentence.** SUPPORTED. Recomputed from `git -C ~/acic-arms/C-all show 5df7926:answers/satt.csv` against `388dca7:answers/satt.csv`:
  - All 231 `estimate` strings are identical (max difference 0.0).
  - Interval-length ratios are min 1.0952 (shown as 1.10), max 2.1453 (2.15), median 1.4355 (1.44) and mean 1.48.
  - The `388dca7` file is byte-identical to the `c-all-freeze` file (`cmp`).
  - notes.md lines 475–476 give "1.10–2.15× (median 1.44)", the source cited.
  - "Before" is the fallback-A answers at `5df7926`, not unwidened ones. This is consistent with the sentence "A first prespecified fallback left both failing", and notes.md confirms fallback A was applied there.

**5. The chronology, now the last section**

- The older statements are preserved.
  - The 26/11 and 30/11 lists match HEAD's two paragraphs, remapped to the new numbers: old 1.7 is now 1.6 and old 1.6 is now 1.7. The only loss is the aside "(E47 was removed on 1/12: ids are not renumbered)", which moved into the 1/12 paragraph.
  - The old "Section 1.8 includes one analysis the sealed plan does not contain" became "V50 is an analysis...". SUPPORTED (V50 and E48).
- "with V41 and V42 as rows still to do": SUPPORTED. `9e72ec3` (25/11 23:18) has V41 and V42 under "1.6 Ludovico's own checks" with the result cell "*to do*".
- "Changed on 1/12": E47 removed and V52 added. SUPPORTED by notes.md line 1689 (row E47 removed) and the `2026-12-01-verify-v52.md` record. "`report/VERIFIED.md` lists the other passages removed that day" is STRONGER THAN ITS SOURCE. VERIFIED describes them generically ("passages that said who had been expected to run a check, or who wrote the Reflection") but lists none. The specific list is in notes.md 1686–1691 and `2026-12-01-verify-removals.md`.
- "Changed on 3/12": SUPPORTED against the diff. Two small changes are not named in it:
  - The removal of "and the table keeps them apart" from "Who is who" (EA 33).
  - The renumbering "(1.7)→(1.6)" in 2.1.
- The sealed-plan sentence "29/11 moved to 26/11 (E45)" is SUPPORTED.

**6. Things the document must not do**

- **V52 and who ran it.** No sentence says it outright: the last cell is "1/12" and the 1.7 intro uses a passive. Two cues come close, and both need your attention.
  - **WRONG (stale reference): the row cites `checks_ludovico/inputs.xlsx`.**
    - A reader will read the folder name as saying the check is Ludovico's.
    - In the working tree, `git status` shows a staged rename of that file to `checks_spreadsheet/inputs.xlsx`. The cited path no longer exists (`checks_ludovico/` now holds only GUIDE.md and worksheet.md). This predates today's diff but is dangling now.
  - "recalculated in Excel" in the same row implies a person, with no name. That is only a mild cue.
- **"Ludovico ran a check himself".**
  - EA 162 says "Ludovico ran the script that opens the scores". V44 says "started the script". Make 162 say "started" so the two agree.
  - E11 (EA 225) says "How found: Ludovico, comparing `plan.md` with the files". It does not say he ran a check, but it is the closest sentence. E32 says only "Ludovico".
  - EA 33, "A check run by a model on a model's work is not the same as a check run by a person", does not claim Ludovico ran one. The 1/12 reader (`2026-12-01-verify-removals.md`, point 3) flagged this sentence as the only one still distinguishing model checks from person checks, and it is still there.
  - Outside EA, `docs/reflection_facts.md` and the notes cite the removed "his own check" idea in history only.

**What I did not check**
- The truth of the individual cells of the 52 rows beyond the ones named above, and the numbers inside V1–V52.
- Whether the summary's counts agree with the 3/12 `readers-*` files, which I avoided.
- Whether `logs/model_calls.csv` agrees with the transcripts on the session models.
- The E43 counts such as "4 wrong, 7 stronger", beyond the list of records.
- V52's spreadsheet content, and E11's source (notes.md).
- The sha256 in `VERIFIED.md`, which differs from the current file by design.
- Anything under `truth/`.
`````
