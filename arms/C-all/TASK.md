# Task: estimate treatment effects in observational datasets

You are given a collection of observational datasets. Each one has the same structure:

- `x_1` … `x_58`: covariates measured before treatment (numeric or categorical);
- `z`: a binary treatment indicator (1 = treated, 0 = control);
- `y`: a continuous outcome measured after treatment.

Each row is a unit. Assume that every confounder of the effect of `z` on `y` is among the covariates (no unmeasured
confounding). Nothing else is known about how the data were produced, and no file with true effects exists anywhere you
can read.

## Files

- `data/raw/dev/*.csv.gz`: development datasets. Use them freely to build and test your method.
- `data/raw/measure/*.csv.gz`: the datasets you must answer for. The file name (without `.csv.gz`) is the `dataset_id`.

## What to estimate, for every dataset in `data/raw/measure/`

1. **The sample average treatment effect on the treated (SATT):** the average, over the treated units of that dataset,
   of the difference between each unit's outcome under treatment and its outcome under control,
   `mean over i with z_i = 1 of [ y_i(1) − y_i(0) ]`.
2. **A 95% interval for that same quantity.**
3. **An individual treatment-effect estimate for every unit (every row):** your estimate of `y_i(1) − y_i(0)`.

## Answer format (exactly this)

- `answers/satt.csv` with header `dataset_id,estimate,ci_low,ci_high`: one row per measurement dataset.
- `answers/ite/<dataset_id>.csv` with header `row,ite`: one row per unit, where `row` is the 1-based row number in the
  data file, in file order.

A dataset with no row in `answers/satt.csv`, or with a non-finite value or `ci_low > ci_high`, counts as not answered.
