# Reader's check of the corrections to the analysis made after the reading of 5/12

- **When:** 2026-12-05 19:10 to 2026-12-05 19:11 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompts below.
- **Tool calls it made:** 8 Bash, 3 Read.
- **Asked to check:** the corrections made to `report/analysis.md` after the reading of 5/12
  (`2026-12-05-verify-changes-analysis.md`, "What was done with it"), which nobody had checked since, and the title
  changed that evening ("On squared error, the comparisons do not distinguish A (its three runs pooled), B, C or
  C-all from the reference BART", in place of "No agent arm is separated from the reference BART on squared error").
  Working tree, before the commit.
- **What it found:** the ten corrections and the new title supported, with the numbers recomputed from
  `results/comparisons.csv`, `results/posthoc_intervals.csv`, `results/arm_summary.csv`, `costs/` and
  `baseline/agreed.csv`; for row 3 of the protocol, that no record shows anyone compared the interval lengths is an
  absence, which a source cannot confirm; 2,952 words.
- **What was done with it, the same evening.** One sentence of section 4 corrected with its fact: the measurement
  "separates A (its three runs pooled), B, C and C-all from linear regression", where the text said "every agent arm"
  (the runs of A are not compared one by one). 2,958 words after it.
- **Not changed:** the bounds of B's RMSE in section 3, given without "as observed" (the numbers are right, and
  section 4 has the qualifier); the caption, which does not say that the dashed line is on the coverage panel only.
- **Not checked again:** the one correction above.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `9bf78cc34dd4df7a…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt 1

`````text
You are a reader with a clean context. Your job is a READ-ONLY source check of one document. Write your report in English.

Repository: /Users/monacelli/Documents/acic-eval (an experiment that compares an AI agent working alone, arm A with runs A1–A3, with the same agent inside a harness, arms B, C, C-all, and with reference computations R-BART, R-BART-plain, R-OLS, on 231 simulated datasets whose true effect is known).

Document to check: `report/analysis.md` (working tree, as it is now).

Background. On 5/12 a reader checked this document; its record is `logs/control_checks/2026-12-05-verify-changes-analysis.md`. The header of that record has a bullet "What was done with it" that lists the corrections made to the document AFTER that reading, using the reader's facts. Nobody has checked those corrections since. One more edit was made today and is also unchecked: the bold run-in title of a paragraph in section 3 now reads "On squared error, the comparisons do not distinguish A (its three runs pooled), B, C or C-all from the reference BART." (it used to read "No agent arm is separated from the reference BART on squared error.").

What to do:
1. Read the header of the record (the bullets before the prompt) and the earlier reader's report inside it, to learn what each correction was and which source it rests on.
2. For EACH correction listed under "What was done with it", find the passage in the current `report/analysis.md` and check it against the source files themselves (not against the record): `results/*.csv` (e.g. `results/comparisons.csv`, `results/arm_summary.csv`, `results/posthoc_intervals.csv`, `results/predictions_verdicts.csv`), `scores/`, `costs/`, `baseline/agreed.csv`, `report/error_analysis.md` rows (V…, E…, L…, TR…), the arms' logs under `arms/`, `figure_arms.py`. Recompute a number where you can.
3. Check today's new title against `results/comparisons.csv` and against the paragraph under it: is every arm it names compared with R-BART there, does "do not distinguish" say more or less than the intervals show, is it consistent with the "In short" at the head of the document?
4. Check that the word count is still within the limit: run `python3 test_report_verified.py` and report only the line for analysis.md (the test will also print FAIL lines about sha256 hashes that changed: those are expected today, ignore them).

Rules:
- Do NOT modify, create or delete any file in the repository. If you need scratch files, put them under /private/tmp/claude-501/s/592274572521/scratchpad/reader_analysis/ (create it).
- Do not read `logs/control_checks/2026-12-05-check-decided-list-analysis.md` or `...apply-decided-list-analysis.md`, nor `docs/specs/`.
- Do not use shell `grep` with `.{m,n}` quantifiers; use python for such searches.
- Do not propose new wording beyond the facts: for anything not supported, give the facts as the source has them, with file and line.

Report format (plain Markdown, at most about 900 words):
- one numbered item per correction, in the order of the record's bullet, plus one for today's title and one for the word count; each with a verdict in capitals — SUPPORTED, STRONGER THAN SOURCE, WRONG, NO SOURCE, or NOT FOUND IN THE DOCUMENT — the line number in `report/analysis.md`, and the source `path:line` (or the computation) you checked it against;
- then "Anything else": statements you met on the way that a source contradicts (only if you actually checked the source);
- last line: counts of each verdict.
`````

## Prompt 2

`````text
[handback-send-enforce] Your report has not been delivered. Call SubagentHandback({message: <your full report>}) now; the call ends your run.
`````

## Report

`````text
Report on report/analysis.md (working tree). No file changed. I did not open the two excluded logs or docs/specs/.

1. "Neither A (its three runs pooled), B, C nor C-all is separated from R-BART" (analysis.md l.6; same wording in the l.184 title). SUPPORTED. results/comparisons.csv, rows "A vs R-BART", "B vs R-BART", "C vs R-BART", "C-all vs R-BART" (loss sq), have these intervals, all including zero:
   - A vs R-BART: -1.19e-4 to 1.39e-5.
   - B vs R-BART and C vs R-BART: -1.79e-4 to 2.43e-4.
   - C-all vs R-BART: -7.5e-5 to 4.39e-4.
   x is A1+A2+A3, the mean of the three runs' squared errors. A1, A2 and A3 are not compared one by one, and the text no longer says they are.

