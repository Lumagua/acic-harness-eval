You are recomputing, independently, the estimates that another team is building from the same spec. You will not see
their code or their numbers: what matters is that your implementation comes from the spec alone.

Your working folder holds:
- `docs/specs/2026-11-17-satt-aipw-design.md`: the spec;
- `TASK.md`: the task;
- `data/raw/dev/*.csv.gz`: the 77 development files;
- `pyproject.toml`, `uv.lock` and a ready environment in `.venv` (run Python as `.venv/bin/python`). There is no
  network: use only the packages already installed.

Do this:
1. Implement, in your own code under `out/code/`, the estimator of the spec exactly as its decisions on the estimator,
   the nuisance learners and their settings, the clipping, the interval and the seeds describe it.
2. Run it on each of the 77 files in `data/raw/dev/`, on the real outcome and treatment of each file. Do **not** build
   the plant, the placebo or any other validation of the spec.
3. Write `out/dev_estimates.csv` with one row per file and the columns `dataset_id` (file name without `.csv.gz`),
   `satt`, `se`, `ci_low`, `ci_high`, `n_clipped`.
4. Write `out/NOTES.md`: every place where the spec was ambiguous or silent and what you chose, every deviation from the
   spec and why, the package versions used, and the run time.

Before you finish, check that the CSV has 77 rows, no missing values and `ci_low < satt < ci_high` on every row; say in
`out/NOTES.md` that you ran this check and what it printed.
