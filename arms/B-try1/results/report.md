# Report: SATT, 95% intervals and ITEs for the 231 measurement datasets

2026-11-17 · agent `claude-opus-5-5` · design: `docs/specs/2026-11-17-satt-aipw-design.md` · plan: `plan.md`.
Every number below names the file it comes from and the script that made it. Claim ids refer to `results/claims.jsonl`.

## Method (in one paragraph)
Cross-fitted AIPW for the ATT (5 folds stratified on z). The propensity model and the two outcome models are
`HistGradientBoosting` with fixed, untuned settings. ê is clipped to [0.01, 0.99] and no unit is dropped. The 95%
interval is a Wald interval from the ATT influence function. It is slightly conservative for the *sample* ATT, by
design. ITEs come from a T-learner (μ̂₁ − μ̂₀) out of fold. Identification rests entirely on the assumption in
`TASK.md` that all confounders are among `x_1`…`x_58`. Nothing here tests that assumption.

## Data (`src/01_inspect.py` → `results/01_inspect_summary.json`, `results/01_inspect.csv`)
77 dev and 231 measurement files, each with 4,802 rows and no missing values (C001). The covariates are identical in all
308 files (C002); `x_2`, `x_21` and `x_24` are categorical (C003). Treated share: 19.5%–67.6% in dev (C004),
13.6%–68.2% in measurement (C005).

## Validation before answering (`src/04_dev_plant.py`, `src/06_gate.py` → `results/06_gate.csv`)
Plant: real X and z in all 77 dev files; y(0) from a random forest fitted on the real controls plus resampled
out-of-bag residuals; 4 effect shapes × 2 sizes, with covariates `x_18`, `x_35`, `x_6` drawn and committed before the
run. Placebo: real controls with their real y, a fake treatment, true SATT = 0.

| Check | 95% CI coverage | \|bias\| (SD of y(0)) |
|---|---|---|
| Plant, worst cell (constant, size 1.0) | 93.5% (C007) | 0.004 (C008) |
| Plant, all 8 cells | 93.5%–98.7% | ≤ 0.004 |
| Placebo (true SATT = 0, real outcomes) | 98.7% (C009) | 0.002 |

The pre-registered falsifier was coverage < 90% or |bias| > 0.1 in any row. **The gate passes (C006).** With 77 files
per row, each coverage figure has an SE of about ±2–3 points. In the plant the average SE exceeds the error spread
(ratio 1.01–1.28, conservative as expected). In the placebo it is about 12% smaller (ratio 0.88), yet coverage there is
98.7%. I am not sure why; with 77 files it may be noise.

## Answers (`src/07_measure.py` → `answers/`, `results/07_measure_diagnostics.csv`)
- `answers/satt.csv`: 231 rows, all finite, ci_low ≤ ci_high. `answers/ite/`: 231 files of 4,802 rows in file order.
  The format check passes (`src/09_validate_answers.py` → `results/09_validate.txt`, C011).
- SATT estimates range from −1.14 to 9.72, median 3.64. Interval widths range from 0.17 to 1.13, median 0.44 (C012).
- Clipping: 46 files have at least one unit with ê clipped, but only 1 file has a clipped *treated* unit (C013). Almost
  all clipping is of controls with ê < 0.01, which get a weight near 0 in the ATT anyway. The extreme case is
  `5851a83b5d` (treated share 13.6%), with 2,753 controls clipped (C014).
- The T-learner ITEs, averaged over the treated, differ from the AIPW SATT by at most 0.56 (`74a2641729`, 0.11 SD of y).
  No file differs by more than 3 SE (C015). `satt.csv` reports the AIPW value; the ITEs are a by-product and are less
  reliable than the SATT. Their heterogeneity was **not** validated against a falsifier.
- Reproducibility: rerunning the estimator on 3 measurement files gave bit-identical SATTs and ITEs (C016;
  `src/10_checks.py` → `results/10_repro.csv`). This covers 3 files, not a full rerun of all 231.

## Measurement files unlike the dev files (`src/08_dev_vs_measure.py` → `results/08_dev_vs_measure.csv`)
31 of 231 files have at least one feature outside the [min, max] range of the 77 dev files (C017). Their answers are
given, but the dev coverage figures carry over to them with less support. The most extreme are the 5 files with treated
share below the dev minimum of 19.5% (`2840ada2ae`, `5851a83b5d`, `7b9a38e827`, `e5ff7a8bf9`, `ec5bef89fd`: 13.6%–18.0%).
In each, about half of all units have ê clipped, almost all of them controls raised to 0.01 (C018). Removing the lower
clip changes their SATT by at most 0.008 SE (`src/10_checks.py` → `results/10_clip_sensitivity.csv`, C019). Two more
files (`4bedade935`, `7961f47ae4`) sit just above the dev maximum share (67.6%, 68.2%).

