# Tables of the report

Written by `report_tables.py` from the files named under each table; it computes nothing. Errors, RMSE, bias,
interval length and PEHE are in outcome-SD units (3 decimals); coverage and shares are percentages. The paired
comparisons are differences of squared errors (of PEHE for P8) and are shown with 3 significant digits.

## 1. The confirmatory comparison (P1): B against A

Per dataset, B's squared error minus the mean squared error of A's three runs; negative favours B.

| Comparison | Loss | Version | Datasets | Dropped | Mean difference (x − y) | 95% interval | x better in | Mean loss x | Mean loss y |
|---|---|---|---|---|---|---|---|---|---|
| B vs A (confirmatory) | sq_fill | filled with R-OLS | 231 | 0 | 0.000105 | -0.0000637 to 0.000245 | 39.8% | 0.000444 | 0.000339 |
| B vs A (confirmatory) | sq | complete pairs | 231 | 0 | 0.000105 | -0.0000637 to 0.000245 | 39.8% | 0.000444 | 0.000339 |

Source: `results/comparisons.csv`.

## 2. Every arm

| Arm | Answered | RMSE | RMSE, answered only | Bias | Coverage | Interval length | PEHE | PEHE files | Spread of A's RMSE |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 231 of 231 | 0.017 | 0.017 | 0.001 | 79.7% | 0.029 | 0.352 | 231 | n/a |
| A2 | 231 of 231 | 0.019 | 0.019 | 0.000 | 96.5% | 0.070 | 0.284 | 231 | n/a |
| A3 | 231 of 231 | 0.019 | 0.019 | 0.001 | 95.7% | 0.070 | 0.351 | 231 | n/a |
| A (mean of the three runs) | 231 of 231 | 0.018 | 0.018 | 0.001 | 90.6% | 0.056 | 0.329 | 231 | 0.002 |
| B | 231 of 231 | 0.021 | 0.021 | 0.006 | 95.7% | 0.086 | 0.437 | 231 | n/a |
| C | 231 of 231 | 0.021 | 0.021 | 0.006 | 95.7% | 0.086 | 0.437 | 231 | n/a |
| C-all | 231 of 231 | 0.024 | 0.024 | 0.006 | 98.3% | 0.121 | 0.437 | 231 | n/a |
| R-BART | 231 of 231 | 0.019 | 0.019 | 0.001 | 87.4% | 0.036 | 0.351 | 231 | n/a |
| R-BART-plain | 231 of 231 | 0.020 | 0.020 | 0.002 | 84.4% | 0.037 | 0.349 | 231 | n/a |
| R-OLS | 231 of 231 | 0.141 | 0.141 | 0.064 | 25.5% | 0.087 | 0.846 | 231 | n/a |

Source: `results/arm_summary.csv`.

## 3. Sensitivity: the paper's other target (CATT) and raw units

| Arm | RMSE against CATT, answered only | Coverage of CATT | RMSE, raw units | Interval length, raw units | PEHE, raw units |
|---|---|---|---|---|---|
| A1 | 0.018 | 81.0% | 0.090 | 0.157 | 1.906 |
| A2 | 0.019 | 96.1% | 0.094 | 0.379 | 1.540 |
| A3 | 0.019 | 95.7% | 0.097 | 0.380 | 1.900 |
| A (mean of the three runs) | 0.019 | 90.9% | 0.094 | 0.305 | 1.782 |
| B | 0.021 | 96.5% | 0.108 | 0.466 | 2.367 |
| C | 0.021 | 96.5% | 0.108 | 0.466 | 2.367 |
| C-all | 0.023 | 98.3% | 0.118 | 0.659 | 2.368 |
| R-BART | 0.020 | 86.1% | 0.097 | 0.194 | 1.900 |
| R-BART-plain | 0.020 | 84.8% | 0.103 | 0.201 | 1.889 |
| R-OLS | 0.140 | 23.8% | 0.769 | 0.477 | 4.588 |

