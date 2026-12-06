# Independent dev estimates

The implementation is `out/code/estimate.py`. It uses the amended executable contract (A3.C), including the SHA-256 real-data estimator seed, five stratified outer folds, inner selection and refitting, and the amended control-residual standard error. The real outcome and treatment were used for each of the 77 development files. `out/diagnostics.jsonl` records the propensity ranges, clipping sensitivities, influence-function SE, effective control sample size, treated high-clipping share, treated mean ITE prediction, fold learner choices and ladder levels. No plant, placebo, gate, or measurement-data run was performed, as requested. Consequently no gate-based interval fallback was applied.

## Interpretations and implementation choices

- The contract leaves the scaling convention implicit; numeric columns are centered and scaled using the population SD (`ddof=0`) of the relevant fitting sample. A zero-SD training column is set to zero for both fitting and prediction. Scaling is separately fitted on the inner training portion for candidate scoring and on the full outer training portion for refitting.
- Categorical levels are sorted from the entire file, including levels absent from a particular fitting sample; the linear one-hot design includes all levels without dropping a reference category. Numeric columns precede categorical indicators, with each group in file order.
- The same specified estimator seed is reused for each outer fold, inner split, and histogram learner; it is not incremented by fold or nuisance. Ties in validation scores select histogram boosting. Clipping counts use strict inequalities, so a propensity exactly at a bound is not counted.
- For the prescribed per-file ladder, a nuisance with fewer than 50 fitting rows or a candidate failure uses its linear learner; if this cannot complete, the file uses the difference-in-means fallback. No fallback was used in these files. The requested CSV only contains its six specified columns; additional per-file results are in the diagnostics file.
- The contract does not prescribe the number of processes. Four independent file workers were used, with numerical-library thread counts set to one. Files are emitted in sorted filename order.

## Deviations and environment

- The executable contract specifies Python 3.10; the supplied ready environment uses Python 3.11.15. No alternative environment or package installation was used. Installed versions: scikit-learn 1.9.1, pandas 3.1.1, NumPy 2.4.6, SciPy 1.17.1. The explicitly specified `penalty='l2'` raises a scikit-learn deprecation warning but remains supported.
- The spec's plant, placebo, gate, measurement files, ITE output files, and project-specific numbered scripts were outside this independent recomputation's requested scope. The code instead lives under `out/code/` as requested. ITE predictions were computed for the specified diagnostic but were not exported as individual files.
- An initial run used an incorrect transformation of zero-SD numeric columns. It was corrected before the final full rerun; the delivered CSV and diagnostics are from the corrected run.

Final full estimation run time: **361.498 seconds** wall clock, excluding the separate output check and the earlier discarded run.

## Final output check

The requested check was run on the final `out/dev_estimates.csv`. It printed:

```text
rows: 77
missing values: 0
all intervals strictly contain estimate: True
finite numeric values: True
unique ids: 77
ladder levels: {0: 77}
```