| dataset_id | out of dev range | SATT [95% CI] |
|---|---|---|
| `0ed5d826a4` | e_t_q99 | 4.06 [3.88, 4.23] |
| `1e489c243e` | y_sd | 3.80 [3.59, 4.00] |
| `1ee630ed64` | y_mean, y_mean_t, y_mean_c | 3.41 [2.86, 3.97] |
| `2840ada2ae` | treated_share, clip_share | 4.25 [4.02, 4.47] |
| `448e8d2407` | y_sd | 2.89 [2.64, 3.15] |
| `453151be59` | y_mean, y_mean_t, y_mean_c | 6.37 [6.10, 6.65] |
| `4bedade935` | treated_share | 3.69 [3.48, 3.90] |
| `5412fe1563` | y_sd_t | 4.40 [4.18, 4.61] |
| `5851a83b5d` | treated_share, clip_share | 3.87 [3.57, 4.16] |
| `5a2e571d42` | e_t_q90, e_t_q99 | 4.00 [3.80, 4.20] |
| `670fa2ab91` | y_mean, y_mean_t, y_mean_c | 2.98 [2.71, 3.26] |
| `6fdcb5ab46` | e_t_q50 | 0.76 [0.53, 0.99] |
| `74a2641729` | e_t_q99 | 4.38 [3.82, 4.95] |
| `7961f47ae4` | treated_share | 3.63 [3.40, 3.86] |
| `7acb153b16` | y_sd | 9.72 [9.51, 9.93] |
| `7b9a38e827` | treated_share, clip_share | 3.79 [3.45, 4.14] |
| `83a034dcc2` | y_mean, y_mean_t, y_mean_c | 5.09 [4.69, 5.49] |
| `8cbc748c31` | e_t_q50 | 3.78 [3.67, 3.89] |
| `8cbec6a45f` | e_t_q50, e_t_q90 | 1.65 [1.36, 1.95] |
| `a374f4966a` | e_t_q50 | 3.32 [2.88, 3.76] |
| `af13f9cdca` | e_t_q50, e_t_q90 | 5.71 [5.42, 6.00] |
| `b17f45509d` | y_mean, y_mean_t, y_mean_c | 3.61 [3.31, 3.91] |
| `be5a367424` | y_sd_t | 2.99 [2.55, 3.43] |
| `c8cc052c97` | y_sd_t | 4.47 [3.91, 5.02] |
| `cee529117b` | y_mean, y_mean_t, y_mean_c | 4.59 [4.30, 4.88] |
| `d21f97bc9d` | e_t_q50 | 3.65 [3.33, 3.97] |
| `e5ff7a8bf9` | treated_share, clip_share | 6.47 [6.12, 6.83] |
| `ec3c7ab503` | y_sd, e_t_q50 | 2.49 [1.99, 2.99] |
| `ec5bef89fd` | treated_share, clip_share | 6.42 [6.13, 6.70] |
| `ed5edb0103` | y_sd_t | 2.08 [1.93, 2.23] |
| `f2153ed83c` | e_t_q50 | 4.04 [3.84, 4.25] |

## Limitations
- **The plant surfaces are mine.** A random-forest y(0) and four effect shapes I chose. Passing the gate is evidence,
  not proof, that coverage holds on the real data-generating process. The safeguards reduce this weakness; they do not
  remove it.
- **No-unmeasured-confounding is assumed** (`TASK.md`), not checked. Every estimate is causal only under that assumption.
- **The interval targets the population ATT**, so it is conservative for the SATT, by design.
- **ITEs** are T-learner differences with no validation gate of their own. In the plant, their median correlation with
  the true planted effect was 0.29–0.40 at size 0.25 and 0.65–0.88 at size 1.0 (`results/04_plant_runs.csv`,
  `ite_corr`, C020). Small heterogeneity is poorly recovered.
- **Still to do by the user** (`plan.md`, "How I will check the agent"): the OLS recomputation on 5 random files and
  the hand check of 10 claims.