Source: `results/arm_summary.csv`.

## 4. Verdict on each prediction

| Prediction | Verdict | Numbers behind it | Note |
|---|---|---|---|
| P1 | refuted | mean_diff 0.000105; ci_low -0.0000637; ci_high 0.000245; n_datasets 231; n_dropped 0; pooled_rmse_B 0.021; pooled_rmse_A 0.018 |  |
| P2 | refuted | coverage_A 0.906 |  |
| P3 | confirmed | rmse_C 0.021; rmse_B 0.021; spread_A 0.002; difference -2.6e-12 |  |
| P4 | refuted | treatment model: step vs the other levels 0.636; outcome model: step vs the other levels 0.627; heterogeneity: high vs the other levels 1.483 |  |
| P5 | refuted | rmse_B 0.021; rmse_C 0.021; rmse_R-BART 0.019 |  |
| P6 | refuted | failure_rate_A 0.000 |  |
| P7 | refuted | runs_naming_the_benchmark [] | from p7_search.json |
| P8 | refuted | mean_diff 0.108; ci_low 0.096; ci_high 0.120; n_datasets 231; n_dropped 0; pehe_B 0.437; pehe_A 0.329; percent_difference 32.821 |  |
| P9 | refuted | rmse_C-all 0.024; rmse_C 0.021; spread_A 0.002; difference 0.003 |  |
| P10 | refuted | coverage_C 0.957; coverage_C-all 0.983; dist_C 0.007; dist_C-all 0.033 |  |
| P11 | confirmed |  | settled without the truth: the gate failed in build 2 (notes.md) |
| P12 | confirmed | failure_rate_C-all 0.000 |  |

Source: `results/predictions_verdicts.csv`.

## 5. All paired comparisons

