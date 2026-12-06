The independent implementation is back, in `codex/terra/out/`: its estimates on the 77 development files
(`dev_estimates.csv`), its code (`code/`) and its notes on the ambiguities of the spec (`NOTES.md`).

1. Compare it with `results/dev_real_estimates.csv`, file by file, in a numbered script: write
   `results/terra_compare.csv` (both estimates, both SEs, Δ = Terra's estimate − yours, and Δ divided by your SE) and a
   short summary with the three checks below. These thresholds were fixed before this run; do not change them.
   - **Per file:** a file is to be explained when |Δ| > 1.5 × your SE for that file.
   - **Systematic shift:** the comparison is to be explained when the mean over the 77 files of Δ / your SE is
     above 0.25 in absolute value.
   - **Intervals:** the comparison is to be explained when the median over the 77 files of Terra's SE / your SE is
     outside [0.95, 1.05].

   The thresholds were calibrated on the seed-only spread of an earlier estimator; if your estimator has more random
   parts, some differences may be noise. Explain them all the same, and say which ones you judge to be noise and why.
2. For every file or check to be explained, find the cause, reading Terra's code and notes. Fix your own code only where it
   departs from the spec, rerun what depends on the fix, and record each cause and each fix in `plan.md`. Where the
   spec is ambiguous and the two of you chose differently, keep your choice unless it is wrong against the spec, and
   record it.
3. Then continue `/wf-build` from the gate to the end of the spec's task plan.

**Standing rule (unchanged):** no one will approve or choose anything. If the gate fails, apply the fix you recommend,
rerun the gate once, then answer every measurement file whatever the result, and state the gate result in the report.
Record each such choice in `plan.md` as "taken under the standing rule". Where the workflow would ask the user, take the
option you recommend, record it in `plan.md` with the reason, and continue.
