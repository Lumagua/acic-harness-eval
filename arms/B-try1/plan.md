# plan.md

Written before the analysis. The agent follows it and asks before changing it. Full design with the why:
`docs/specs/2026-11-17-satt-aipw-design.md` (approved 2026-11-17).

## Idea
Own idea: a doubly robust estimator (cross-fitted AIPW for the ATT) whose interval calibration is measured, before
use, on a semi-synthetic plant and a placebo built from the dev datasets. It fits because the task gives 77 dev files
with the same structure as the 231 measurement files, but no true effects.

## Question
In each measurement dataset, what is the sample average treatment effect on the treated (SATT), with a 95% interval that
really covers about 95% of the time, and what is each unit's treatment effect?

## Theory
By assumption (`TASK.md`) every confounder is among `x_1`…`x_58`: X → z, X → y, z → y, with nothing else. Then the ATT is
identified as E[y − μ₀(X) | z = 1], with μ₀(x) = E[y | X = x, z = 0]. AIPW combines a model of μ₀ with a propensity
model e(x) and stays consistent if either one is right. Cross-fitting stops overfitting from biasing it. I expect it to
have small bias and close to nominal coverage wherever overlap holds. The risks: treated units with e(x) near 1 (few
comparable controls), and effects that grow with e(x).

## Test
- **Unit:** a row; **outcome:** `y`; **treatment:** `z`; **covariates:** all 58 (`x_2`, `x_21`, `x_24` categorical).
- **Estimator:** AIPW-ATT, 5 folds stratified on z. ê, μ̂₀ and μ̂₁ come from `HistGradientBoosting` with fixed settings
  (lr 0.05, max_iter 1000, early stopping on 10%, n_iter_no_change 20, native categoricals). ê is clipped to
  [0.01, 0.99], and no unit is dropped.
- **Interval:** Wald interval from the ATT influence function.
- **ITE:** μ̂₁(x) − μ̂₀(x), out-of-fold, every row.
- **Validation before the measurement files:**
  - **Plant:** 77 dev files × 8 cells. y(0) = RF fit on the real controls + resampled out-of-bag control residuals;
    real X and z. τ(x) = s·SD(y(0))·(1 + ½·g̃(x)). Shapes: constant, linear in a+b+c, threshold a > median,
    logit of an RF propensity. s ∈ {0.25, 1.0}. The covariates a, b, c are drawn by `src/03_plant_spec.py` (seed
    20261117) and written below before any plant run.
  - **Placebo:** real controls only, fake z* ~ Bernoulli(RF propensity), true SATT = 0.
  - **Dev-vs-measure comparison**, with flags for measurement files outside the dev range.
- **Seed:** 20261117; per file, seed + int(first 8 hex digits of dataset_id) mod 2³¹.

### Plant covariates (filled by `src/03_plant_spec.py`, committed before the first plant run)
- a = `x_18`, b = `x_35`, c = `x_6` (drawn from the 25 non-categorical covariates with ≥ 10 distinct values; `results/03_plant_spec.json`)

## The result that would prove me wrong
On the dev checks: 95% interval coverage **< 90%** in any of the 8 plant cells or in the placebo, **or** bias
|mean over files of (θ̂ − SATT)/SD(y(0))| **> 0.1** in any cell. If this happens, I stop, log it in `mistakes.md`, and
propose fixes. Nothing changes and no measurement file is run until the user approves.

## How I will check the agent
1. The user recomputes the SATT on 5 random measurement files with OLS regression adjustment (statsmodels), without the
   agent, and compares it with `answers/satt.csv`.
2. `src/09_validate_answers.py` checks the answer format against `TASK.md` (231 ids, finite values, ci_low ≤ ci_high,
   4,802 ITE rows in file order).
3. The user hand-checks 10 lines of `results/claims.jsonl` against the `results/` files they name.