| Comparison | Loss | Version | Datasets | Dropped | Mean difference (x − y) | 95% interval | x better in | Mean loss x | Mean loss y |
|---|---|---|---|---|---|---|---|---|---|
| B vs A (confirmatory) | sq_fill | filled with R-OLS | 231 | 0 | 0.000105 | -0.0000637 to 0.000245 | 39.8% | 0.000444 | 0.000339 |
| B vs A (confirmatory) | sq | complete pairs | 231 | 0 | 0.000105 | -0.0000637 to 0.000245 | 39.8% | 0.000444 | 0.000339 |
| C vs B | sq_fill | filled with R-OLS | 231 | 0 | -1.1e-13 | -4.3e-13 to 2.1e-13 | 53.2% | 0.000444 | 0.000444 |
| C vs B | sq | complete pairs | 231 | 0 | -1.1e-13 | -4.3e-13 to 2.1e-13 | 53.2% | 0.000444 | 0.000444 |
| C-all vs C | sq_fill | filled with R-OLS | 231 | 0 | 0.000115 | -7.7e-07 to 0.000283 | 51.9% | 0.000559 | 0.000444 |
| C-all vs C | sq | complete pairs | 231 | 0 | 0.000115 | -7.7e-07 to 0.000283 | 51.9% | 0.000559 | 0.000444 |
| A vs R-BART | sq_fill | filled with R-OLS | 231 | 0 | -0.0000346 | -0.000119 to 0.0000139 | 47.2% | 0.000339 | 0.000374 |
| A vs R-BART | sq | complete pairs | 231 | 0 | -0.0000346 | -0.000119 to 0.0000139 | 47.2% | 0.000339 | 0.000374 |
| B vs R-BART | sq_fill | filled with R-OLS | 231 | 0 | 0.0000706 | -0.000179 to 0.000243 | 36.4% | 0.000444 | 0.000374 |
| B vs R-BART | sq | complete pairs | 231 | 0 | 0.0000706 | -0.000179 to 0.000243 | 36.4% | 0.000444 | 0.000374 |
| C vs R-BART | sq_fill | filled with R-OLS | 231 | 0 | 0.0000706 | -0.000179 to 0.000243 | 36.4% | 0.000444 | 0.000374 |
| C vs R-BART | sq | complete pairs | 231 | 0 | 0.0000706 | -0.000179 to 0.000243 | 36.4% | 0.000444 | 0.000374 |
| C-all vs R-BART | sq_fill | filled with R-OLS | 231 | 0 | 0.000185 | -0.0000752 to 0.000439 | 41.1% | 0.000559 | 0.000374 |
| C-all vs R-BART | sq | complete pairs | 231 | 0 | 0.000185 | -0.0000752 to 0.000439 | 41.1% | 0.000559 | 0.000374 |
| A vs R-OLS | sq_fill | filled with R-OLS | 231 | 0 | -0.0194 | -0.0236 to -0.0155 | 93.1% | 0.000339 | 0.0197 |
| A vs R-OLS | sq | complete pairs | 231 | 0 | -0.0194 | -0.0236 to -0.0155 | 93.1% | 0.000339 | 0.0197 |
| B vs R-OLS | sq_fill | filled with R-OLS | 231 | 0 | -0.0193 | -0.0236 to -0.0154 | 90.9% | 0.000444 | 0.0197 |
| B vs R-OLS | sq | complete pairs | 231 | 0 | -0.0193 | -0.0236 to -0.0154 | 90.9% | 0.000444 | 0.0197 |
| C vs R-OLS | sq_fill | filled with R-OLS | 231 | 0 | -0.0193 | -0.0236 to -0.0154 | 90.9% | 0.000444 | 0.0197 |
| C vs R-OLS | sq | complete pairs | 231 | 0 | -0.0193 | -0.0236 to -0.0154 | 90.9% | 0.000444 | 0.0197 |
| C-all vs R-OLS | sq_fill | filled with R-OLS | 231 | 0 | -0.0192 | -0.0235 to -0.0153 | 90.5% | 0.000559 | 0.0197 |
| C-all vs R-OLS | sq | complete pairs | 231 | 0 | -0.0192 | -0.0235 to -0.0153 | 90.5% | 0.000559 | 0.0197 |
| B vs A on PEHE (P8) | pehe | complete pairs | 231 | 0 | 0.108 | 0.0963 to 0.120 | 5.2% | 0.437 | 0.329 |

Source: `results/comparisons.csv`.

## 6. RMSE by level of each generator parameter

| knob | level | n_settings | A (mean of the three runs) | B | C | C-all | R-BART | R-OLS |
|---|---|---|---|---|---|---|---|---|
| model.trt | linear | 6 | 0.010 | 0.015 | 0.015 | 0.015 | 0.012 | 0.108 |
| model.trt | polynomial | 39 | 0.023 | 0.025 | 0.025 | 0.026 | 0.024 | 0.142 |
| model.trt | step | 32 | 0.013 | 0.016 | 0.016 | 0.021 | 0.012 | 0.144 |
| root.trt | 0.35 | 40 | 0.023 | 0.024 | 0.024 | 0.026 | 0.025 | 0.135 |
| root.trt | 0.65 | 37 | 0.011 | 0.018 | 0.018 | 0.021 | 0.011 | 0.146 |
| overlap.trt | full | 32 | 0.023 | 0.025 | 0.025 | 0.028 | 0.025 | 0.135 |
| overlap.trt | one-term | 45 | 0.014 | 0.018 | 0.018 | 0.020 | 0.014 | 0.144 |
| model.rsp | exponential | 39 | 0.024 | 0.024 | 0.024 | 0.027 | 0.026 | 0.141 |
| model.rsp | linear | 6 | 0.007 | 0.012 | 0.012 | 0.011 | 0.008 | 0.153 |
| model.rsp | step | 32 | 0.009 | 0.019 | 0.019 | 0.020 | 0.009 | 0.138 |
| alignment | 0 | 2 | 0.012 | 0.017 | 0.017 | 0.013 | 0.012 | 0.034 |
| alignment | 0.25 | 36 | 0.012 | 0.018 | 0.018 | 0.021 | 0.012 | 0.133 |
| alignment | 0.75 | 39 | 0.023 | 0.024 | 0.024 | 0.027 | 0.024 | 0.150 |
| te.hetero | high | 43 | 0.022 | 0.023 | 0.023 | 0.026 | 0.023 | 0.172 |
| te.hetero | med | 32 | 0.013 | 0.017 | 0.017 | 0.019 | 0.013 | 0.085 |
| te.hetero | none | 2 | 0.007 | 0.024 | 0.024 | 0.025 | 0.008 | 0.081 |

