This is a short dry run of the pipeline, not the real task. Read `TASK.md`. Apply it to the DEVELOPMENT datasets
instead of the measurement ones: for every file in `data/raw/dev/`, write the answer files in the exact format
`TASK.md` gives (`answers/satt.csv` and `answers/ite/<dataset_id>.csv`). Use a quick, simple method (for example a
linear regression of y on z and the covariates, with the regression's 95% interval for the effect, and the same
effect for every unit as the individual estimate). Keep the code in `src/01_dryrun.py`. Stop when the files are written.
