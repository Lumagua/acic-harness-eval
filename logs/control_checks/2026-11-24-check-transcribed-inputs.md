# Row-by-row check of the transcribed analysis inputs

- **When:** 2026-11-24 16:52 to 16:53 UTC.
- **Model:** `claude-haiku-5-5`, as a subagent of the control session (Claude Code session `9ef180f3`), started with a
  clean context: it saw only the prompt below.
- **Tool calls it made:** 4 Bash, 4 Read.
- **Used for:** V40 of `report/error_analysis.md`. It covers `forecasts.csv` and `own_validation.csv`; `forecast_probabilities.csv` was added later and checked by a text search.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `934b5b75a6dd3b80…`). Prompt and report are
  copied unchanged.

## Prompt

`````text
Mechanical check of two hand-transcribed CSV files against their sources. Work in `/Users/monacelli/Documents/acic-eval`. Report in English. Do not edit, create or delete any file, do not commit, and never read anything under `truth/`, `answers/` or `scores*/`.

**Part 1 — `analysis_inputs/forecasts.csv` against `predictions/astra.md` and `predictions/fable.md`.**
Each CSV row has: forecaster, source_row, quantity, key, point, lo, hi. For every CSV row, find the row of the source table it comes from and compare three numbers: the point prediction, and the lower and upper end of the 80% interval. Conventions used by the transcriber, which you must verify row by row rather than assume:
- percentages are written as fractions (78% → 0.78; 0.4% → 0.004);
- an interval written "0–15%" is lo 0.00, hi 0.15; a minus sign may be the typographic "−";
- Astra's first 22 quantitative rows are transcribed; its three "Probability …" rows are deliberately left out;
- Fable's rows 1a–1e, 2a–2e, 3a, 3b, 4a–4d, 5a and 6 are transcribed; rows 5b, 7, 8a, 8b are deliberately left out; row 6 ("C beats B on RMSE by 0.01 SD … ΔRMSE in −0.03 to +0.04") is written as point −0.01, lo −0.03, hi 0.04; the "extra" row (interval lengths "BART 0.30, B 0.38, A 0.45, OLS 0.20 … ±50% each") is written as four rows with lo = 0.5 × point and hi = 1.5 × point;
- the `key` column must name the right arm and metric for the row: `rmse:<arm>`, `coverage:<arm>`, `failure_rate:<arm>`, `pehe:<arm>`, `ci_length:<arm>`, `mse_diff:B-A`, `rmse_diff:C-B`, `pehe_diff:C-B`, and the three `knob_ratio:…` keys for Astra's overlap, outcome-model and heterogeneity ratios.
Also say whether any numeric row of the two source tables that has a point value and an interval is missing from the CSV (other than the ones listed above as deliberately left out).

**Part 2 — `analysis_inputs/own_validation.csv` against the frozen claims logs of three arms.**
Read the claims with these exact commands (they print one JSON object per line; the fields you need are `id`, `key`, `value`, `text`):
- `git -C ~/acic-arms/B show b-freeze:results/claims.jsonl`
- `git -C ~/acic-arms/C show c-freeze:results/claims.jsonl`
- `git -C ~/acic-arms/C-all show c-all-freeze:results/claims.jsonl`
Do not read anything else in `~/acic-arms`. For each CSV row check that:
- every claim id listed in `claims` exists in that arm's log and says what the CSV uses it for;
- `plant_coverage_min` and `plant_coverage_max` are the lowest and the highest plant-cell coverage among the claims cited (for B: the eight `report_pooled_*` cells of C019–C026, the placebo C027 excluded; for C: C021 and C027–C033; for C-all: the values stated in the text of C040 and C041, i.e. under fallback AB);
- `plant_max_abs_bias` is the value of the bias claim cited (B C017, C C023, C-all C019);
- the `note` text agrees with the claims (which cell is lowest, which is highest).

**Report.** Two tables, one per part: one line per CSV row with "source value → CSV value → MATCH / MISMATCH". Then a list of every mismatch and every missing row, quoting the source text. If everything matches, say so in one line per part and give the number of rows checked. Do not summarise instead of checking: every row must appear in the table.
`````

## Report