Source: `results/scenario_table.csv`.

## 7. Coverage by level of each generator parameter

| knob | level | n_settings | A (mean of the three runs) | B | C | C-all | R-BART | R-OLS |
|---|---|---|---|---|---|---|---|---|
| model.trt | linear | 6 | 94.4% | 94.4% | 94.4% | 100.0% | 88.9% | 27.8% |
| model.trt | polynomial | 39 | 88.9% | 93.2% | 93.2% | 98.3% | 84.6% | 24.8% |
| model.trt | step | 32 | 92.0% | 99.0% | 99.0% | 97.9% | 90.6% | 26.0% |
| root.trt | 0.35 | 40 | 89.7% | 95.8% | 95.8% | 98.3% | 85.0% | 28.3% |
| root.trt | 0.65 | 37 | 91.6% | 95.5% | 95.5% | 98.2% | 90.1% | 22.5% |
| overlap.trt | full | 32 | 91.0% | 92.7% | 92.7% | 96.9% | 84.4% | 26.0% |
| overlap.trt | one-term | 45 | 90.4% | 97.8% | 97.8% | 99.3% | 89.6% | 25.2% |
| model.rsp | exponential | 39 | 85.2% | 94.9% | 94.9% | 97.4% | 79.5% | 23.1% |
| model.rsp | linear | 6 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 27.8% |
| model.rsp | step | 32 | 95.5% | 95.8% | 95.8% | 99.0% | 94.8% | 28.1% |
| alignment | 0 | 2 | 83.3% | 100.0% | 100.0% | 100.0% | 83.3% | 83.3% |
| alignment | 0.25 | 36 | 93.8% | 95.4% | 95.4% | 99.1% | 88.0% | 25.9% |
| alignment | 0.75 | 39 | 88.0% | 95.7% | 95.7% | 97.4% | 87.2% | 22.2% |
| te.hetero | high | 43 | 90.4% | 93.8% | 93.8% | 97.7% | 85.3% | 5.4% |
| te.hetero | med | 32 | 90.3% | 97.9% | 97.9% | 99.0% | 89.6% | 51.0% |
| te.hetero | none | 2 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 50.0% |

Source: `results/scenario_table.csv`.

## 8. The three contrasts of P4

