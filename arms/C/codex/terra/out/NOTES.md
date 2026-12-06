# Independent development estimates

The estimates use the real treatment and outcome in each development file. The implementation is `out/code/run_dev.py`; run from the workspace root with `.venv/bin/python out/code/run_dev.py`. The output is sorted by dataset ID. `out/dev_diagnostics.csv` records the unclipped propensity range, clipping-related overlap diagnostic, treated mean predicted conditional effect, fold and fallback counts, treated count, seed, and per-file elapsed time. `out/run.log` records completion and total elapsed time.

## Interpretation and choices

- The spec fixes the learner seed for every fold and learner at the file seed; the same seed is also used for the shuffled stratified split. Every file ID has eight initial hexadecimal characters. The code also implements the specified SHA-256 fallback for other IDs.
- The full-file categorical levels are established by converting each of `x_2`, `x_21`, and `x_24` to pandas `category` before splitting. Numeric covariates are passed as read. Covariates are ordered `x_1` through `x_58`; no other feature is used. The spec does not explicitly fix feature order, and this natural numeric order was chosen.
- A “fold with < 20 of either arm” is counted for the held-out fold; the separately specified fallback rules use the training-arm counts. `n_fallback` counts each individual learner replaced by a mean or share. No fallback or small held-out fold occurred.
- The spec permits zero SE, but this task additionally requests strict interval containment. No SE was zero, so both requirements are met.
- The spec does not prescribe output ordering or worker count. Files were sorted by ID and four independent worker processes were used, with numerical library threads limited to one per process. The settings and seeds of the estimators are unchanged.
- The explicit task restricts this run to real dev outcomes and treatments. Accordingly no plant, placebo, measurement-file run, or validation of the spec was performed. The requested output location and columns replace the spec's measurement deliverables for this independent run. The conditional-effect models were fitted for the spec's diagnostic, but individual predictions were not requested as an output.
- No estimator, learner, clipping, interval, or seed deviation was made. All other scikit-learn learner parameters use the installed version's defaults as specified.

## Environment and runtime

Python 3.11.15; NumPy 2.4.6; pandas 3.1.1; scikit-learn 1.9.1; threadpoolctl 3.8.0. Total elapsed time reported by the batch, from after imports through output writing, was **687.40 seconds** (11 minutes 27.40 seconds), using four workers.

## Output check

The saved `out/dev_estimates.csv` was read back and checked. The check printed:

```text
rows: 77
missing values: 0
strict intervals: 77 / 77
nonfinite numeric values: 0
duplicate ids: 0
fallbacks: 0
small folds: 0
treated under 200: 0
limited overlap: 0
clipped total: 5203
zero SE: 0
```

The interval check tests `ci_low < satt < ci_high` for each row. Clipping counts both arms and uses the unclipped predictions strictly outside [0.01, 0.99].
