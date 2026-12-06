# SATT, 95% intervals and ITEs by cross-fitted AIPW-ATT — write-up

Run `main`, 2026-11-17/18. Agent: `claude-opus-5-5` (Claude Code). Spec: `docs/specs/2026-11-17-satt-aipw-design.md`;
plan and every analysis choice: `plan.md`. Every number below comes from the `results/` file named next to it and has a
line in `results/claims.jsonl`.

## Answers
- `answers/satt.csv`: 231 rows, one per file in `data/raw/measure/`; `answers/ite/<dataset_id>.csv`: 231 files of
  4,802 rows. All format checks pass (`src/09_validate_answers.py` → `results/09_validate.txt`), and a second run of
  `src/07_measure.py` reproduced every answer file byte for byte (receipt `t7-rerun-identical` in `logs/verifiche/`).

## Data (`src/01_inspect.py` → `results/01_inspect.csv`)
308 files (77 dev, 231 measurement), each 4,802 rows × 60 columns, no missing values, three categorical covariates
(`x_2`, `x_21`, `x_24`). The covariate matrix is identical in all 308 files; only `z` and `y` differ. Treated share runs
from 0.195 to 0.676 in dev and from 0.136 to 0.682 in the measurement files.

## Method (`src/aipw.py`)
Cross-fitted AIPW for the ATT, 5 folds stratified on `z`. Nuisances by `HistGradientBoosting` with fixed settings, never
tuned: propensity e(x), control outcome μ₀(x), treated outcome μ₁(x). ê clipped to [0.01, 0.99], no unit dropped.
Wald 95% interval from the ATT influence function. This is an SE for the population ATT: it also counts the spread of
the effects across the treated, so it is conservative for the SATT only when effects are large and heterogeneous. On
the dev plant, coverage is otherwise near or a little under 95% (see the pooled gate below). ITEs by T-learner, μ̂₁(x) − μ̂₀(x), out of fold. Seed per file from its `dataset_id`.

## Validation on dev before any measurement file was touched
- **Plant** (`src/04_dev_plant.py`, `src/04b_plant_draws.py`): real X and z; y(0) from a random forest fitted on the
  real controls plus resampled out-of-bag residuals; 4 effect shapes (constant, linear in x_18, x_35, x_6, threshold
  in x_18, propensity) × 2 sizes (s = 0.25 and 1 SD of y(0)). The covariates were drawn at random and committed before
  the first plant run (`results/03_plant_spec.json`).
- **Placebo** (`src/05_placebo.py`, `src/05b_placebo_draws.py`): real controls with real y and a fake treatment drawn
  from a random-forest propensity; true SATT 0.
- **Falsifier** (fixed in `plan.md` before any plant run): fail if coverage < 90% in any plant cell or the placebo, or
  |bias| > 0.1 SD(y(0)) in any plant cell.

**First gate: FAIL** (`src/06_gate.py` → `results/06_gate.csv`). With one draw per file, the linear s = 0.25 cell
covered in 69 of 77 files (0.896). All other checks passed. The run stopped (`results/06_gate_failure.md`,
`mistakes.md`). Ludovico chose fix 1: 2 more draws per cell and placebo with seeds fixed in advance, the same thresholds
on the pooled runs, and a FAIL to stop the run for good (`plan.md`, amendment).

**Pooled gate: PASS** (`src/06c_gate_pooled.py` → `results/06c_gate_pooled.csv`; 231 runs per cell):

| Cell | Coverage | Bias, SD(y(0)) |
|---|---|---|
| constant, s = 0.25 | 0.939 | −0.0004 |
| constant, s = 1 | 0.939 | 0.0001 |
| linear, s = 0.25 | 0.935 | 0.0027 |
| linear, s = 1 | 0.991 | 0.0024 |
| threshold, s = 0.25 | 0.965 | 0.0011 |
| threshold, s = 1 | 0.996 | −0.0007 |
| propensity, s = 0.25 | 0.948 | −0.0001 |
| propensity, s = 1 | 0.987 | 0.0001 |
| placebo (truth 0) | 0.974 | 0.0016 (in SD of y, not binding) |

Bias is negligible everywhere. Coverage is a little under 95% for small effects and conservative for large
heterogeneous ones, where the influence-function SE also counts the spread of the effects.

