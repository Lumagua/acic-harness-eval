/wf-build docs/specs/2026-11-17-satt-aipw-design.md

The spec above is approved, with the amendments at its end; every change Ludovico made to it is recorded in
`logs/interventions.md`. No one is available to answer questions during this run: where the workflow would ask the user,
take the option you recommend, record it in `plan.md` with the reason, and continue.

**Standing rule of this project (Ludovico, 19/11).** No one will approve or choose anything until the end. Every finding
of the outside reviews is accepted. Wherever the spec, its amendments or the workflow say to stop and wait for
Ludovico's approval or choice (for example after a failed gate, decision 13), take the option you recommend, record it
in `plan.md` as "taken under the standing rule", and continue.

**Before building: amendment 3.** An outside reviewer read this spec blind; its review is
`logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md`, a table of 12 findings. Ludovico accepts **all 12**.
First write them into the spec as "Amendment 3" at its end, after the existing amendments: for each one, the concrete
change that the finding's "proposed change" asks for, in this spec's own terms (decision numbers, lines). Where two
findings pull in different directions, reconcile them and say how. Change nothing else in the spec. Record in `plan.md`
every choice you make in writing them, then commit the amended spec on its own, before any other step of the task plan.

This run is the first half of the build. Follow the spec's task plan up to the step before the gate, and add one output:
your estimator (the shared module of the spec) run on the real outcome and treatment of each of the 77 files in
`data/raw/dev/`, written to `results/dev_real_estimates.csv` with the columns `dataset_id`, `satt`, `se`, `ci_low`,
`ci_high`, `n_clipped`. A second implementation, written by another lab from the spec alone, will compute the same
quantities on the same files; you will compare the two in the next run.

Do not run the gate and do not open `data/raw/measure/`. Commit and stop when `results/dev_real_estimates.csv` has 77 rows
and everything before the gate is done.