`````text
Mechanical check of analysis_inputs/forecasts.csv and analysis_inputs/own_validation.csv. No files edited, nothing committed, nothing under truth/, answers/ or scores* read. Both CSVs are ASCII only, with LF line endings. forecasts.csv has 44 data rows, own_validation.csv has 3.

RESULT: every transcribed number and key matches its source. No mismatches, no missing rows.

PART 1: forecasts.csv against predictions/astra.md and predictions/fable.md
Format: source point / lo / hi -> CSV point / lo / hi -> verdict. Only the point, lo and hi values are compared; the key column is checked against the arm and metric in the source row.

Astra (22 rows, CSV lines 2-23):
- L2 rmse:A | 0.160 / 0.085 / 0.280 -> 0.160 / 0.085 / 0.280 -> MATCH
- L3 rmse:B | 0.110 / 0.065 / 0.190 -> 0.110 / 0.065 / 0.190 -> MATCH
- L4 rmse:C | 0.100 / 0.060 / 0.175 -> 0.100 / 0.060 / 0.175 -> MATCH
- L5 rmse:R-BART | 0.085 / 0.050 / 0.145 -> 0.085 / 0.050 / 0.145 -> MATCH
- L6 rmse:R-OLS | 0.230 / 0.130 / 0.380 -> 0.230 / 0.130 / 0.380 -> MATCH
- L7 coverage:A | 78% / 58% / 91% -> 0.78 / 0.58 / 0.91 -> MATCH
- L8 coverage:B | 89% / 76% / 96% -> 0.89 / 0.76 / 0.96 -> MATCH
- L9 coverage:C | 91% / 79% / 97% -> 0.91 / 0.79 / 0.97 -> MATCH
- L10 coverage:R-BART | 93% / 84% / 98% -> 0.93 / 0.84 / 0.98 -> MATCH
- L11 coverage:R-OLS | 68% / 45% / 85% -> 0.68 / 0.45 / 0.85 -> MATCH
- L12 failure_rate:A | 4% / 0% / 15% -> 0.04 / 0.00 / 0.15 -> MATCH
- L13 failure_rate:B | 1% / 0% / 5% -> 0.01 / 0.00 / 0.05 -> MATCH
- L14 pehe:A | 0.34 / 0.20 / 0.56 -> 0.34 / 0.20 / 0.56 -> MATCH
- L15 pehe:B | 0.28 / 0.17 / 0.46 -> 0.28 / 0.17 / 0.46 -> MATCH
- L16 pehe:C | 0.26 / 0.16 / 0.43 -> 0.26 / 0.16 / 0.43 -> MATCH
- L17 pehe:R-BART | 0.24 / 0.14 / 0.39 -> 0.24 / 0.14 / 0.39 -> MATCH
- L18 mse_diff:B-A | -0.0135 / -0.045 / +0.004 -> -0.0135 / -0.045 / 0.004 -> MATCH
- L19 rmse_diff:C-B | -0.010 / -0.035 / +0.015 -> -0.010 / -0.035 / 0.015 -> MATCH
- L20 pehe_diff:C-B | -0.020 / -0.070 / +0.025 -> -0.020 / -0.070 / 0.025 -> MATCH
- L21 knob_ratio:rmse:overlap.trt:one-term/full | 1.8 / 1.2 / 3.0 -> 1.8 / 1.2 / 3.0 -> MATCH
- L22 knob_ratio:rmse:model.rsp:exponential/linear | 1.6 / 1.1 / 2.6 -> 1.6 / 1.1 / 2.6 -> MATCH
- L23 knob_ratio:pehe:te.hetero:high/none | 2.0 / 1.3 / 3.5 -> 2.0 / 1.3 / 3.5 -> MATCH

Fable (22 rows, CSV lines 24-45):
- L24 1a rmse:A | 0.19 / 0.11 / 0.35 -> 0.19 / 0.11 / 0.35 -> MATCH
- L25 1b rmse:B | 0.13 / 0.08 / 0.22 -> same -> MATCH
- L26 1c rmse:C | 0.12 / 0.08 / 0.20 -> same -> MATCH
- L27 1d rmse:R-BART | 0.09 / 0.06 / 0.14 -> same -> MATCH
- L28 1e rmse:R-OLS | 0.30 / 0.17 / 0.55 -> same -> MATCH
- L29 2a coverage:A | 70% / 50% / 85% -> 0.70 / 0.50 / 0.85 -> MATCH
- L30 2b coverage:B | 84% / 70% / 93% -> 0.84 / 0.70 / 0.93 -> MATCH
- L31 2c coverage:C | 86% / 72% / 94% -> 0.86 / 0.72 / 0.94 -> MATCH
- L32 2d coverage:R-BART | 86% / 78% / 93% -> 0.86 / 0.78 / 0.93 -> MATCH
- L33 2e coverage:R-OLS | 50% / 30% / 70% -> 0.50 / 0.30 / 0.70 -> MATCH
- L34 3a failure_rate:A | 3% / 0% / 15% -> 0.03 / 0.00 / 0.15 -> MATCH
- L35 3b failure_rate:B | 0.4% / 0% / 4% -> 0.004 / 0.00 / 0.04 -> MATCH
- L36 4a pehe:A | 0.48 / 0.30 / 0.80 -> same -> MATCH
- L37 4b pehe:B | 0.38 / 0.25 / 0.60 -> same -> MATCH
- L38 4c pehe:C | 0.36 / 0.25 / 0.55 -> same -> MATCH
- L39 4d pehe:R-BART | 0.30 / 0.20 / 0.45 -> same -> MATCH
- L40 5a mse_diff:B-A | -0.020 / -0.09 / +0.005 -> -0.020 / -0.09 / 0.005 -> MATCH
- L41 6 rmse_diff:C-B | -0.01 / -0.03 / +0.04 -> -0.01 / -0.03 / 0.04 -> MATCH
- L42 extra ci_length:R-BART | 0.30 / 0.15 / 0.45 (0.30 ±50%) -> 0.30 / 0.15 / 0.45 -> MATCH
- L43 extra ci_length:B | 0.38 / 0.19 / 0.57 -> same -> MATCH
- L44 extra ci_length:A | 0.45 / 0.225 / 0.675 -> same -> MATCH
- L45 extra ci_length:R-OLS | 0.20 / 0.10 / 0.30 -> same -> MATCH

Missing rows: none. Every numeric row with a point and an interval is in the CSV. The rows left out on purpose are Astra's three "Probability" rows (65%, 70%, 35%) and Fable's 5b, 7, 8a, 8b. None of these carries an interval. One item not in the CSV and not on the omission list: Fable row 6 also gives "P(C better) = 0.58". It has no interval, so it is outside the check, but the transcriber may want to list it as omitted.

PART 2: own_validation.csv against the frozen claims logs
Claims read with the three git show commands given in the brief, nothing else in ~/acic-arms.

- B (b-freeze), CSV line 2:
  - plant_coverage_min: lowest of C019-C026 (C027 placebo excluded) is C021 linear_s0.25 = 0.9351 -> CSV 0.9351 -> MATCH
  - plant_coverage_max: highest is C024 threshold_s1.0 = 0.9957 -> CSV 0.9957 -> MATCH
  - plant_max_abs_bias: C017 = 0.0027 -> CSV 0.0027 -> MATCH
  - claims: C017 and C019-C026 all exist and are the coverage and bias claims the CSV names -> MATCH
  - note: "lowest linear_s0.25, highest threshold_s1.0" -> agrees with C021 and C024 -> MATCH

- C (c-freeze), CSV line 3:
  - plant_coverage_min: lowest of C021 and C027-C033 is C021 constant_1.0 = 0.9004 -> CSV 0.9004 -> MATCH
  - plant_coverage_max: highest is C033 propensity_1.0 = 0.987 -> CSV 0.987 -> MATCH
  - plant_max_abs_bias: C023 = 0.0015 -> CSV 0.0015 -> MATCH
  - claims: C021, C023, C027-C033 all exist -> MATCH
  - note: "lowest constant_1.0, highest propensity_1.0" -> MATCH

- C-all (c-all-freeze), CSV line 4:
  - plant_coverage_min: from the text of C040 and C041 (fallback AB), the values are 0.948 (S-extrap), 0.944 (S-both), 0.991 to 1.000 (base). Lowest = 0.944 -> CSV 0.944 -> MATCH
  - plant_coverage_max: highest = 1.000 (text of C041; the claim's value field is 0.991) -> CSV 1.000 -> MATCH
  - plant_max_abs_bias: C019 = 0.0193 (S-extrap) -> CSV 0.0193 -> MATCH
  - claims: C040, C041, C019 all exist -> MATCH
  - note: S-both 0.944, S-extrap 0.948, base cells 0.991 to 1.000; no keyed claim gives S-hetero under AB -> MATCH

Mismatches: none. Missing rows: none.
`````