2. B's RMSE bounds as arithmetic on the interval's ends, with A's error as observed (l.266; also l.158 without the "as observed" qualifier). SUPPORTED.
   - Recomputed: sqrt(0.00033895 - 6.37e-5) = 0.0166; sqrt(0.00033895 + 2.448e-4) = 0.0242. Both come from the comparisons.csv row "B vs A (confirmatory)", with mean_y = A's pooled squared error.
   - The one-arm interval in posthoc_intervals.csv is 0.0166 to 0.0266, so the two ranges differ, and l.266 says why.

3. Second possible reason (231 datasets cannot detect a small difference) (l.267). SUPPORTED. It is hedged "neither is tested here". The interval allows B about 30% worse than A (0.0242 against 0.0184).

4. The 4.51 USD as the whole session of B-try1, a build never scored included, with 60 minutes of clock time (l.260 and l.267). SUPPORTED.
   - costs/per_arm.csv B-try1 ARM TOTAL is 4.5073. costs/README.md:25 gives 4.51 (5.25 h span, 65 requests). costs/README.md l.204-205 give 60 minutes of wall-clock (15:05:17 to 16:05:30), "an upper bound".
   - E17 (report/error_analysis.md:311): the agent implemented the spec itself in that session, and it was never scored.
   - l.260 itself does not say a build is included; l.267 does.

5. A1's coverage against the paper's range, 0.88 for BART on the propensity score, R-BART inside the range (l.210). SUPPORTED.
   - baseline/agreed.csv fig3 coverage: BART 0.81, BART IPTW 0.83, MChains 0.86, PScore 0.88, Xval 0.81. BART+TMLE (0.93) and MBART SymInt (0.90) are left out of "BART variants", consistent with "plain" at l.225.
   - A1 is 79.7% and R-BART 87.4%, both as in arm_summary.csv. R-BART's interval, 82.3% to 92.2%, excludes 95%, and C-all's 98.3% is above 95%.
   - "Below" is about the point value. A1's own interval (74.0% to 84.8%) overlaps the range, and the text does not claim otherwise.

6. Clause on Astra's forecasts and chance removed (l.256-258). SUPPORTED.
   - results/forecasts_summary.csv: Astra 14 of 22 inside the 80% interval, Fable 9 of 22, nominal 0.8; 0.8 x 22 = 17.6, "about 18".
   - "Fable by far" matches 40.9% against Astra's 63.6%. No chance statement remains.

7. Protocol row 1 says which coverage is whose (l.276). SUPPORTED.
   - results/own_validation.csv: measured coverage B 0.9567, C-all 0.9827. B's plant range is 0.9351 to 0.9957, which gives "93.5% to 99.6%".
   - "Twice in C-all" matches L1 (report/error_analysis.md:288): the gate failed, then the first fallback left both cells failing. B's single failure matches l.113-116.

8. Protocol row 3: the answer files already had different interval lengths, and no record shows anyone compared them (l.278). SUPPORTED for the lengths. NO SOURCE in the strict sense for the "no record" half.
   - arm_summary.csv ci_length: A1 0.0290, A2 0.0698, A3 0.0701.
   - TR1 (report/error_analysis.md:384): A's own checks did not show A1's shortfall.
   - A search of notes.md and error_analysis.md found no sentence recording a comparison of the lengths. That is consistent with the claim, but an absence cannot be confirmed from a source.

9. "Second lab" in "In short"; "harness" and "second lab" in the table of words. SUPPORTED. They are at l.4, l.17 and l.18, and agree with l.35-38 and l.107.

10. Caption names the dashed line (l.182). SUPPORTED. figure_arms.py:42 draws a dashed axvline at 0.95, on the coverage panel only. The caption does not say it is only on that panel.

11. Today's title (l.184): "On squared error, the comparisons do not distinguish A (its three runs pooled), B, C or C-all from the reference BART." SUPPORTED.
   - Every arm it names is compared with R-BART in comparisons.csv, and all four intervals include zero (item 1).
   - "Do not distinguish" says no more than the intervals show, and is consistent with "is not separated ... not proof that they are equal" in "In short" (l.6).
   - The paragraph's "seven paired comparisons" is 3 + 4: B against A, C against B, C-all against C, then A, B, C and C-all against R-BART.
   - "The four against the linear reference all do" excludes zero: the four R-OLS intervals are all negative (-0.0236 to -0.0153 for A, similar for B, C and C-all).
   - The title names no run of A individually, as the data allows.

12. Word count. `python3 test_report_verified.py` prints "analysis.md: 2952 words (limit 3000)". That is within the limit, 48 words to spare. The only FAIL lines it printed for the two reports were the expected hash ones.

Anything else (checked against sources):
- l.267, "the same measurement separates every agent arm from linear regression", is tested in comparisons.csv only for A pooled, B, C and C-all. A1, A2 and A3 are not compared one by one. This is a small overreach of the same kind as the earlier correction. The l.186-187 sentence is exact.
- l.124-125 gives a median interval ratio of 1.45 against C (notes.md:476). The 1.44 in L1 is a different comparison (before and after widening), so there is no contradiction.
- l.158 gives B's bounds without "as observed", while l.266 has it. The numbers are right in both places.

Counts: SUPPORTED 12 (item 8 partly), STRONGER THAN SOURCE 0, WRONG 0, NO SOURCE 0 (one half-claim in item 8), NOT FOUND IN THE DOCUMENT 0.
`````
