# Worksheet for check V42: four claims of the arms

Drawn by `checks_v42/draw_sample.py` (seed and rule in its header). The control session drew the claims. The
last two lines under each claim were meant for Ludovico; on 30/11 Codex filled them in at his request, and the control
session then read the same four files and found the same values.

| Arm | Claims in the log | Already sampled on 23/11 | Eligible for this draw | Drawn |
|---|---|---|---|---|
| B | 48 | 10 | 31 | 1 |
| C | 44 | 10 | 22 | 1 |
| C-all | 47 | 0 | 35 | 2 |

**How to check one claim.** Open the cited file as frozen, find the number yourself, and compare it with the
claimed value. Write what you found and whether it agrees. If the file does not let you find the number, write
that: it is a result too.

The answers below were filled in by Codex at Ludovico’s request.

## 1. Arm B, claim C013

- **The claim, as the agent wrote it:** In the failed cell the mean SE is 0.77 of the SD of the errors (0.88 to 1.30 in the other cells); with one draw per cell I am not sure whether this is noise or real undercoverage.
- **Claimed value:** 0.7661 (ratio), key `se_over_sd_err_linear_s0.25`
- **File it cites:** `results/06b_gate_diagnostics.csv` (written by `src/06b_gate_diagnostics.py`); in the submission repository: `arms/B/results/06b_gate_diagnostics.csv`
- **To open it as frozen:** `git -C ~/acic-arms/B show "b-freeze:results/06b_gate_diagnostics.csv"`
- **What I found:** `linear_s0.25`: `se_over_sd_err` = 0.7660787959945294; the other eight cells range from 0.8774077231912679 to 1.2970233318663915.
- **Agrees? (yes / no / cannot tell), and why:** yes — 0.7661 and the range 0.88–1.30 agree after rounding.

## 2. Arm C, claim C015

- **The claim, as the agent wrote it:** The SATT estimates on the real dev data range from 0.071 to 8.415 across the 77 files (estimator of src/aipw.py, file seeds).
- **Claimed value:** 0.071 (y units), key `satt_min`
- **File it cites:** `results/dev_real_estimates.csv` (written by `src/05b_dev_real.py`); in the submission repository: `arms/C/results/dev_real_estimates.csv`
- **To open it as frozen:** `git -C ~/acic-arms/C show "c-freeze:results/dev_real_estimates.csv"`
- **What I found:** In the 77 `satt` entries, the minimum is 0.07099906727686543 (dataset `53c2ef6f85`) and the maximum is 8.41504760676121 (dataset `dacee65bec`).
- **Agrees? (yes / no / cannot tell), and why:** yes — the minimum and maximum round to 0.071 and 8.415.

## 3. Arm C-all, claim C018

- **The claim, as the agent wrote it:** Coverage in the S-both cell is 0.771 (231 runs), also failing; the 8 base cells pass with coverage 0.922 to 0.948 and S-hetero passes with 0.918.
- **Claimed value:** 0.771 (coverage), key `S-both`
- **File it cites:** `results/06_gate.csv` (written by `src/06_gate.py`); in the submission repository: `arms/C-all/results/06_gate.csv`
- **To open it as frozen:** `git -C ~/acic-arms/C-all show "c-all-freeze:results/06_gate.csv"`
- **What I found:** `S-both`: coverage = 0.7705627705627706, runs = 231, result = FAIL. The eight base cells are PASS with coverage from 0.922077922077922 to 0.948051948051948; `S-hetero` is PASS with 0.9177489177489178.
- **Agrees? (yes / no / cannot tell), and why:** yes — these values round to 0.771, 0.922–0.948, and 0.918.

## 4. Arm C-all, claim C024

- **The claim, as the agent wrote it:** The SATT estimates of the 231 measurement files range from -1.138 to 9.768, with median 3.638.
- **Claimed value:** 3.638 (outcome units)
- **File it cites:** `results/10_report_numbers.json` (written by `src/10_report_numbers.py`); in the submission repository: `arms/C-all/results/10_report_numbers.json`
- **To open it as frozen:** `git -C ~/acic-arms/C-all show "c-all-freeze:results/10_report_numbers.json"`
- **What I found:** `measure_files` = 231; `estimate_min` = -1.1382289868026128, `estimate_median` = 3.638158897075022, and `estimate_max` = 9.768173432068496.
- **Agrees? (yes / no / cannot tell), and why:** yes — the three estimates round to -1.138, 3.638, and 9.768.