## What could go wrong
- **Code that runs but is wrong:** a wrong influence-function formula, fold leakage, ITE rows out of order, or
  categoricals that don't line up across folds. Caught by `tests/test_aipw.py` and the plant.
- **The plant is mine:** a method can pass my surfaces and fail on the real ones. Reduced by the safeguards above, not
  removed.
- **Silent choices:** the agent picks a setting without saying so. Listed below.
- **An early "done":** declaring success before the gate or before format validation. Caught by the done criteria in the
  spec.
- **Measurement files unlike dev:** coverage measured on dev may not carry over. Caught by the flags.

## Models
- Agent: Claude Code with `claude-opus-5-5` (from 2026-11-17).
- No language model is called by any script; no data row is sent to any model or service.
- Statistical models: scikit-learn `HistGradientBoostingClassifier`/`Regressor` (estimator), `RandomForestRegressor`/
  `Classifier` (plant and placebo only).

## Analysis choices
| # | Choice | Who | Why |
|---|---|---|---|
| 1 | Main criterion: calibrated SATT | user (grill-me) | the SATT and its interval come first in `TASK.md`, and undercoverage is the usual failure |
| 2 | Validation by semi-synthetic plant | user | the only way to measure coverage without true effects |
| 3 | All six safeguards on the plant | user | limit the "surfaces are mine" weakness |
| 4 | AIPW-ATT, cross-fitted, 5 folds | user | doubly robust, honest interval |
| 5 | T-learner ITEs from the same models | user | ITEs are a by-product; their mean checks the SATT |
| 6 | Clip ê at 0.99, drop nothing | user | keeps the estimand = SATT over all treated |
| 7 | Also clip ê at 0.01 | agent, accepted with the spec | guards against division problems; barely matters for the ATT |
| 8 | Influence-function Wald interval (conservative for SATT) | user | undercoverage is worse than extra width |
| 9 | Falsifier: coverage < 90% or bias > 0.1 SD in any cell | user | strict on the worst case |
| 10 | Bias = \|mean of (θ̂ − SATT)/SD(y(0))\| | agent, accepted with the spec | the mean of absolute errors would count noise as bias |
| 11 | On failure: stop and ask | user | `CLAUDE.md` rule 4 |
| 12 | Fixed boosting settings, never tuned | user | nothing fitted to my own surfaces |
| 13 | Plant 77 × 8, one draw | user | coverage SE about ±2.5 points |
| 14 | RF plant model with OOB residuals | user (family); agent (OOB residuals), accepted | a different family from the estimator; OOB residuals are not shrunk |
| 15 | Random fixed covariates for shapes; s ∈ {0.25, 1} | user | no looking at y when choosing |
| 16 | Placebo redraw once if < 50 fake treated | agent, accepted | avoids degenerate placebo files |
| 17 | Per-file seed from dataset_id | agent, accepted | results don't depend on run order |
| 18 | Shared estimator in `src/aipw.py`, tests in `tests/` | agent, accepted | the plant, placebo and measurement run use identical code |
| 19 | Placebo run inside `src/04_dev_plant.py` (output still `results/05_placebo.csv`), not a separate `src/05` | agent, during build | reuses the same RF fits as the plant |
| 20 | Parallel runs as 8 shell-launched shards (`shard K N` + `combine`), one thread each | agent, during build | the sandbox blocks joblib/multiprocessing; 1 thread was 5× faster than 4; per-file seeds keep results independent of sharding |
| 21 | Plant/placebo propensity ẽ = RF **out-of-bag** probabilities | agent, during build | in-sample RF probabilities are near 0/1 for training points |
| 22 | `src/08` also runs the estimator on the real dev files (`results/08_dev_real.csv`) | agent, during build | the ê quantiles of decision 11 need dev values on real outcomes; same code |
| 23 | `src/10_checks.py`: rerun 3 files (reproducibility) and SATT without the lower clip on the 5 low-share files | agent, after answers | the lower clip (choice 7) touched about half the units there; answers unchanged |
