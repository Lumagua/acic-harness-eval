---
name: check-data
description: Data-quality checks on tables (CSV, xlsx) before analysis — saved profile, expectations as runnable checks, a cleaning-rules table, numbers only from saved output. Launched by hand with /check-data; wf-build reads it for data tasks.
disable-model-invocation: true
---

# check-data

**Trigger:** manual, or step 3 of `wf-build` when a task loads, cleans or joins tables. Not for a one-off look
at a single file.

**Inputs:** the raw data folder (read-only: never write over it), the project's scripts folder, the note or
deliverable that will report anomalies and cleaning.

## Steps

1. **Profile with a saved script** in the project, run from the file: for every table rows, columns and types,
   distinct keys against rows, nulls, min and max of numbers and dates; for every join key, the fact-table keys
   missing from the master table, with rows and value affected.
   *Done when:* the script reruns from a fresh shell and its output is saved next to it.
2. **Expectations as checks**, in a second script on a different engine (DuckDB for one, pandas or awk for the
   other). One check per expectation: unique keys, every fact key in its master, dates in the stated range, sign
   conventions, consistent units. Expectations come from the brief or the data dictionary; a convention the brief
   does not state (the sign of a discount, a column's unit) is measured on the data first, then written as a check.
   *Done when:* every anomaly in the profile is a check that fails on the raw data, and the two scripts agree on
   the counts they share.
3. **Cleaning rules table** in the project's notes: anomaly → rule → rows and value affected → alternative
   discarded and why.
   *Done when:* every failing check has a row, and no rule is applied that is not in the table.
4. **Clean into a new file, rerun the checks:** they pass, or each residual failure is listed as accepted with its
   reason.
5. **Numbers only from saved output.** Every count or amount written in a note or a deliverable is copied from the
   output of the step 1, 2 or 4 scripts (with a `ricevuta.py` receipt inside `wf-build`). A number found in an
   inline command goes into a script or is not reported. "Checked twice" means two saved scripts that agree.
   *Done when:* each number in the notes can be found in a saved output.

## Output and completion

The profile and check scripts with their outputs, the rules table, the cleaned data beside the raw data. Complete
when every step's criterion holds and the accepted residual failures are declared.
