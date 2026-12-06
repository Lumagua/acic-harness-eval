# Source check of the results written into the four documents on 26/11

- **When:** 2026-11-26 08:13 to 08:16 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `4c55500b`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 29 Bash.
- **Used for:** the text written on 26/11, after the scores were opened: in `report/error_analysis.md` (1.7, 2.5,
  E45, E46 and smaller edits), `report/analysis.md` (sections 3 and 4), `README.md` (the headline result and edits)
  and `docs/reflection_facts.md` (the rows on the truth). 123 statements or groups of table cells. **Every number
  agrees with the result files**, rounded as the tables round. Not fully supported: 8 interpretive sentences stronger
  than the numbers (for example "the most accurate", "predicted the measured coverage", "no interval excludes 1"), an
  opening note that left out some of the day's edits, one stale date, and a claim in the README's table that had no
  record yet (this file is that record). All were corrected with the reader's wording, and the label "exploratory"
  was added where a conclusion is drawn from C-all. **The corrections were not checked again.**
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `82316bf9d545d8c9…`). Prompt and report are copied unchanged by a script.

## Prompt

`````text
You are an independent source checker. You did not write the documents under check. Work read-only: do not create, edit or delete any file in the project, and run no git command that changes anything. Write your report in English.

**Context.** In `/Users/monacelli/Documents/acic-eval` an experiment compared "arms" (A1, A2, A3: an AI agent alone; B: the agent in a harness; C: B plus a second lab; C-all: exploratory; R-BART, R-BART-plain, R-OLS: reference scripts) at estimating a causal effect (SATT) on 231 datasets. The scores were opened this morning (26/11/2026). The result files are in `results/` (CSV and JSON written by `analysis.py`) and `scores/` (per arm, written by `score.py`). Today four documents were updated with the results. Your job: check every NEW or CHANGED statement against the result files and the other sources.

**Limits.** Do not run `score.py`, `analysis.py`, `t13_open_scores.sh`, `rehearse_t13.py`, `prereg_check.py`, `report_tables.py` or any test. Do not open `truth/units/`. You MAY read every file in `results/`, `scores/`, `costs/`, `baseline/`, `analysis_plan/`, `predictions/`, `notes.md`, `logs/`, and you may use `python3` with pandas ONLY to read those CSV/JSON files and print or round values (write nothing to disk). Do not use `PROJECT_MEMORY.md` as a source. Shell: zsh; use `/bin/ls <folder>`, `/usr/bin/find`; write `"${var}:path"` with braces.

**What changed today.** See the exact changes with
`git -C /Users/monacelli/Documents/acic-eval diff HEAD -- report/error_analysis.md report/analysis.md README.md docs/reflection_facts.md`
(`+` lines are new). Read the four files themselves for context. The new text is:
- `report/error_analysis.md`: the opening note; rows V44, V45, V46 (section 1.7); the sentence on arm A at the top of 2.1; the end of L1; rows E45 and E46; two bullets of 2.4; the whole of 2.5 (rows TR1–TR4 and the closing paragraph); small edits in V17, V41, V43, E34.
- `report/analysis.md`: the opening note; one clause in "Isolation and order"; the whole of sections 3 and 4.
- `README.md`: the opening note; the section "The headline result" with its table; edits in the map and in the table "Who wrote what".
- `docs/reflection_facts.md`: the rows that now carry results (sections 1–4 and 6).

**Sources.**
- Numbers: `results/arm_summary.csv`, `results/comparisons.csv`, `results/predictions_verdicts.csv`, `results/p4_contrasts.csv`, `results/scenario_table.csv`, `results/own_validation.csv`, `results/forecasts_summary.csv`, `results/headline.json`, `scores/compare_B_vs_A1+A2+A3.json`, `scores/OPENED.json`, `scores/t13_log.txt`, `costs/per_arm.csv` (rows `ARM TOTAL`), `costs/interventions.csv`, `baseline/agreed.csv`. `results/report_tables.md` is a formatted view of the same files (3 decimals for errors, percentages with 1 decimal, 3 significant digits for differences of squared errors): the documents copy from it, so check the documents against the CSV/JSON values themselves, rounded the same way.
- The rules that decide each prediction: `analysis_plan/analysis_plan.md` (sections 2–4); the predictions: `predictions/ludovico.md`, `predictions/ludovico_Call.md`.
- The opening of the scores, its date and what was out of order: `notes.md`, sections "Decisions 26/11" and "26/11, 09:02"; the receipt in `logs/verifiche/` whose folder name ends in `-score-17524` (`ricevuta.json`, Italian field names; `codice_uscita` = exit code); `prereg_check.py` (the constant `OPEN_NOT_BEFORE` and the comment above it).
- For statements about how the arms were built: sections 1–2 of `report/analysis.md` and part 1 of `report/error_analysis.md` (already checked; treat them as sources).

**Verdicts, one per statement or table cell group:** `OK`; `WRONG` (give the file, the value there and the value written); `STRONGER` (the sentence concludes more than the numbers support: give the numbers); `NO SOURCE`.

**Look with particular care at:**
1. Every number in the tables of `report/analysis.md` section 3, of the README's headline table, and of rows V44–V46 and TR1–TR4: compare each with the CSV.
2. Interpretive sentences. For each, say whether the numbers support it exactly as worded: "All agent arms are accurate, and close to the reference"; "No paired comparison of squared errors among A, B, C, C-all and R-BART has an interval that excludes zero"; "the differences in accuracy are small next to the variation across settings"; "accepting the review's findings did not improve accuracy and made the intervals 1.4 times as long"; "Each harness arm's measured coverage fell inside the range its own check had shown on planted data"; "the two step contrasts go the other way … no interval excludes 1"; "RMSE is highest with a polynomial treatment model, an exponential outcome model, alignment 0.75 and full overlap"; in V46 the ranges "0.022 to 0.024 for A against 0.009 to 0.014 at the other levels with at least 30 settings; 0.023 to 0.025 for B and C against 0.016 to 0.019"; "P6 and P7 are refuted because nothing went wrong where trouble was expected"; "A as a whole covers 90.6%, just outside the 80–90% of P2"; in TR2 "it compared the method with no alternative"; the README's "All agent arms are accurate and close to the reference; they differ in their intervals".
3. Verdicts: for each of P1–P12, does the verdict in the documents equal `results/predictions_verdicts.csv`, and is the reason given in the text the reason of the plan's rule?
4. Confirmatory against exploratory: is anything other than P1 (B against A) presented as a confirmatory result? Is C-all labelled exploratory wherever a conclusion is drawn from it?
5. Dates and the deviation: the documents say the scores were opened on 26/11 instead of the 29/11 of the sealed plan, by Ludovico's decision, and that the lock change was not committed when the script ran. Check this against `scores/OPENED.json`, `scores/t13_log.txt`, the receipt and `notes.md`. Is any leftover sentence in the four files still saying the scores are not open, or giving 29/11 or 30/11 as a future date?
6. Section 4 of the analysis ("Limits" and the protocol table): is each "What it showed here" cell supported, and is any limit stated that the sources contradict?
7. Internal consistency: the same quantity given with different values in two of the four files; the counts "46 checks" and "46 errors" (16 + 14 + 16) in the fact sheet against the tables of the error analysis.

**Format of your final message (it is the whole deliverable; write no file):**
- first line: counts per file (statements checked, OK, WRONG, STRONGER, NO SOURCE);
- one table per file listing only the non-OK items: where (file, section, first words), verdict, evidence (file and value), and a proposed corrected wording no longer than the original;
- a short list answering points 3, 4, 5 and 7;
- a last section "Not checked".
Be exact; do not soften a verdict, and do not mark a number OK without having read it in its file.
`````

