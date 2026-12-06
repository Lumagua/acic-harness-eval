# Source check of the changes A–E (5/12, night)

- **When:** 2026-12-05 22:38 to 2026-12-05 22:39 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 6 Bash.
- **Asked to check:** the five changes Ludovico chose after the readings of the pushed build (A–E): in the README the predictions counted as nine refuted and three confirmed, the size of the PEHE difference, the three recomputations in "What makes the test checkable", a row of 1/12 in "How the work ran"; in the error analysis a sentence on what the checks caught and the full paths of three score files; in `report/VERIFIED.md` a gloss of an Italian quote. Working tree, before the commit.
- **What it found:** all hold against `results/predictions_verdicts.csv`, `results/comparisons.csv`, the receipts of V41 and V47, the record of V52 and the rows cited. Two clauses were looser than their source: E5 was found by B's audit and the claims check of 23/11, and E50 by the control session from the run time, not by the re-run itself.
- **What was done with it:** the two clauses rewritten with the rows' own facts. **Not checked again by a reader:** that rewrite.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `b5c439d5b52cb53e…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only checker with a clean context. Do not edit, create or delete files; no git command that writes. Report in English.

Repository: /Users/monacelli/Documents/acic-eval. Uncommitted changes in README.md, report/error_analysis.md, report/VERIFIED.md: see `git diff --word-diff -- README.md report/error_analysis.md report/VERIFIED.md`. Sources under arms/ and scores/ exist only in the built copy /Users/monacelli/acic-harness-eval-final (it predates these changes; use it for sources).

For every changed passage give HOLDS / STRONGER THAN SOURCE / WRONG / NO SOURCE with the source file and line. Do not propose wording unless a statement is wrong. In particular:
1. README: "Nine of the twelve predictions were refuted, P1 among them; three were confirmed" — check results/predictions_verdicts.csv.
2. README: "PEHE 0.437 against 0.329 for A, the paired interval of the difference 0.096 to 0.120 (`results/comparisons.csv`)" — check the P8 row; is "for A" the right label for the comparator (A1+A2+A3)? Is the rounding right?
3. README: "the headline number was recomputed by three routes after the scores (V41, V47, V52), each agreeing with the scorer, and V47's tests make it fail when an answer meets the wrong truth" — read rows V41, V47, V52 of report/error_analysis.md and their receipts in logs/verifiche/ (recompute, recompute-from-answers, recompute-from-answers-tests) and logs/control_checks/2026-12-01-verify-v52.md. Were all three after the scores (26/11)? Does each agree? Do V47's tests fail on a wrong pairing (test_recompute_from_answers.py)?
4. README timeline: "| 1/12 | the headline number recomputed once more, in a spreadsheet (V52) |" — date of V52.
5. error_analysis: "a reader with a clean context found 3 errors and 4 missing outputs in the analysis code before any score (V39, E33); an audit found a claim of B's that its evidence did not show (E5); a re-run that took four seconds showed a check that could not fail (E50)" — read V39, E33, E5, E50; is each clause supported (who found E5 for B? was E50 found by "a re-run" or by the control session noticing the run time?)
6. error_analysis: the three paths `scores/compare_B_vs_A1+A2+A3.json`, `scores/B/summary.json`, `scores/A1/summary.json` exist in the built copy; the sentence still reads correctly.
7. VERIFIED.md: the gloss "yes, all as it is" for "Sì, tutto così".
End with: holds / does not hold / not checked.
`````

## Report

`````text
I checked every changed passage against its source. All 7 hold. Only the E5 clause and the E50 clause (item 5) are looser than their sources, and neither is wrong.

1. **README, "Nine of the twelve predictions were refuted, P1 among them; three were confirmed": HOLDS.**
   - In `results/predictions_verdicts.csv`, P1, P2, P4, P5, P6, P7, P8, P9 and P10 are "refuted". That is 9.
   - P3, P11 and P12 are "confirmed". That is 3, and they match the three named: C adds nothing over B (P3), C-all's check fails at least once (P11), C-all answers every dataset (P12).