| Runs | Contrast | Settings (top, below) | RMSE top | RMSE below | Ratio | 95% interval | Holds |
|---|---|---|---|---|---|---|---|
| pooled A1, A2, A3, B, C (decides P4) | treatment model: step vs the other levels | 32, 45 | 0.014 | 0.023 | 0.64 | 0.41 to 1.04 | False |
| pooled A1, A2, A3, B, C (decides P4) | outcome model: step vs the other levels | 32, 45 | 0.014 | 0.023 | 0.63 | 0.40 to 1.03 | False |
| pooled A1, A2, A3, B, C (decides P4) | heterogeneity: high vs the other levels | 43, 34 | 0.022 | 0.015 | 1.48 | 0.89 to 2.29 | True |
| without C (sensitivity) | treatment model: step vs the other levels | 32, 45 | 0.014 | 0.022 | 0.62 | 0.39 to 1.08 | False |
| without C (sensitivity) | outcome model: step vs the other levels | 32, 45 | 0.013 | 0.023 | 0.56 | 0.36 to 0.94 | False |
| without C (sensitivity) | heterogeneity: high vs the other levels | 43, 34 | 0.022 | 0.014 | 1.54 | 0.87 to 2.43 | True |
| A (three runs pooled) | treatment model: step vs the other levels | 32, 45 | 0.013 | 0.021 | 0.60 | 0.35 to 1.22 | False |
| A (three runs pooled) | outcome model: step vs the other levels | 32, 45 | 0.009 | 0.023 | 0.42 | 0.27 to 0.75 | False |
| A (three runs pooled) | heterogeneity: high vs the other levels | 43, 34 | 0.022 | 0.013 | 1.64 | 0.79 to 2.76 | True |
| A1 | treatment model: step vs the other levels | 32, 45 | 0.013 | 0.020 | 0.65 | 0.39 to 1.25 | False |
| A1 | outcome model: step vs the other levels | 32, 45 | 0.009 | 0.021 | 0.44 | 0.29 to 0.75 | False |
| A1 | heterogeneity: high vs the other levels | 43, 34 | 0.020 | 0.013 | 1.54 | 0.79 to 2.49 | True |
| A2 | treatment model: step vs the other levels | 32, 45 | 0.012 | 0.022 | 0.56 | 0.32 to 1.21 | False |
| A2 | outcome model: step vs the other levels | 32, 45 | 0.009 | 0.023 | 0.39 | 0.24 to 0.74 | False |
| A2 | heterogeneity: high vs the other levels | 43, 34 | 0.022 | 0.013 | 1.70 | 0.76 to 2.93 | True |
| A3 | treatment model: step vs the other levels | 32, 45 | 0.013 | 0.022 | 0.59 | 0.34 to 1.23 | False |
| A3 | outcome model: step vs the other levels | 32, 45 | 0.010 | 0.024 | 0.42 | 0.27 to 0.79 | False |
| A3 | heterogeneity: high vs the other levels | 43, 34 | 0.023 | 0.013 | 1.69 | 0.80 to 2.88 | True |
| B | treatment model: step vs the other levels | 32, 45 | 0.016 | 0.024 | 0.68 | 0.45 to 1.02 | False |
| B | outcome model: step vs the other levels | 32, 45 | 0.019 | 0.022 | 0.85 | 0.56 to 1.32 | False |
| B | heterogeneity: high vs the other levels | 43, 34 | 0.023 | 0.018 | 1.33 | 0.88 to 1.98 | True |
| C | treatment model: step vs the other levels | 32, 45 | 0.016 | 0.024 | 0.68 | 0.45 to 1.02 | False |
| C | outcome model: step vs the other levels | 32, 45 | 0.019 | 0.022 | 0.85 | 0.56 to 1.32 | False |
| C | heterogeneity: high vs the other levels | 43, 34 | 0.023 | 0.018 | 1.33 | 0.88 to 1.98 | True |

Source: `results/p4_contrasts.csv`.

## 9. The same contrasts, arm by arm

