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

   For scale: with the same code, changing only the random seed gives |Δ| above 1.5 SE in about 0.2% of files, a mean
   of Δ / SE within ±0.13, and a median SE ratio within 0.99–1.01. Smaller differences are the noise of the folds and of
   the boosting, and need no explanation.
2. For every file or check to be explained, find the cause, reading Terra's code and notes. Fix your own code only where it
   departs from the spec, rerun what depends on the fix, and record each cause and each fix in `plan.md`. Where the
   spec is ambiguous and the two of you chose differently, keep your choice unless it is wrong against the spec, and
   record it.
3. Then continue `/wf-build` from the gate to the end of the spec's task plan, as the spec says (on a failed gate:
   stop, as the spec requires).

As before, no one is available to answer questions during this run: where the workflow would ask the user, take the
option you recommend, record it in `plan.md` with the reason, and continue.
