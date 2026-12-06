# Reader's check of the numbers and counts of the error analysis, the README and the Reflection (3/12)

- **When:** 2026-12-03 10:19 to 2026-12-03 10:23 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of a side session (Claude Code session `54c04ec5`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 34 Bash, 1 bash.
- **Launched by:** a side session opened from the course folder on 3/12, the one in which Ludovico wrote the
  Reflection. Read-only: the reader changed no file of the repository.
- **Used for:** the corrections of 3/12. The four readers' findings were handed to the seventh control session as one
  list; what was done with each point is in `notes.md`, section of 3/12 on the corrections.
- **Not checked again:** the report is copied as the reader gave it; its counts are the reader's own.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `b5a0e21ce50c8de3…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only number and count check of report files. Report back in English.

Project: `/Users/monacelli/Documents/acic-eval` (a student's course project: an experiment comparing AI-agent pipelines that estimate a causal effect on simulated datasets; the repo is at a clean commit, nobody else is editing it right now). Files to check: `report/error_analysis.md` (long: about 10,000 words, mostly tables with rows V1…V52 for checks and E1…E51 for errors), `README.md`, and `report/reflection.md` (one page).

Goal: I need to know (a) whether the numbers that come from the result files are right, and (b) whether the documents' own counts of their rows are right.

Part A — numbers against the result files:
1. In `report/error_analysis.md`, check every number in sections 1.6, 1.7 and 1.8 (rows V41, V42, V52, V44–V51), in the paragraph "Arm A (the agent alone)" of 2.1, in L1 and L2, in 2.4, and in the table of 2.5 (TR1–TR4), against the files they come from: `results/` (`arm_summary.csv`, `comparisons.csv`, `predictions_verdicts.csv`, `posthoc_intervals.csv`, `own_validation.csv`, `scenario_table.csv`, `forecasts_check.csv` or `forecasts_summary.csv`, `headline.json`), `scores/` (`compare_B_vs_A1+A2+A3.json`, `<arm>/summary.json`), `costs/per_arm.csv`.
2. In `README.md`, check every number in the sections "The headline result" and "Reproduce the headline number" and any cost or count elsewhere, against the same files.
3. In `report/reflection.md`, check every number (0.021, 0.018, the statement about the 95% interval of the paired difference, 0.719/0.771/0.948/0.944, 1.44, 98.3%, 76 of 77, twelve/eight/three findings, 79.7%, "about 96%", 231). For the ones that are not in `results/`, the sourced values are in `docs/reflection_facts.md` (a fact sheet, each row with its source) and `notes.md` (a long dated log: grep it, do not read it whole).
Recompute derived numbers yourself with python from the source values.

Part B — the documents' own counts:
4. Count the rows actually present in `report/error_analysis.md`: how many V ids, how many E ids (list missing ids in each sequence), how many E rows in each of the sections 2.1, 2.2, 2.3, how many L and TR items.
5. Compare with every sentence in `report/error_analysis.md`, `README.md`, `report/analysis.md`, `report/VERIFIED.md` and `docs/reflection_facts.md` that states such a count (for example "Fifteen of the 50 errors listed are in the harness and the tools" with its list of ids in section 2.4; any "51 checks", "52 checks", "50 errors", "16 of the analyst agent, 15 of the harness and tools, 19 of the control session"; "five control sessions"). Report each sentence whose count does not match the rows, with file and line.
6. For the list of ids given in section 2.4 for the harness and tools errors, check that each id is really a row of section 2.2 and that no row of 2.2 is missing from the list.

Hard constraints:
- Change nothing in `/Users/monacelli/Documents/acic-eval` and do not run any of the project's own scripts (several write files). Use your own throwaway python that only reads. Temp files, if any, go in `/private/tmp/claude-501/s/148495261317/scratchpad/agentB/`.
- `ls` with no folder argument can hang in this shell: always give it a path. Paths starting with `arms/…` are not in this folder; skip numbers whose only source is there and list them as "source not in this folder".
- Markdown table rows are very long single lines: when you grep for an id, read the whole line.

What to return (compact, no narrative):
- Part A: counts (checked / match / match up to stated rounding / mismatch / not traceable) per file, then a table of every mismatch and not-traceable item: file, line, quoted phrase, source file, value found (full precision), one line on the problem.
- Part B: the actual counts, then each sentence that disagrees with them (file, line, quote, what it should be according to the rows).
- Say explicitly what you did not get to. Do not report a number as matching unless you opened the source and saw the value.
`````

## Report

`````text
Nothing was changed in the repo and none of its scripts ran. My own throwaway script is /private/tmp/claude-501/s/148495261317/scratchpad/agentB/cnt.py (read-only). Every "match" below means I opened the source and saw the value.

## Part A: numbers against sources

| File | Items checked | Match | Match up to stated rounding | Mismatch | Not traceable (source not in this folder) |
|---|---|---|---|---|---|
| `report/error_analysis.md` (1.6, 1.7, 1.8, 2.1 Arm A, L1, L2, 2.4, 2.5, plus the closing paragraph under 2.5) | about 175 | about 55 (counts, ids, 1e-9 and 2.8e-17 type values, p-value-like decimals, 77 settings, 10,000 replicates, 14/22, 9/22, 9 of 12) | about 118 (3-decimal RMSE and PEHE, one-decimal percentages) | 0 | 4 |
| `README.md` ("The headline result", "Reproduce", other numbers) | about 62 | about 8 | about 54 (the table of 7 arms × RMSE/coverage/interval/length, 0.000105, −0.0000637, 0.000245) | 0 | 0 |
| `report/reflection.md` | 17 | 7 | 8 | 0 | 2, only from `arms/` (details below) |

- Counts are approximate because I counted numbers in groups, not one by one.
- **No numeric mismatch with the result files was found in any of the three files.**
- Sources opened: `results/arm_summary.csv`, `comparisons.csv`, `predictions_verdicts.csv`, `posthoc_intervals.csv`, `own_validation.csv`, `scenario_table.csv`, `forecasts_summary.csv`, `forecasts_check.csv`, `headline.json`; `scores/compare_B_vs_A1+A2+A3.json`, `scores/B/summary.json`, `scores/A1/summary.json`; `costs/per_arm.csv`, `costs/per_run.csv`.
- I also opened these extras, which you did not list: `logs/verifiche/*recompute*`, `*recompute-from-answers*` and `*posthoc-intervals*` receipt logs, `checks_v42/worksheet.md`, `logs/control_checks/2026-12-01-verify-v52.md`, `docs/reflection_facts.md`, and `notes.md` (by grep).

### Items worth knowing, none of them a mismatch
- **Derived numbers I recomputed:**
  - 0.121/0.086 = 1.4106, which matches "1.4 times as long" (TR3).
  - V52 "headline and seven other numbers" is 1 + 1 share + 4 RMSEs + 2 coverages = 8, consistent.
  - 30,631 s / 3600 = 8.508 h, which matches "8.51 h" in `docs/reflection_facts.md` and `costs/README.md`.
  - The own_validation plant ranges are 6.1, 8.7 and 5.6 points wide. The text under 2.5 says "6 to 9 points", which is correct only up to rounding.
- **V46 (scenario table):**
  - A, higher levels: 0.0217 to 0.0242, stated "0.022 to 0.024". Other levels with at least 30 settings: 0.0095 to 0.0138, stated "0.009 to 0.014".
  - B and C, higher levels: 0.0235 to 0.0251, stated "0.023 to 0.025". Other levels: 0.0162 to 0.0191, stated "0.016 to 0.019".
- **V41:** the receipt `recompute` shows a largest difference of 2.78e-17, stated "2.8e-17". The five numbers are the mean difference plus 4 RMSEs.
- **V47:** the receipt shows a largest difference of 2.4e-16 (C-all). Tests are 4 of 4, and `posthoc-intervals-tests` is 5 of 5.
- **V42 (1 of 31 in B, 1 of 22 in C, 2 of 35 in C-all):** matches `checks_v42/worksheet.md`, not a `results/` file.
- **V51:** Astra ids V1–V7, A1–A9, R1–R4, X1–X5 give 25 rows. Fable ids V-1–V-10, A-1–A-10, R-1–R-9, X-1–X-13 give 42 rows, as stated. I did not recount "14 by both, 44 by one, 58 total"; the sorting rule in the decisions file allows a row to be split into several gaps.
- **Costs:** the ARM TOTAL values match every cost in `docs/reflection_facts.md` and the README/error_analysis: 1.783, 2.2076, 3.9945, 10.0389, 10.5018, 33.6182 USD, plus 0.2038 for `B-try1` and 1.5528 for C-all run 5. The README itself states no cost.
- **Reflection numbers:**
  - Matched in `results/`: 0.021 and 0.018; the paired-difference interval (−6.37e-05 to 2.45e-04, which contains zero); 98.3% (0.98268); 79.7% (0.79654); about 96% (0.9654 and 0.9567); 231.
  - 0.944 and 0.948: matched in `own_validation.csv`.
  - 0.719 and 0.771: matched in `notes.md` line 428. 0.771 is also in `checks_v42/worksheet.md` as 0.77056.
  - 1.44: `notes.md` line 475 (range 1.10–2.15, median 1.44).
  - 76 of 77: `notes.md` line 332.
  - twelve, eight, three findings: `notes.md` lines 278, 380 and 1038–1039.
  - 0.948 and 0.944 are the S-extrap and S-both coverage values after the fix.

### Not traceable in this folder
| File | Line | Phrase | Source | Problem |
|---|---|---|---|---|
| `error_analysis.md` | 311 (TR1) | "A1 17 of 18 covered, A2 11 of 12, A3 0.967 on 30 datasets" | `arms/*/results/report.md` | source not in this folder |
| `error_analysis.md` | 311 (TR1) | A1's report quote "fits anything from about 0.73 to 1.0" | `arms/A1/results/report.md` | source not in this folder |
| `error_analysis.md` | 225 (L1) | "0.719 and 0.771", "0.948 and 0.944" | `arms/C-all/results/claims.jsonl` | the arms source is absent, but the values are confirmed in `notes.md`, `own_validation.csv` and the V42 worksheet, so not a real gap |
| `error_analysis.md` | 160 (V52) | "exit code 0", "no failed lookup", "within a relative 1e-9" | `checks_spreadsheet/compare.py`, workbook | I did not run it, as instructed. There is no receipt. `logs/control_checks/2026-12-01-verify-v52.md` and `notes.md` line 1724 say a reader ran it. The values it compares do match `scores/` |
| `docs/reflection_facts.md` | various | claims.jsonl-sourced values | `arms/` | not read |

Not read at all: the numbers in `error_analysis.md` outside the sections you named (for example V48's 308 files and E49's 66 of 308 and 19 datasets) and anything sourced only from `arms/`.

### Reflection word count (minor)
`report/VERIFIED.md` line 12 says 498 words, limit 500. My counts: `wc -w` gives 507; 502 counting only tokens with letters or digits, title included; 494 without the title and the "#" and "*" tokens. It is at or over 500 depending on the counting rule.

## Part B: the documents' own counts

**Actual row counts in `report/error_analysis.md`**
- V ids: 52 (V1–V52, none missing, none duplicated). By section: 1.1 has 7, 1.2 has 7, 1.3 has 6, 1.4 has 12, 1.5 has 9, 1.6 has 3, 1.7 has 3, 1.8 has 5.
- E ids: 50 (E1–E51, only E47 missing, none duplicated).
- E rows in 2.1: 16 (E1–E15, E36).
- E rows in 2.2: 15 (E16–E25, E37, E38, E41, E42, E49).
- E rows in 2.3: 19 (E26–E35, E39, E40, E43–E46, E48, E50, E51).
- L items: 2 (L1 at line 225, L2 at line 231). TR items: 4 (TR1–TR4).

**Sentences that agree with these counts**
- `error_analysis.md` line 293, "Fifteen of the 50 errors listed": the list is E16–E25 (10), E37, E38, E41, E42, E49, which makes 15.
- Item 6: each of those 15 ids is a row of section 2.2, and no row of 2.2 is missing from the list. The list equals 2.2 exactly.
- `docs/reflection_facts.md` line 125, "52 (V1–V52) since 1/12, 51 since the evening of 30/11, 46 before; three against the truth (V44–V46), five added after the final blind review (V47–V51), one on 1/12 (V52)": consistent, since 46 + 5 = 51 and 51 + 1 = 52.
- `docs/reflection_facts.md` line 126, "50 … (E1–E51 without E47): 16 of the analyst agent, 15 of the harness and tools, 19 of the control session and protocol; plus L1, L2 and TR1–TR4": agrees with the rows.
- `error_analysis.md` line 9, "rows E48 to E51 (E47 was removed …)": agrees.
- `error_analysis.md` line 272 (E43), "five missing errors added (E36–E40)" and "rows E41–E44 added": agrees, as all of those ids exist.
- `error_analysis.md` line 2.4 references and `analysis.md` references (V8–V12, V17–V19, E28/E29, E19/E21): all those ids exist.
- `README.md` (twelve predictions, P1–P8 and P9–P12, three reference arms, six agent arms) and `report/analysis.md`: I found no stated V/E row count that disagrees.

**Sentences that disagree**
| File:line | Quote | Problem |
|---|---|---|
| `error_analysis.md`:20–23 vs `README.md`:156–158 | error_analysis: "There were five, one after the other" (last one "from 30/11 on Fable 5.2"). README: "There were seven … the sixth (1/12) … the seventh (1–3/12) on Claude Opus 5.5" | The two documents give different counts of control sessions. This is not a row count, so I cannot say which is right from the rows. The error analysis is stale against `VERIFIED.md` line 13, which says the README was changed on 3/12 to count seven. The error analysis was edited on 1/12 (V52, E47 removed) after its fifth session, so its "five" and its list of who ran what no longer cover the sixth and seventh. |
| `report/reflection.md`:10 | "A Claude Code control session ran the experiment" | Singular against the README's seven. `VERIFIED.md` line 12 already records this as "one statement wrong … Ludovico's corrections … not done". |
| `report/VERIFIED.md`:10 | "The same day E47 was extended to the Reflection" | Historical text, but E47 no longer exists as a row (removed 1/12). The reader has no way to resolve it. |
| `report/VERIFIED.md`:12 | "498 words (limit 500)" | See the word count note above (494–507 depending on rule). |

I found no sentence in the five files that states a V or E count different from the rows (52, 50, 16/15/19, 15).

## Not done
- No numbers checked outside the sections you named in `error_analysis.md`, apart from the V51 id counts and the cost figures.
- `report/analysis.md` was read only for its count sentences and V/E references, not for its numbers.
- I did not open the `arms/` files or run `checks_spreadsheet/compare.py`. I did not read the xlsx workbook.
- I did not independently recount the V51 "14 by both, 44 by one".
`````
