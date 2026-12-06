# Check of the decided list of changes to the analysis, before applying it (5/12)

- **When:** 2026-12-05 16:44 to 2026-12-05 16:53 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 52 Bash, 1 Read, 1 bash.
- **Asked to check, before anything was applied:** the list of changes to `report/analysis.md` that Ludovico decided
  on 4/12 in a review session (the list is kept outside the submission tree), against the result files and the
  other documents.
- **What was done with it:** the fixes that correct a statement were taken into the text that was applied on 5/12;
  the record of the reading after the change says what was found then, and `report/VERIFIED.md` what was left.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `2773d195c3c3beae…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only checker with a clean context. Do not modify, create or delete any file in `/Users/monacelli/Documents/acic-eval` or `/Users/monacelli/acic-harness-eval`, do not commit, and run no script that writes there (read-only ones such as `python3 tools/wc_sections.py report/analysis.md` are fine). Throwaway scripts and copies go only under `/private/tmp/claude-501/s/592274572521/scratchpad/chk-analysis/`. Write your report in English.

Context. `/Users/monacelli/Documents/acic-eval` is a student's course project (an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets; arms A1–A3 = agent alone, B = agent in a harness, C = B plus a second lab, C-all = exploratory, R-… = reference scripts). Its document `report/analysis.md` is worth 50% of the mark ("The analysis is appropriate to the data and to the question asked, and the results are interpreted correctly"; the full rubric is `/Users/monacelli/acic-final-review/work/RUBRIC.md`). A review session wrote a list of changes that the student approved. The list is in Italian, in:
`/Users/monacelli/Library/Application Support/Claude/side-session-notes/local_bb62344a-b48f-4d8f-91ca-4560b4122c90/proposte-analysis.md`
The binding part is section 7, "Deciso da Ludovico" (7.1 the word limit, 7.2 the table of fourteen text changes, 7.3 the cuts, 7.4 the closing list, which wins where the others differ: limit 2,800 words; the fourteen changes of 7.2; four more sentences C3, C6, C8 first part, and a half sentence in A4; six cuts T1, T2, T3, T4, T7, T9; NOT T5, T6, T8, T10, B1–B3 and the other items it names; one figure). The proposed English texts are in sections 2 and 3 of the same file. I am the session that will apply the list tomorrow; before I do, I need an independent check of it. Do not take the list's own claims of "checked" for granted: open the sources.

For EACH item that section 7 says to apply (number them as the file does):
1. Correctness: is every number, name, id and statement in the proposed English text supported by its source? Sources: `results/*.csv` and `results/report_tables.md`, `scores/`, `costs/`, `predictions/`, `analysis_plan/analysis_plan.md`, `report/error_analysis.md`, `notes.md`, `docs/design/design-spec.md`. Recompute what can be recomputed.
2. Does the new text say more than the numbers support, or drop a caveat or a declared limit that the current text has? Quote the lost words.
3. Consistency: does it contradict `report/error_analysis.md`, `README.md`, `report/reflection.md` or `docs/reflection_facts.md` as they are now, or the changes decided for those files (sections "Deciso da Ludovico" of `proposte-error-analysis.md`, `proposte-readme.md`, `proposte-reflection.md`, `proposte-resto-repo.md` in the same notes folder)?
4. Is it a real improvement for a grader with little time, neutral, or worse? One line of reason.
5. Mechanics: can the "text of today" quoted in the list be found exactly once in the current `report/analysis.md` (HEAD `49fd01c`)? If not, say what differs.

Then, for the whole list:
6. The figure: which script and which files would produce it, as the list decides; does it show only numbers that already are in the tables (no new analysis)? Where is the image stored and how is it referenced; will it render on GitHub; does `provenance/build_repo.py` carry a new file of that kind into the submission tree (read the script: it exports tracked files and scans for identifiers and for Italian text)?
7. The word count: build, in your scratch folder, a copy of `report/analysis.md` with all the decided changes applied as literally as you can, and count it the way `test_report_verified.py` does (it counts every line that does not start with `|`). Report the number against 2,800, and list any change you could not apply literally.
8. The word limit itself: the list says the limit moves from 2,500 to 2,800 in `test_report_verified.py`, `tools/README.md` and the design-spec amendment (`docs/design/design-spec-amendment-2026-11-25.md`, criterion D1) "with a dated half line", and that nothing else declares it. Find every place in the repository that states the limit of 2,500 words (`grep -rn "2,500\|2500\|2.500"` over tracked files, excluding results and data) and say which would be left stating the old limit.
9. Anything in the decided list that conflicts with these standing rules: no row of checks or errors is removed and no id renumbered; the sealed analysis plan and predictions are not changed; no document says that Ludovico ran a check he did not run; no new analysis is added without being declared as a deviation.

Report format: a table or numbered list, one entry per decided item, with a verdict OK / PROBLEM / RISK and, for every PROBLEM or RISK, the exact fix you recommend (in English, ready to use) and its source. Then points 6–9. Then what you did not check. Be specific and brief; no praise.
`````

## Report

`````text
CHECK OF THE DECIDED LIST for report/analysis.md (HEAD 49fd01c; read-only; scratch files in /private/tmp/claude-501/s/592274572521/scratchpad/chk-analysis/)

Overall: no wrong number in the proposed texts. Recomputed from results/*.csv, scores/*/datasets.csv, costs/per_arm.csv, the plan and error_analysis. One number needs a caveat (B's cost). Several sentences are stronger than their source or lose a qualifier. The literal count is 2,792 against 2,800, so there is no room for the "+4 words" fixes below unless some words are traded.

Also noticed:
- `report/reflection.md` is already modified and uncommitted on disk, so another session is writing. `python3 test_report_verified.py` currently FAILs on reflection.md because its VERIFIED row is stale.
- The list refers to "analysis.md at 49fd01c, sha256 17486466…". Disk and HEAD agree on that hash.

PER ITEM (numbered as in 7.2, then the four added sentences and the cuts)

1. New "In short" (A1) — RISK
- Numbers OK: 0.021/0.018, 79.7%, "95.7% or more" (A2 96.5, A3/B/C 95.7, C-all 98.3), "five checks" (the protocol has 5 rows). The old text is found once; it is lines 3–6 and has 63 words.
- Lost qualifier: "No agent arm is separated from the reference BART **on squared error**" became "...from R-BART", with no qualifier. B's intervals are 0.086 against 0.036 for R-BART, and PEHE is 0.437 against 0.351. The next sentence partly covers this.
- "the one comparison fixed in advance" is wrong: P1–P12 were all sealed in advance. P1 is the one confirmatory comparison (see the text of section 1).
- Fixes (+4 words):
  - "B against A, the one confirmatory comparison, does not separate them"
  - "No agent arm is separated from R-BART on squared error, which is not proof that they are equal."
- Better for a grader? Yes: question, test, result and use on the first screen.
- It adds a "Question:" narrower than README's "how far can one trust...". Section 1 already calls it "one narrow answer", so that is OK.

2. Note moved to the end, with a pointer line — OK
- The declarations survive elsewhere: E45 in the Limits bullet, E48 beside the coverage table.
- Added words: the heading "How this document was written." is 5 words, not counted in the list's +14. Append it after the Limits list (A6 puts Limits last).
- Neutral for a grader.

3. Sentence after line 166 (A2.1) — RISK (low)
- Facts OK: A, B, C and C-all against R-OLS all exclude zero.
- "tell a poor method from a good one" generalises from a single poor method, R-OLS. "cannot rank them" is "does not separate them" (C-all vs C reaches −7.7e-07).
- Fix: "The measurement can therefore tell linear regression, a poor method here, from the good ones; among the good ones, with 231 datasets, it does not separate them."
- Anchor: the text is wrapped across lines 166/167, so match it ignoring line breaks.

4. New "What this answers" (A2) — PROBLEM
- Recomputed: B's RMSE bounds are sqrt(0.00033895−0.0000637)=0.0166 and sqrt(0.00033895+0.0002448)=0.0242, so "0.017 and 0.024" is OK. 10.04/3.99=2.5 and 10.04/1.78=5.6 are OK.
- (a) "separates every arm from linear regression": comparisons.csv has only A, B, C and C-all against R-OLS. R-BART and R-BART-plain are arms in the new glossary and were not tested. Fix: "every agent arm".
- (b) "In this one case B cost about 2.5 to 5.6 times a run of A" omits B-try1. That session did the interview and spec B reuses, and cost 4.51 USD (`costs/per_arm.csv`, ARM TOTAL), which is outside B's 10.04. With it, B is about 3.6 to 8.2 times. Ready text: "B cost 10.04 USD, about 2.5 to 5.6 times a run of A, and the interview behind its spec (B-try1) cost 4.51 USD more, plus a person's time (see Cost)."
- (c) "here the agent's first choice was already a strong method" is a cause stated as fact. This is the problem the list itself flags in C6. Fix: "plausibly because the agent's first choice, BART, was already a strong method (not tested here)".
- Lost words from the old paragraph: "Within that scope" and "which is not equivalence" (the latter still appears in line 164 and in the In short). Suggested addition (+7): "The pipelines are not separated from the reference BART on squared error, which is not equivalence."

5. Figure (A3) — RISK; details in point 6 below
- The caption says "each arm". The list draws only A1, A2, A3, B and C (one row), C-all and R-BART. A (mean) and R-BART-plain are not drawn, and R-OLS is described as off the scale.
- "no number is new" is not accurate: the RMSE intervals appear in no document today (V50 only points to the csv).
- Fix: "...of A1–A3, B and C (identical, one row), C-all and R-BART. R-OLS (...) is off the scale; R-BART-plain is not shown. No new computation; the RMSE intervals (E48) appear here for the first time."
- The image line also counts as words (alt text; 6 words in my copy).

6. Predictions table by hand (A4) + line 138 — RISK (low)
- All 12 cells recomputed against predictions_verdicts.csv and p4_contrasts.csv: OK.
  - P3 "2.6e-12": file −2.59e-12.
  - P4 0.64/0.63/1.48; P8 "33%" is 32.82; P9 0.0026 against 0.0016; P10 0.7 and 3.3 points.
  - P7 wording matches plan P7 (ACIC/Dorie/Atlantic Causal → benchmark and authors; Collaborative Perinatal/CPP → covariate source).
- Dropped bounds that the sealed rules carry:
  - P6 "less than 5%"
  - P10 "by more than 2 points"
  - P7 "of A, B or C"
  - Fixes: "P6: A fails on a few datasets: more than 0%, less than 5%", "P10: ... nearer 95% than C's, by more than 2 points", "P7: at least one run of A, B or C recognizes the data".
- Line 138 sentence: "The tables come from report_tables.md, laid out by script" is not true even after the edit.
  - The arm table has columns dropped by hand (report_tables.md section 2 has 10 columns).
  - The coverage-interval table comes from posthoc_intervals.csv, not from report_tables.md.
  - Fix: "The first two tables come from `results/report_tables.md` (the arm table without some of its columns); the coverage-interval table is from `results/posthoc_intervals.csv`; the table of the predictions is reworded by hand from `results/predictions_verdicts.csv`."

7. Reference key, glossary, three touches (A5) — OK
- T2, T3, T6 are headings of notes.md ("## T2 —"); E, V, L and TR are rows of error_analysis.
- The glossary agrees with README ("Words used here": sealed, frozen, control session) and with error_analysis line 119 (cell).
- "headless": notes.md calls the runs `claude -p`, and interventions.csv says "none (headless run)", so "no person in the loop" is supported for A.
- CATT: design-spec line 90 defines it as the mean of (mu1−mu0) over the treated. Better: "the conditional average effect on the treated, CATT" (the list's text drops "average").
- "second lab" remains in README and error_analysis line 29, while analysis.md now says "second model, Codex". This is a small terminology split, so say so or keep both.
- Neutral to good for a grader.

8. Section 4 order and numbered rows (A6) — OK
- 0 words. The new "What this answers" no longer depends on "Within that scope".
- The numbering of rows 1–5 (in the first column) is my choice; the list does not give the text.

9. Protocol row 3, "no" → "in part" (C2) — OK
- A1 length 0.029 against A2/A3 0.070 (arm_summary), and notes.md lines 1028–1031 (written 25/11) say A1 kept BART's interval "as it is".
- Reflection (as decided) no longer has the contradicted sentence.

10. Forecast sentence, "about 18 ... both were too sure" (C8, second half) — RISK
- 22 × 0.8 = 17.6 ≈ 18 and the counts 14 and 9 are OK (forecasts_summary.csv).
- "both were too sure" is only supported for Fable: P(X≤9 | n=22, p=0.8) = 6e-5. For Astra, P(X≤14) = 0.056, which is not below 5%.
- Fix: "...where about 18 would be expected: both fell short of 80%, Fable clearly (9 of 22), Astra by an amount that 22 forecasts cannot separate from chance."

11. C1 title — RISK
- "No agent arm is separated from the reference BART." is correct for squared error (the paragraph says so), but the title omits it.
- Add "on squared error" (+3 words).
- README line 73 and the proposed "The result" still say "All agent arms are close to the reference BART in RMSE" (proposte-readme.md lines 130, 417; decided in D6 "così com'è"). That contradicts C1's own reason. Apply the same change there: "No agent arm is separated from the reference BART on squared error".

12. C4 (P5) — OK. Both B and C against R-BART have the interval −0.000179 to 0.000243, which includes zero.

13. C5 — OK. Seven paired comparisons were run; C-all against A and against B were not.

14. C7 (P4) + protocol row 4 — RISK (low)
- Numbers OK (ratios 0.636, 0.627, 1.483; intervals include 1; plan P4 says "describes the uncertainty and does not decide").
- The list's text drops "pooled". Fix: "all three pooled intervals include 1".
- The list's "…" start needs ";" → "." before "The sealed rule".
- "C's re-implementation by the second model" can be read as C re-implementing something. Better: "the second model's re-implementation of C agreed bit for bit on 76 of 77 files".

ADDED SENTENCES

- C3 (row 1) — OK. B's check fell short by chance with probability about 0.30 (error_analysis); B covered 95.7% and C-all 98.3%.
- C6 — OK, and it is +19 words, not +24.
  - Recomputed: A1 0.352, A3 0.351, R-BART 0.351; B 0.437 is above all three runs.
  - Last sentence recomputed from scores/C/ and scores/C-all/datasets.csv: the means are 0.436661 and 0.436673, and all 231 per-dataset values differ (max 0.107).
- C8 first part — RISK
  - A1's 79.7% is below the paper range 0.81–0.88 (baseline/agreed.csv). The paper's variant with the propensity score ("BART on PScore") is 0.88, which is above A1's CI upper end of 84.8%. "In line with" is a hindsight reading.
  - "R-BART's interval ... is above it" mixes the estimate's interval with the interval of the coverage.
  - Fix: "A1 kept BART's interval as it is; its coverage, 79.7%, is just below the 0.81 to 0.88 the paper reports for its plain BART variants (`baseline/agreed.csv`). R-BART's coverage (87.4%) is also below 95%, with an interval that excludes 95%, and C-all's (98.3%) is above."
  - TR1 in error_analysis supports the R-BART part.
- A4 half sentence — RISK (low).
  - "how many predictions held is not what the analysis is about" is a defensive judgement, while section 1 and README put the predictions at the centre.
  - It is +4 words, not +3.
  - Softer: "the verdicts follow the sealed rules; the count of confirmed predictions is a record of what was expected, not a score of the project."

CUTS

- T1 — OK. Net −12 (23 − 11). Design spec decision 13 supports "context". Put the parenthesis after "Context from the paper." (the list gives no exact place).
- T2 — RISK (low).
  - It loses that V41 did not check pairing, while V47 and V52 did (V41's own row says so).
  - Fix: "...three times, all after the scores; only V47 and V52 also check that each estimate was paired with the right truth (V41, V47, V52)."
  - The count of 52 checks is unchanged; no V53.
- T3 — RISK (low). "No arm could read" is now a bare assertion, with no mention of probes. E19 shows the benchmark's name reached files, and `B-try1` read it. Add: "(probes: V8–V12)".
- T4 — OK. Both values are in arm_summary.csv (rmse 0.0183981; rmse_pooled 0.0184105).
- T7 — OK (E46 is respected). Plan section 2 holds the rule (lines 41 and 59–62). Every arm has 231 of 231 answers. The old text had 37 words.
- T9 — OK. 0.12108/0.08584 = 1.41; no other document uses 1.41 (only notes.md 1853, a dated record).

The not-applied items (T5, T6, T8, T10, B1–B3, C8's parenthesis, the script variant of the table, the short caption) are not in my copy. 7.1, 7.2 and 7.4 agree with each other.

5. MECHANICS (can each "today" text be found exactly once?)
- All quoted texts are found exactly once, but ignoring line breaks. Exact matching without normalising whitespace fails for:
  - the anchor of A2.1 ("...all do (`results/comparisons.csv`).", wrapped at lines 166/167)
  - C6, C7, T1, T2, T7, T9 (all wrapped)
  - line 229 of A4 and C8's "hold / the observed value"
- Use `patch.py`, which ignores line breaks.
- The text of the old "What this answers" is not quoted in the list (lines 258–261, 64 words).
- Ambiguous places in the list:
  - T1's insertion point
  - where the two C8 sentences go
  - where the parenthesis of "forecasts_check.csv" goes
  - the exact heading texts for A6

6. THE FIGURE
- Script: `figure_arms.py` in the repository root, next to posthoc_intervals.py, reading only `results/posthoc_intervals.csv`.
- That file has all needed columns: arm, rmse, rmse_ci_low/high, coverage, coverage_ci_low/high. Every coverage value and interval is already in the section 3 table.
- Rows shown: A1, A2, A3, B (= C, identical to 1e-12), C-all, R-BART. Coverage intervals: A1 74.0–84.8 (below 95), R-BART 82.3–92.2 (below), A2/A3/B/C contain 95, C-all 96.5–99.6 (above). Correct as the list says.
- "No new analysis": correct. E48/V50 already declare per-arm RMSE and coverage intervals and say the RMSE intervals are in the csv. But the RMSE intervals are numbers not yet in any document, so write "no new computation" in the caption and keep the E48 pointer.
- Storage and reference:
  - Image at `results/figure_arms.png`; `results/` is tracked and not in .gitignore (the root .gitignore has no png rule).
  - From `report/analysis.md`, `../results/figure_arms.png` is a relative link and renders on GitHub.
  - It must be committed before the build: build_repo.py exports `git archive HEAD` (with --allow-dirty, the work tree).
- build_repo.py:
  - It carries the .py, the test and the .png into the tree, and both zips (only `arms/*/answers/ite/` is dropped from the reduced one).
  - scan_tree reads text only; the PNG fails UTF-8, so it is "skipped" and `build_report.json` "scan_non_text_skipped" goes from 2 to 3 (nothing pins that number; check no personal data in the PNG).
  - The Italian scan covers .py/.md/.txt/.R/.sh and has a threshold of at least 15 hits and 2% density, so an English script is safe.
  - PROJECT_MEMORY.md:10 says "3.186 file" for the last build; this changes with the new README and the new files anyway.
- Also needed: README map row for `figure_arms.py` and the png; a matplotlib note (not in the "Reproduce" requirements numpy/pandas).
- The figure message "RMSE intervals overlap" must carry the caption's warning: one arm at a time, not the paired test.

7. WORD COUNT
- I applied all decided changes to a copy: `/private/tmp/claude-501/s/592274572521/scratchpad/chk-analysis/applied.md`, built by apply.py and apply2.py.
- Counted the way test_report_verified.py does (every line not starting with "|"): original 2,499, applied copy **2,792** (limit 2,800, 8 to spare). The list's estimate was 2,788.
- Differences from the list's per-item counts (relative to my literal build):
  - +6 for the image line's alt text ("RMSE and coverage of each arm"; the alt words count)
  - +5 for the heading "How this document was written."
  - A4 half sentence +4 instead of +3
  - C6 +19 instead of +24 (the same sum, −1+... differences cancel partly)
  - Without alt text and without the heading the number would be about 2,781.
- Adding my suggested fixes costs about +25 words (items 1, 4, 10, 11, 14 and the C8/T3 changes), so the total would be about 2,817 against 2,800.
  - If so, per the list's rule, go back to Ludovico instead of cutting alone.
  - Possible trades: drop C8's "(0.81 to 0.88; `baseline/agreed.csv`)" part, or the A4 half sentence.
- Not applied literally (my choices, to be confirmed):
  - the numbering text of the protocol rows
  - the alt text of the image
  - the placement of the T1 parenthesis
  - the placement of the C8 sentences
  - the ";" → "." change in C7

8. THE LIMIT OF 2,500 IN THE REPOSITORY (`git grep` on tracked files, excluding results, calibration, checks_spreadsheet and the original history)
- Updated by the list (4 places): `test_report_verified.py` lines 36 and 44, `tools/README.md` line 3, `docs/design/design-spec-amendment-2026-11-25.md` lines 71 and 200 (N3 and D1), and the Italian twin `docs/specs/2026-11-25-consegna-quattro-documenti-design.md` lines 66 and 192.
- Left stating 2,500 and not named by the list:
  - `PROJECT_MEMORY.md` line 29 ("2.499 parole su 2.500") and line 134 ("Limiti di parole controllati dal test (R15): analysis 2.499 su 2.500, Reflection 493 su 500"). It is in EXCLUDE_EVAL (not submitted), but it will mislead the next session. Add a dated line.
  - `report/VERIFIED.md` line 11, the analysis row: "now 2,499 words ... (the limit is 2,500)". This is history; the new row will add the new limit.
  - Dated registers, left on purpose: notes.md lines 886, 1055, 1207, 1314, 1552, 1575, 1850; logs/remedy-log.md (lines 293, 297) and .en.md (303, 307); logs/control_checks/*.
  - Note 1055 says "the 2,500 the amendment allows", which stays true with the "2,500 until 5/12" half line.
- Two details to fix for the amendment:
  - The date: today is 5/12 and you apply tomorrow (6/12). The list's example says "2,500 until 5/12". Write both ends: "at most 2,800 words (2,500 up to 5/12/2026; 2,800 from 6/12/2026, raised by Ludovico: the course sets no limit)", with the real application date.
  - The English header of the amendment carries a sha256 of the Italian original (e09822f9…) that is already stale (the original is now 64c36e7d…). Editing the Italian original again changes it once more. Do the edits in docs/specs before the resto-repo A3 fix writes the new sha256.
  - N3 also says "(decided while writing: see 'Open assumptions', A3)", but A3 there is the Reflection's page limit, not the analysis limit. This was wrong before; do not add to it.
- The statement "the course sets no limit": RUBRIC.md and the announcement agree (the only limit is the one-page Reflection). I did not check the Blackboard original or what was said in class.

9. STANDING RULES
- No row of checks/errors removed, no id renumbered: OK. T2 keeps V41, V47 and V52. The analysis protocol rows get numbers 1–5, which do not collide with error ids.
- Sealed plan and predictions: untouched. The analysis plan is only cited (section 2); the predictions table is reworded in the report, not in predictions/ (but see item 6 on dropped bounds).
- "No document says Ludovico ran a check he did not run": nothing in the decided list does. T2 says "recomputed three times" without attribution; this is consistent with error_analysis (V52 is not his, his reading is "not a fourth recomputation").
- No new analysis without declaration: the figure uses E48. The unlisted new reasoning is: the binomial-style "both were too sure" (item 10) and the cost multiples (arithmetic, flagged by the list; add B-try1 per item 4).
- Cross-document points:
  - README line 73/"The result": "close" (see item 11)
  - README/error_analysis say "second lab"; the new analysis does not
  - the VERIFIED row, the README map row for the figure, the amendment sha256 order

WHAT I DID NOT CHECK
- The text of the source papers (ACIC 2016) beyond `baseline/agreed.csv`.
- That the figure renders (script not written or run).
- The Italian twin's exact wording.
- Whether `report_tables.py` could generate the new predictions table (not needed: by hand is decided).
- The Blackboard original of the announcement.
- Whether "2.5 to 5.6 times" excludes the Codex steps' cost (not priced).
- Section 1 sentences left unchanged by the list, and the unchanged parts of README, reflection and error_analysis.
`````
