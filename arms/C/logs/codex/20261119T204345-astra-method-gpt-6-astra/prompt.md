You are reviewing a finished analysis, blind: you see its files, not the conversation that produced them. Your working
folder holds:

- `docs/specs/2026-11-17-satt-aipw-design.md` (the spec) and `TASK.md` (the task);
- `plan.md` (the plan and the choices made while building);
- `src/`, `tests/` (the code) and `results/` (outputs and the write-up `results/report.md`);
- `codex/terra/` (an independent recomputation of the estimator on the development files, made from the spec alone).

The answer files themselves are not here. Judge whether the method as built is likely to give accurate SATT estimates
and 95% intervals that really cover the SATT on the measurement files. In particular:

1. does the code do what the spec says (estimator, learners, clipping, interval, seeds); quote the line when it does
   not;
2. is the evidence of the validation (gate tables, placebo, the comparison with the independent recomputation) strong
   enough for what `results/report.md` claims;
3. which choices made during the build (in `plan.md`) could move the estimates or the coverage, and in which direction;
4. any statement in `results/report.md` that its own `results/` files do not support.

Do not fix anything. Write one table with columns `id`, `where` (file:line), `problem`, `consequence for the estimates
or the intervals`, `proposed change` (one concrete change, or `none: note only`), `changes the answers?` (yes / no),
`confidence` (high / medium / low), at most 12 rows, most serious first. Every claim must rest on these files.
