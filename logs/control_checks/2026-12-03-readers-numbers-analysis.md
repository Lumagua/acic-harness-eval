# Reader's check of the numbers of the analysis (3/12)

- **When:** 2026-12-03 10:19 to 2026-12-03 10:21 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of a side session (Claude Code session `54c04ec5`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 12 Bash, 1 Read.
- **Launched by:** a side session opened from the course folder on 3/12, the one in which Ludovico wrote the
  Reflection. Read-only: the reader changed no file of the repository.
- **Used for:** the corrections of 3/12. The four readers' findings were handed to the seventh control session as one
  list; what was done with each point is in `notes.md`, section of 3/12 on the corrections.
- **Not checked again:** the report is copied as the reader gave it; its counts are the reader's own.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `e50c40800783b2eb…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only number check of one report file. Report back in English.

Project: `/Users/monacelli/Documents/acic-eval` (a student's course project: an experiment comparing AI-agent pipelines that estimate a causal effect on simulated datasets; the repo is at a clean commit, nobody else is editing it right now). The file to check is `report/analysis.md` (about 2,500 words, sections 1–4, with tables).

Goal: confirm that every number written in `report/analysis.md` equals the value in the file it comes from. I need to know which numbers are wrong, which are rounded in a way that changes the statement, and which I could not trace.

How:
1. Read `report/analysis.md` in full.
2. For every numeric statement in sections 2, 3 and 4 (RMSE, bias, coverage, interval lengths, PEHE, differences and their intervals, ratios, counts of datasets/settings/rows, costs, minutes, dates and times, percentages, the predictions table "Numbers behind it"), find the value in its source. The sentence usually names the source in backticks. The main sources are in `results/` (`arm_summary.csv`, `comparisons.csv`, `predictions_verdicts.csv`, `posthoc_intervals.csv`, `p4_contrasts.csv`, `own_validation.csv`, `headline.json`, `forecasts_check.csv`, `report_tables.md`, `scenario_table.csv`), `scores/`, `costs/` (`per_arm.csv`, `interventions.csv`), `baseline/agreed.csv`, `seeds.json`, `notes.md` (a long dated log: search it with grep, do not read it whole), `analysis_plan/analysis_plan.md`. Recompute derived numbers yourself (e.g. a ratio of two lengths, a spread = largest minus smallest RMSE, "1.41 times") from the source values with python.
3. Paths that start with `arms/…` are not in this folder; the arms live in `~/acic-arms/<arm>/` (may be unreadable from your sandbox: if so, mark those numbers "source not readable" and move on).

Hard constraints:
- Change nothing in `/Users/monacelli/Documents/acic-eval` and do not run any of the project's own scripts (several of them write files). Use your own throwaway python one-liners that only read. If you need a temp file, put it in `/private/tmp/claude-501/s/148495261317/scratchpad/agentA/`.
- `ls` with no folder argument can hang in this shell: always give it a path. Do not pipe a check into `tail`/`head` when you need its exit code.
- Text extracted by grep can miss numbers split across a line break in the markdown: read the lines around a hit.

What to return (keep it compact, no narrative):
- Counts: statements checked, exact matches, matches up to stated rounding, mismatches, not traceable.
- A table of every mismatch and every not-traceable item: line number in `report/analysis.md`, the quoted phrase, the source file and the value found there (full precision), and one line on why it is a mismatch.
- Separately, list every place where the same quantity appears twice inside `analysis.md` with different values or different rounding.
- Say explicitly which sections or tables you did not get to, if any. Do not report a number as matching unless you opened the source and saw the value.
`````

## Report

`````text
Number check of `report/analysis.md`: I found no wrong numbers and no rounding that changes a statement. A few items I did not trace to a numeric source are listed below.

**Counts (approximate, I counted by hand)**
- Statements checked: about 215.
- Exact matches (counts, dates, identical digits): about 30.
- Match up to the stated rounding: about 185.
- Mismatches: 0.
- Not traceable: 5 (listed below).
- A rounding that changes a statement: none.

I recomputed these with python from the source values:
- The RMSE of B at the interval ends, 0.0166 and 0.0242 (report: 0.017 / 0.024).
- The interval-length ratio C-all/C, 1.4106 (report: 1.41).
- A's spread, 0.0016267 (report: 0.0016 and 0.002).
- The C-all minus C RMSE gap, 0.0025675 (report: 0.0026 and 0.003).

**What I opened and saw**
- Results files: `arm_summary.csv`, `comparisons.csv`, `predictions_verdicts.csv`, `posthoc_intervals.csv`, `p4_contrasts.csv`, `own_validation.csv`, `headline.json`, `forecasts_check.csv`, `report_tables.md`, `p7_search.json`.
- Cost files: `costs/per_arm.csv`, `costs/interventions.csv`.
- Other sources: `baseline/agreed.csv`, `seeds.json`, `analysis_plan.md`, `analysis.py` (only to see what the 5.0e-10 is), `report/error_analysis.md`, `report/VERIFIED.md`, and `notes.md` by grep with context.

**Checked and matching**
- **Section 2:**
  - 4,802 rows, 58 covariates, 77 settings, 231 measurement datasets (`seeds.json`: 77 settings, 1 dev and 3 measurement seeds each).
  - Median 0.668 and IQR 0.552–0.779 against 0.68 and 0.57–0.79 (`notes.md`, T2).
  - Six generator parameters (T3 has 6 knobs).
  - 10,000 bootstrap replicates.
  - B's check: 0.896 in one cell, 90% threshold, eight cells.
  - Codex's spec review: 12 findings, 4 accepted, 8 rejected (`error_analysis.md`, V30).
  - RMSE 0.018398 and 0.018411.
  - C-all against C: median 0.24 of C's standard error and median length ratio 1.45 (`notes.md`, C-all).
  - 5.0e-10 (`headline.json`: 4.986e-10).
- **Section 3 tables:**
  - All 10 arms × 5 columns of the arm table (RMSE, bias, coverage, length, PEHE).
  - All 7 rows of the coverage-interval table.
  - All 12 rows of the predictions table, including P11's 0.719 and 0.771 (`error_analysis.md`, L1; `notes.md`).
- **Section 3 text:**
  - P1 interval and mean (0.000105, −0.0000637, 0.000245).
  - "Seven paired comparisons" (3 + 4): all seven include zero, and the four against R-OLS exclude it.
  - Interval lengths 0.029, 0.070, 0.086.
  - PEHE interval 0.096–0.120.
  - A2 0.284 and A1/A3/R-BART 0.351.
  - P4 ratios 0.64/0.63/1.48 and their intervals (0.41–1.04, 0.40–1.03, 0.89–2.29).
  - Paper context: RMSE about 0.02, coverage 0.81–0.88, length about 0.04, linear model 0.14 (`baseline/agreed.csv`).
  - R-OLS coverage 25.5%.
  - C-all: RMSE 0.024, coverage 98.3%, length 0.121, 1.41×; paired interval −7.7e-07 to 0.000283.
  - 22 forecasts per model; 14 (Astra) and 9 (Fable) inside the 80% interval.
  - Costs: A 1.78–3.99, B 10.04, C 10.50, C-all 33.62 USD; B's two interventions, 8 minutes.
- **Section 4:**
  - Plant range 93.5%–99.6% against measured 95.7%, and the same "inside" result for C and C-all.
  - R-BART RMSE 0.019 against B 0.021, lengths 0.036 against 0.086.
  - Correlation 0.998 (`notes.md`, 24/11).
  - A's RMSE 0.017–0.019 and coverage 79.7/96.5/95.7.
  - 98.3% (96.5%–99.6%).
  - "17 of 71 statements" (`VERIFIED.md` and E43).
- Dates and dated claims, each seen in `notes.md` or `error_analysis.md`:
  - 16/11 seals; P9–P12 sealed 19/11; plan sealed 24/11 (V16).
  - Scores opened 26/11 against 29/11 in the plan (E45).
  - V47 on 30/11; V52 on 1/12.
  - E48 and V51 on 30/11.
  - R freeze on 24/11.
  - C-all's gate failed in its build 2.

**Not traceable to a numeric source (5)**

| Line | Phrase | What I found | Why |
|---|---|---|---|
| 85, 88 | `arms/B/results/report.md`, `arms/C-all/results/report.md`, `results/report.md` of A1–A3 | Not read (`~/acic-arms`). | Source not readable; these back descriptions of the estimators, not numbers. |
| 265 | "C-all's [check failed] twice" | `notes.md` says the primary gate and fallback A both failed on S-extrap and S-both. | I did not independently confirm it as "twice"; I read it as two failures. |
| 193 | "Its rule needed all three above 1" | `p4_contrasts.csv` has a `holds` column (False, False, True). | The rule text lives in `analysis_plan.md` section 4, which I did not read. |
| 22, 56, 120, 128 | Cites of design-spec decisions 1, 4–6, 13 and plan sections 2–4, 7–10 | Not opened. | I only confirmed the plan's bootstrap line (10,000 replicates and the seed). |
| 188 | "C-all's PEHE equals C's in the mean only" | 0.436673 against 0.436661 (`arm_summary.csv`). | Matches in the mean; the per-dataset claim is not in a file I opened (V31 is cited and I did not read it). |

**Same quantity written differently inside `analysis.md`**

| Quantity | Place A | Place B | Note |
|---|---|---|---|
| A's RMSE spread | line 203, "A's spread (0.0016)" | lines 215 and 221, `spread_A 0.002` | Same source value 0.001626695; different rounding. |
| C-all minus C RMSE | line 203, "0.0026" | line 221, `difference 0.003` | Same value 0.0025675; different rounding. |
| C-all interval length against C | line 105, "median ratio of the interval lengths is 1.45" | line 203, "intervals of 0.121, 1.41 times C's" | Two different statistics: median of per-dataset ratios (`notes.md`) against ratio of mean lengths (0.12108/0.08584). A reader could take them as one quantity. |
| P1 B and A RMSE | line 142, "0.017 or 0.024 against A's 0.018" | lines 139–140 and 213 | Consistent (pooled A = 0.0184105). The table's "A (mean of the three runs)" 0.018 is the mean of the runs' values, 0.0183981; the two A values are labelled and match. |
| A2 bias | line 149, "0.000" | `arm_summary.csv`: 0.000346 | Displays as zero but is not zero; no statement depends on it. |

One more thing to know: line 200 cites `headline.json` for "largest absolute difference between their estimates is 5.0e-10". That is the absolute difference in estimates (4.986e-10) and it matches. `error_analysis.md` V31 gives a different quantity with a similar number (relative 2.7e-10 in estimates, 5.0e-10 in individual effects). The two are not the same thing and should not be mixed up.

**Not covered**
- Section 1 other than the prediction rules (P1–P12) and the dates in the header. Section 1 has few numbers.
- The sealed commit hashes and the E/V/L ids as pointers (I opened the rows that carry numbers).
- Everything under `arms/…`.
- `scenario_table.csv` (V46 is cited by name only, no number from it appears in `analysis.md`).
- `docs/design/design-spec.md` and `analysis_plan.md` beyond the bootstrap line.
`````