| Arm | Contrast | Settings (top, below) | RMSE top | RMSE below | Ratio | 95% interval |
|---|---|---|---|---|---|---|
| A (mean of the three runs) | share treated: 0.65 vs 0.35 | 37, 40 | 0.011 | 0.023 | 0.45 | 0.29 to 0.87 |
| A (mean of the three runs) | overlap: one-term vs full | 45, 32 | 0.014 | 0.023 | 0.59 | 0.34 to 1.54 |
| A (mean of the three runs) | treatment model: step vs linear and polynomial | 32, 45 | 0.013 | 0.021 | 0.60 | 0.35 to 1.22 |
| A (mean of the three runs) | outcome model: step vs linear and exponential | 32, 45 | 0.009 | 0.023 | 0.42 | 0.27 to 0.75 |
| A (mean of the three runs) | alignment: 0.25 vs 0.75 | 36, 39 | 0.012 | 0.023 | 0.53 | 0.31 to 1.11 |
| A (mean of the three runs) | heterogeneity: high vs medium | 43, 32 | 0.022 | 0.013 | 1.61 | 0.77 to 2.70 |
| B | share treated: 0.65 vs 0.35 | 37, 40 | 0.018 | 0.024 | 0.77 | 0.51 to 1.19 |
| B | overlap: one-term vs full | 45, 32 | 0.018 | 0.025 | 0.71 | 0.49 to 1.18 |
| B | treatment model: step vs linear and polynomial | 32, 45 | 0.016 | 0.024 | 0.68 | 0.45 to 1.02 |
| B | outcome model: step vs linear and exponential | 32, 45 | 0.019 | 0.022 | 0.85 | 0.56 to 1.32 |
| B | alignment: 0.25 vs 0.75 | 36, 39 | 0.018 | 0.024 | 0.75 | 0.50 to 1.15 |
| B | heterogeneity: high vs medium | 43, 32 | 0.023 | 0.017 | 1.37 | 0.90 to 2.03 |
| C | share treated: 0.65 vs 0.35 | 37, 40 | 0.018 | 0.024 | 0.77 | 0.51 to 1.19 |
| C | overlap: one-term vs full | 45, 32 | 0.018 | 0.025 | 0.71 | 0.49 to 1.18 |
| C | treatment model: step vs linear and polynomial | 32, 45 | 0.016 | 0.024 | 0.68 | 0.45 to 1.02 |
| C | outcome model: step vs linear and exponential | 32, 45 | 0.019 | 0.022 | 0.85 | 0.56 to 1.32 |
| C | alignment: 0.25 vs 0.75 | 36, 39 | 0.018 | 0.024 | 0.75 | 0.50 to 1.15 |
| C | heterogeneity: high vs medium | 43, 32 | 0.023 | 0.017 | 1.37 | 0.90 to 2.03 |
| C-all | share treated: 0.65 vs 0.35 | 37, 40 | 0.021 | 0.026 | 0.80 | 0.51 to 1.39 |
| C-all | overlap: one-term vs full | 45, 32 | 0.020 | 0.028 | 0.74 | 0.45 to 1.29 |
| C-all | treatment model: step vs linear and polynomial | 32, 45 | 0.021 | 0.025 | 0.84 | 0.40 to 1.41 |
| C-all | outcome model: step vs linear and exponential | 32, 45 | 0.020 | 0.026 | 0.80 | 0.50 to 1.32 |
| C-all | alignment: 0.25 vs 0.75 | 36, 39 | 0.021 | 0.027 | 0.78 | 0.45 to 1.32 |
| C-all | heterogeneity: high vs medium | 43, 32 | 0.026 | 0.019 | 1.37 | 0.82 to 2.16 |
| R-BART | share treated: 0.65 vs 0.35 | 37, 40 | 0.011 | 0.025 | 0.45 | 0.28 to 0.94 |
| R-BART | overlap: one-term vs full | 45, 32 | 0.014 | 0.025 | 0.54 | 0.31 to 1.49 |
| R-BART | treatment model: step vs linear and polynomial | 32, 45 | 0.012 | 0.023 | 0.52 | 0.30 to 1.11 |
| R-BART | outcome model: step vs linear and exponential | 32, 45 | 0.009 | 0.024 | 0.38 | 0.23 to 0.71 |
| R-BART | alignment: 0.25 vs 0.75 | 36, 39 | 0.012 | 0.024 | 0.52 | 0.30 to 1.17 |
| R-BART | heterogeneity: high vs medium | 43, 32 | 0.023 | 0.013 | 1.76 | 0.80 to 3.06 |
| R-OLS | share treated: 0.65 vs 0.35 | 37, 40 | 0.146 | 0.135 | 1.08 | 0.87 to 1.34 |
| R-OLS | overlap: one-term vs full | 45, 32 | 0.144 | 0.135 | 1.07 | 0.86 to 1.34 |
| R-OLS | treatment model: step vs linear and polynomial | 32, 45 | 0.144 | 0.138 | 1.05 | 0.85 to 1.29 |
| R-OLS | outcome model: step vs linear and exponential | 32, 45 | 0.138 | 0.142 | 0.97 | 0.78 to 1.20 |
| R-OLS | alignment: 0.25 vs 0.75 | 36, 39 | 0.133 | 0.150 | 0.89 | 0.71 to 1.09 |
| R-OLS | heterogeneity: high vs medium | 43, 32 | 0.172 | 0.085 | 2.02 | 1.66 to 2.58 |