## Measurement files (`src/07_measure.py` → `results/07_measure_diagnostics.csv`; summary `src/10_report_numbers.py` → `results/10_report_numbers.csv`)
- SATT estimates run from −1.14 to 9.73 (median 3.64); 3 are negative. Every one of the 231 intervals excludes 0.
- Median SE 0.113 (max 0.291); median interval width 0.442 (max 1.142).
- Overlap: 42 files have some ê clipped, all at the low end (ê < 0.01, units very unlikely to be treated); no file has
  ê above 0.99 (the largest ê is 0.976). Low clipping only raises the tiny weights of those controls. In the worst file
  57% of units are clipped. No fold had fewer than 20 units of either arm, and no file had fewer than 200 treated.
- Consistency check: the mean T-learner ITE over the treated is within 2 SE of θ̂ in 229 of 231 files (largest gap
  2.41 SE). θ̂ is not changed by this check.

## Dev-vs-measure flags (`src/08_dev_vs_measure.py` → `results/08_dev_vs_measure.csv`)
33 of 231 measurement files fall outside the dev range on at least one statistic. Their answers are given, but the dev
validation does not cover them as directly. By statistic: treated share 7, mean of y 6 (the same 6 in both arms), SD of
y 4, SD of y among the treated 4, share of ê clipped 5, ê quantiles among the treated 4 (5%), 8 (median), 5 (95%).
The flags on low treated share and heavy clipping matter most, since dev has nothing like them:

- **Low treated share, heavy clipping:** `2840ada2ae`, `5851a83b5d`, `7b9a38e827`, `e5ff7a8bf9`, `ec5bef89fd`
  (outside the dev range on treated share and clipped share; some also on ê quantiles); `4bedade935`, `7961f47ae4`
  (treated share only).
- **Outcome level (shift of y, both arms):** `1ee630ed64`, `453151be59`, `670fa2ab91`, `83a034dcc2`, `b17f45509d`,
  `cee529117b`.
- **Outcome spread:** `1e489c243e`, `448e8d2407`, `7acb153b16`, `ec3c7ab503` (SD of y); `5412fe1563`, `be5a367424`,
  `c8cc052c97`, `ed5edb0103` (SD of y among the treated).
- **Propensity distribution among the treated:** `0ed5d826a4`, `5a2e571d42`, `8d396e4741`, `a3377ee903`, `a42064739a`
  (95% quantile); `6fdcb5ab46`, `8cbc748c31`, `8cbec6a45f`, `a374f4966a`, `af13f9cdca`, `f2153ed83c`, `ec3c7ab503`
  (median); `b679c5b1eb` (5% quantile).

## Limitations
- **The plant is mine.** The surfaces, effect shapes and fake treatment were built by the agent. Six safeguards reduce
  this weakness (real X and z, a y(0) fitted to real controls with real residuals, a different model family, the grid
  committed in advance, the placebo, the dev-vs-measure flags). They do not remove it: passing the gate does not show
  that the intervals are calibrated on the process that generated the measurement files.
- **The gate passed on the second attempt.** The first, pre-registered gate failed in one cell. The pooled rerun was
  Ludovico's decision, fixed before it ran and allowed only once, but a reader should weigh the result knowing a FAIL
  came first. The small-effect cells cover 0.935–0.965, a little under the nominal 95%.
- **The interval is conservative only for large heterogeneous effects.** The three heterogeneous cells at s = 1
  (linear, threshold, propensity) cover 0.987–0.996. The constant-effect cell at s = 1 covers 0.939, and the s = 0.25
  cells cover 0.935–0.965 (table above). The spec (D4) expected the population-ATT SE to be slightly conservative for
  the SATT in general. On the plant that holds only when the effects vary a lot across the treated, because then the SE
  counts their spread.
- **The ITEs are a by-product.** They come from a T-learner that was not tuned or validated for ITE accuracy.
- **Flagged files** (33) lie outside the dev range on at least one statistic. Five of them combine a low treated share
  with heavy clipping, a situation the plant did not test.
- **No causal claim** beyond the SATT under the no-unmeasured-confounding assumption that `TASK.md` gives. I am not sure
  the intervals cover 95% on the measurement files; the dev evidence suggests about 94–99% if the plant resembles the
  real process.

## Still to do (Ludovico, D15)
(a) Recompute the SATT on 5 random measurement files with OLS regression adjustment and compare; (c) hand-check 10 lines
of `results/claims.jsonl` against their `results/` files.