2. **README, P8 "PEHE 0.437 against 0.329 for A, interval 0.096 to 0.120": HOLDS.**
   - The P8 row of `results/comparisons.csv` (row 24, "B vs A on PEHE (P8)") has x=B and y=A1+A2+A3.
   - The values are mean_x 0.43666, mean_y 0.32876, ci_low 0.09628 and ci_high 0.11981. They round to 0.437, 0.329, 0.096 and 0.120.
   - The label "A" for the pooled A1+A2+A3 matches the README's own convention "A (its three runs pooled)". The CSV row itself calls it "A".

3. **README, "recomputed by three routes after the scores (V41, V47, V52)": HOLDS.**
   - The scores were opened on 26/11 (OPENED.json is among the scores' inputs, per README timeline).
   - V41's receipts in `logs/verifiche/` are `20261130-145736-…-recompute-97676` and `…150229…-recompute-950`. Both are dated 30/11 and exit 0.
     - The second log shows the five numbers agreeing with the stored values (largest difference 2.78e-17).
   - V47's `recompute-from-answers` receipt is dated 30/11, 19:05, and exits 0. Its log says "Every number agrees with what score.py stored, within 1e-09".
   - V52 is dated 1/12. `logs/control_checks/2026-12-01-verify-v52.md` says Excel, Python and `scores/` agree (exit 0).
   - "V47's tests make it fail when an answer meets the wrong truth": HOLDS.
     - The `recompute-from-answers-tests` receipt shows 4 of 4 passing.
     - In `test_recompute_from_answers.py`, swapping two of B's estimates exits 1 and checks for the text "B error of".
     - Swapping two true effects in the truth table also exits 1 and checks for the text "DISAGREEMENT".
   - V41 alone does not check pairing. The error_analysis row says so, and the README claim attributes the pairing test only to V47.

4. **README timeline, "1/12 | recomputed once more, in a spreadsheet (V52)": HOLDS.**
   - The V52 row ends with "1/12".
   - `logs/control_checks/2026-12-01-verify-v52.md` is dated 1/12.

5. **error_analysis, the "Some of what they caught" sentence (3 clauses)**
   - **V39 and E33: HOLDS.**
     - The V39 row (line 192) says "3 errors and 4 missing outputs fixed before any score (E33)".
     - The E33 row (line 340) lists the 3 errors: a contrast in the opposite direction, the ratios for A1, A2 and A3 one by one missing, and a percentage computed on two different sets of datasets.
     - It also lists "four planned outputs missing".
     - The reviewer is a clean-context Sonnet.
   - **E5: HOLDS, but the sentence is vague about who found it.**
     - The E5 row says it was found by "B: its audit and the claims check of 23/11". The claims check is V22, run by the control session.
     - The "audit" in E5 is the arm's own audit ("C: its audit"), so the sentence does not name the finder. It sits in a list of checks by "readers that did not do the work", which is looser than the source.
     - The claim does fit: B's cited file holds one set of hashes, not the second run (see also V25).
   - **E50: HOLDS, but "a re-run … showed" is looser than the source.**
     - The 4-second first run of the V49 re-run reported 3 identical answers, and the check could not fail because the copies held stored fits.
     - Per E50 (line 350) and its bullet (line 48), the control session spotted it "from the run time". The re-run did not show it by itself.
     - In E50's own words the first run "reported three identical answers"; the sentence's "showed a check that could not fail" is a reasonable but compressed reading.

6. **error_analysis, V52 row paths: HOLDS.**
   - All three exist in the built copy: `scores/compare_B_vs_A1+A2+A3.json`, `scores/B/summary.json` and `scores/A1/summary.json`.
   - The cell now reads "`scores/` (`scores/compare_…`, `scores/B/summary.json`, `scores/A1/summary.json`)". The directory name is repeated but the sentence still reads correctly.

7. **VERIFIED.md, "Sì, tutto così" glossed as "yes, all as it is": HOLDS.**
   - It is an acceptable literal gloss. Nothing in the diff overreaches it.
   - The same gloss appears in 3 places: Error analysis, Analysis (the second "Changed and checked at night on 5/12, last round" bullet), and Reflection ("Reordered by Ludovico").

**Overall: holds** (items 1 to 7). Not checked: whether V47's `recompute_from_answers.py` itself matches its description beyond the receipts and tests, and the V52 workbook values.
`````