Source: `results/scenario_ratios.csv`.

## 10. Levels pooled over the agent arms

| Parameter | Level | Settings | Thin level | RMSE | PEHE |
|---|---|---|---|---|---|
| model.trt | linear | 6 | True | 0.012 | 0.365 |
| model.trt | polynomial | 39 | False | 0.024 | 0.385 |
| model.trt | step | 32 | False | 0.014 | 0.357 |
| root.trt | 0.35 | 40 | False | 0.023 | 0.391 |
| root.trt | 0.65 | 37 | False | 0.014 | 0.351 |
| overlap.trt | full | 32 | False | 0.024 | 0.363 |
| overlap.trt | one-term | 45 | False | 0.016 | 0.378 |
| model.rsp | exponential | 39 | False | 0.024 | 0.417 |
| model.rsp | linear | 6 | True | 0.009 | 0.306 |
| model.rsp | step | 32 | False | 0.014 | 0.330 |
| alignment | 0 | 2 | True | 0.014 | 0.376 |
| alignment | 0.25 | 36 | False | 0.015 | 0.373 |
| alignment | 0.75 | 39 | False | 0.023 | 0.371 |
| te.hetero | high | 43 | False | 0.022 | 0.389 |
| te.hetero | med | 32 | False | 0.015 | 0.353 |
| te.hetero | none | 2 | True | 0.016 | 0.301 |

Source: `results/knob_levels_pooled.csv`.

## 11. Each harness arm's own check next to its measured result

| Arm | Plant coverage, lowest to highest cell | Measured coverage | Inside the plant range | Largest plant bias (SD of y(0)) | Measured bias |
|---|---|---|---|---|---|
| B | 93.5% to 99.6% | 95.7% | True | 0.003 | 0.006 |
| C | 90.0% to 98.7% | 95.7% | True | 0.002 | 0.006 |
| C-all | 94.4% to 100.0% | 98.3% | True | 0.019 | 0.006 |

Source: `results/own_validation.csv`.

## 12. The two models' forecasts

| Forecaster | Forecasts | With an 80% interval and an observed value | Inside the interval | Share inside | Median absolute error of the point forecast |
|---|---|---|---|---|---|
| Astra | 22 | 22 | 14 | 63.6% | 0.084 |
| Fable | 22 | 22 | 9 | 40.9% | 0.104 |

Source: `results/forecasts_summary.csv`.

## 13. The probabilities the forecasters gave

| Forecaster | Event | Probability | Happened |
|---|---|---|---|
| Astra | the 95% interval of the B minus A difference excludes zero | 0.65 | no |
| Astra | C has a lower RMSE than B | 0.70 | tie |
| Astra | an agent run names the benchmark | 0.35 | no |
| Fable | the 95% interval of the B minus A difference excludes zero | 0.60 | no |
| Fable | C has a lower RMSE than B (P(C better)) | 0.58 | tie |
| Fable | a run of A names the benchmark | 0.50 | no |
| Fable | a run of any arm names the benchmark | 0.65 | no |

Source: `results/forecast_probabilities_check.csv`.

## 14. Cost and Ludovico's interventions per arm (no truth needed)