## Report

`````text
**Counts (statements or table-cell groups checked / OK / WRONG / STRONGER / NO SOURCE)**
- `report/error_analysis.md`: 36 / 32 / 1 / 3 / 0
- `report/analysis.md`: 50 / 46 / 0 / 4 / 0
- `README.md`: 17 / 15 / 0 / 1 / 1
- `docs/reflection_facts.md`: 20 / 19 / 1 / 0 / 0

Every table cell of analysis section 3, the README headline table, V44–V46 and TR1–TR4 was read against the CSV/JSON and rounded the same way. All of them are OK. That covers RMSE, bias, coverage, length and PEHE per arm. It also covers the interval of the confirmatory comparison, the interval of the PEHE difference, 0.000115 with −7.7e-07 to 0.000283, the 1.41 length ratio, 14/22 and 9/22, the plant ranges and the costs. The problems are all in interpretive sentences, plus one stale date and one claim with no record.

**`report/error_analysis.md`**

| Where | Verdict | Evidence | Proposed wording |
|---|---|---|---|
| Opening note, "Parts 1.1–1.6 and 2.1–2.4 were written on 24–25/11 … the parts that need the truth (1.7, the paragraph on arm A in 2.1, the end of L1, and 2.5) were written on 26/11" | WRONG (incomplete) | Rows E45 and E46 sit in 2.3 and are dated 26/11. V17, V41, V43 and E34 were also edited on 26/11, and so were two bullets of 2.4. | "…written on 26/11: 1.7, 2.5, E45, E46, and the edits in V17, V41, V43, E34, 2.4, the paragraph on arm A in 2.1 and the end of L1." |
| 2.1, "their estimates are the most accurate of the agent arms" | STRONGER | `arm_summary.csv`: A RMSE is 0.0175, 0.0186 and 0.0191, against B 0.0211 and C-all 0.0236. `comparisons.csv`, B vs A: the interval −0.0000637 to 0.000245 contains zero. | "their RMSE is the lowest of the agent arms (0.018 against 0.021 for B), but the interval of the paired difference contains zero." |
| TR2, "less accurate than the agent alone and than the reference BART" | STRONGER | B vs A and B vs R-BART (−0.000179 to 0.000243) both include zero. Only the PEHE interval excludes zero. The sentence goes on to say this itself. | "higher RMSE than the agent alone and than the reference BART (0.021 against 0.018 and 0.019), not separable on squared error; worse on individual effects (PEHE 0.437…)". |
| End of 2.5, "the harness arms' own gates did predict the result" (also the V45 question) | STRONGER | The ranges are wide: B 93.5–99.6%, C 90.0–98.7%, C-all 94.4–100%. C-all's stress cells were passed only in-sample (L1). The measured bias is 0.006 for all three, against a largest plant bias of 0.003 (B) and 0.002 (C). The units differ, but nothing shows the bias was predicted. | "the measured coverage fell inside each arm's plant range (wide: 6 to 10 points); the measured bias, 0.006, was larger than the largest plant bias." |

**`report/analysis.md`**

| Where | Verdict | Evidence | Proposed wording |
|---|---|---|---|
| "By setting": "no interval excludes 1 (`results/p4_contrasts.csv`)" | STRONGER | The three pooled rows that decide P4 all include 1: 0.408–1.044, 0.404–1.031 and 0.887–2.289. Other rows of the same file exclude 1 on the low side. Outcome step: A pooled 0.267–0.755, A1 0.290–0.755, A2 0.244–0.740, A3 0.266–0.787, without C 0.358–0.936. | "no interval of the three pooled contrasts excludes 1; for A's runs alone the outcome-step interval (0.27 to 0.75) lies below 1." |
| "No paired comparison … among A, B, C, C-all and R-BART has an interval that excludes zero" | STRONGER | `comparisons.csv` holds only B vs A, C vs B, C-all vs C, and A, B, C and C-all each against R-BART. C-all vs A and C-all vs B were not computed. All 7 that exist include zero; C-all vs C reaches −7.7e-07. | "None of the seven paired comparisons of squared errors made among these arms has an interval that excludes zero." |
| "All agent arms are accurate, and close to the reference" (the README repeats it) | STRONGER (ambiguous) | "The reference" can read as R-OLS, which is 0.141, and A vs R-OLS excludes zero (−0.0236 to −0.0155). C-all against R-BART is 0.024 against 0.019. | "…and close to the reference BART (RMSE 0.017 to 0.024 against 0.019)." |
| Protocol table, row 1, "then predicted the measured coverage" | STRONGER | The plant range 93.5–99.6% contains 95.7%, but it is a range and not a point forecast. The measured bias (0.006) was twice the largest plant bias (0.003). | "and the measured coverage then fell inside the plant range (93.5% to 99.6%, measured 95.7%)". |

The statement "RMSE is highest with a polynomial treatment model, an exponential outcome model, alignment 0.75 and full overlap" is OK for A, B, C, C-all and R-BART. It is not true of R-OLS: full overlap is 0.1352 against 0.1442 for one-term, and the step treatment model is the highest. It also leaves out 35% treated and high heterogeneity, which V46 lists (see point 7).

**`README.md`**

| Where | Verdict | Evidence | Proposed wording |
|---|---|---|---|
| "All agent arms are accurate and close to the reference; they differ in their intervals" | STRONGER | The arms also differ in PEHE: B and C 0.437 against A 0.329, interval 0.096–0.120. They differ in bias too: 0.006 for B, C and C-all against 0.001 for A. | "…close to the reference BART in RMSE; they differ in their intervals, and B and C are worse on individual effects." |
| Who wrote what: "sections 3 and 4 on 26/11" listed as checked by a reader, and "the parts added with the results on 26/11" for the README | NO SOURCE | `logs/control_checks/` has no 2026-11-26 record. The latest are the 2026-11-25 ones. | Mark it "(*to do*)", or add the record. |

**`docs/reflection_facts.md`**

| Where | Verdict | Evidence | Proposed wording |
|---|---|---|---|
| Section 0, "what the truth of 29/11 says" | WRONG (stale) | `scores/OPENED.json` gives 26/11 09:02:43. | "what the truth says" |

**Points 3, 4, 5, 7**

**3. Verdicts P1–P12.**
- The documents equal `predictions_verdicts.csv` and `headline.json`. P3, P11 and P12 are confirmed and the other nine are refuted. The count "9 of 12 refuted" and the fact sheet's list are right.
- The reason given for each matches the plan's rule:
  - P1: interval contains zero, point estimate on A's side. P2: 0.906 is outside [0.80, 0.90].
  - P3: |diff| = 2.6e-12 is below S = 0.0016, true by construction; the plan says so and the text says so.
  - P4: two contrasts are below 1, the plan needs all three above 1. P5: min(B, C) = 0.0211 against R-BART 0.0193.
  - P6: failure rate 0, and the rule needs more than 0. P7: no run names the benchmark (`p7_search.json` is empty for all six arms).
  - P8: interval 0.096–0.120 is positive, and the rule needs it entirely below zero.
  - P9: 0.00257 is above S = 0.00163. P10: dist(C) − dist(C-all) = −0.026, and the rule needs more than +0.02.
  - P11 and P12: as in the plan.
- "P6 and P7 are refuted because nothing went wrong where trouble was expected" fits the sealed predictions: P6 predicted some failures, P7 predicted recognition.

**4. Confirmatory against exploratory.**
- Only P1 is called confirmatory, and TR4, the README and the analysis do this correctly. The plan says "P2–P10 are exploratory", and no document presents them as confirmatory.
- The PEHE test (P8) is described neutrally.
- C-all is labelled "(exploratory)" in the README table and in the analysis paragraph "The second lab (exploratory)". It is not labelled where a conclusion is drawn in TR3, V44's C-all numbers and L1, the analysis protocol row 4, or the README sentence "accepting every finding … did not improve accuracy". Add "(exploratory arm)" in those places.

**5. Dates and the deviation.**
- The documents agree with `scores/OPENED.json`: opened_at 2026-11-26T09:02:43+01:00, head 9e72ec3, 11 checks passed with "date: not before 2026-11-26".
- `scores/t13_log.txt` starts at 09:02:42 at 9e72ec3. The receipt `score` shows exit 0, 27.7 s, `git_informativo.head` 9e72ec3 with a diff hash present, and `prereg_check.py` sha256 67d663e4…, equal to the file on disk.
- At 9e72ec3 `prereg_check.py` still had `OPEN_NOT_BEFORE = 2026-11-29`. The comment above the constant and `notes.md`, "Decisions 26/11" and "26/11, 09:02", give the same story: Ludovico decided, the lock change was uncommitted, the plan text was left unchanged.
- No leftover sentence says the scores are not yet open. The remaining mentions of 29/11 are either historical ("the sealed plan said 29/11") or V17's original "fails until 29/11", which is now followed by "On 26/11 … 11 of 11". The one stale item is the fact sheet's "the truth of 29/11".
- No future date is wrong: 1/12 and 3/12 are still future steps.

**7. Internal consistency.**
- 46 checks and 46 errors are right. Counting rows in `error_analysis.md`: V1–V46 is 46 rows, and V41 and V42 are Ludovico's own. E1–E46 is 16 in 2.1, 14 in 2.2 and 16 in 2.3, which is 16 + 14 + 16 = 46. The 14 harness errors (E16–E25, E37, E38, E41, E42) match 2.4. The fact sheet's "41 before the scores + 2 + 3" also adds to 46.
- Shared quantities are the same in all four files: 0.000105 and its interval, A at 90.6%, 98.3% and 0.121 for C-all, 0.437 against 0.329, the plant ranges and the 14/22 and 9/22 forecasts. No quantity differs between files.
- Inconsistency: the analysis lists four levels with the highest RMSE, and V46 lists six, adding 35% treated and high heterogeneity. Both are true for the levels with at least 30 settings. Add the two levels to the analysis, or say "for example".
- The analysis opening note says sections 3 and 4 were written on 26/11, but one clause in section 2 ("Isolation and order") was also changed that day. This is minor.

**6. Analysis section 4 ("Limits" and the protocol table).**
- Each "What it showed here" cell has a source, apart from the two "predicted" wordings above.
- The BART limit checks out against `baseline/agreed.csv`: the BART variants give 0.015–0.035, and only the Oracle (0.010) is lower.
- The R-BART row is supported: 0.019 against 0.021 and 0.036 against 0.086, with the 0.998 correlation in `notes.md` 24/11.
- The "17 of 71" in the last row matches `report/VERIFIED.md`.
- B's spec explicitly "rejected comparing two estimators", so "it compared the method with no alternative" (TR2) is supported.
- No limit stated contradicts a source.

**Not checked**
- `results/report_tables.md` itself, the 17 tables and the scripts. I did not rerun anything.
- The unchanged parts of sections 1 and 2 of the analysis and of 1.1–1.6, treated as sources. The claims about how A1–A3 and C-all were built come from them.
- `costs/README.md` for "beyond the interview and the spec" beyond a grep (the interview and spec are in no arm's count).
- `notes.md` T10 and T11 and E28/E29 beyond reading the rows.
- The V42 date (1/12) and V41 "to do" status.
- `forecasts_check.csv`, `knob_levels_pooled.csv` and `scenario_ratios.csv`; I used only `forecasts_summary.csv` and `scenario_table.csv`.
- "7,700 datasets" and the paper's "plain BART variants" coverage range. `agreed.csv` gives 0.81–0.88 for BART, MChains, PScore and Xval, but MBART SymInt is 0.90, so "plain BART variants" depends on which variants are meant.
- `truth/units/`, deliberately not opened.
`````