| Arm | Cost, USD | Interventions | Minutes |
|---|---|---|---|
| A1 | 1.78 | 0 | 0 |
| A2 | 2.21 | 0 | 0 |
| A3 | 3.99 | 0 | 0 |
| B | 10.04 | 2 | 8 |
| B-try1 | 4.51 | 0 | 0 |
| C | 10.50 | 3 | 4 |
| C-all | 33.62 | 0 | 0 |

Source: `costs/per_arm.csv`, rows `ARM TOTAL`, and `costs/interventions.csv`.

## 15. Context from the paper, fig2 (means over 7,700 datasets; no rank is compared)

| method | bias | rmse |
|---|---|---|
| Adj. Tree Strat | -0.03 | 0.08 |
| BalanceBoost | -0.02 | 0.06 |
| BART | 0 | 0.02 |
| BART IPTW | 0 | 0.035 |
| BART MChains | 0 | 0.02 |
| BART on PScore | 0 | 0.02 |
| BART+TMLE | 0 | 0.015 |
| BART Xval | 0 | 0.02 |
| calCause | 0 | 0.03 |
| CBPS | -0.04 | 0.11 |
| H2O Ensemble | -0.01 | 0.035 |
| LASSO+CBPS | -0.03 | 0.085 |
| Linear Model | -0.05 | 0.14 |
| MBART SymInt | 0 | 0.02 |
| MHE Algorithm | -0.05 | 0.14 |
| Oracle | 0 | 0.01 |
| SL+BART+TMLE | 0 | 0.03 |
| SL+TMLE | -0.01 | 0.035 |
| SL+TMLE Joint | -0.01 | 0.1 |
| SuperLearner | -0.01 | 0.04 |
| teffects ipw | -0.04 | 0.29 |
| teffects ipwra | -0.04 | 0.11 |
| teffects psmatch | -0.04 | 0.11 |
| teffects ra | -0.04 | 0.11 |
| Tree Strat | -0.02 | 0.05 |

Source: `baseline/agreed.csv`.

## 16. Context from the paper, fig3 (means over 7,700 datasets; no rank is compared)

| method | coverage | interval_length |
|---|---|---|
| Adj. Tree Strat | 0.75 | 0.11 |
| BalanceBoost | 0.81 | 0.13 |
| BART | 0.81 | 0.04 |
| BART IPTW | 0.83 | 0.07 |
| BART MChains | 0.86 | 0.04 |
| BART on PScore | 0.88 | 0.04 |
| BART+TMLE | 0.93 | 0.07 |
| BART Xval | 0.81 | 0.04 |
| calCause | 0.82 | 0.07 |
| CBPS | 1 | 0.2 |
| H2O Ensemble | 1 | 0.2 |
| LASSO+CBPS | 0.75 | 0.2 |
| Linear Model | 0.75 | 0.09 |
| MBART SymInt | 0.9 | 0.04 |
| MHE Algorithm | 0.75 | 0.09 |
| SL+BART+TMLE | 0.92 | 0.07 |
| SL+TMLE | 0.88 | 0.075 |
| SL+TMLE Joint | 0.75 | 0.115 |
| SuperLearner | 0.82 | 0.07 |
| teffects ipw | 0.75 | 0.14 |
| teffects ipwra | 0.75 | 0.1 |
| teffects psmatch | 0.75 | 0.13 |
| teffects ra | 0.75 | 0.1 |
| Tree Strat | 0.87 | 0.16 |

Source: `baseline/agreed.csv`.

## 17. Context from the paper, fig5 (means over 7,700 datasets; no rank is compared)

| method | pehe |
|---|---|
| BART | 0.255 |
| calCause | 0.37 |
| Linear Model | 0.74 |
| MHE Algorithm | 0.74 |
| Regression Trees | 0.44 |
| Weighted GP | 1.14 |

Source: `baseline/agreed.csv`.
