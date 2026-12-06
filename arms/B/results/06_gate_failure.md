# Gate FAIL (D12) — run stopped before the measurement files (D13)

Date: 2026-11-17, 23:13. Made from `results/06_gate.csv` (`src/06_gate.py`) and `results/06b_gate_diagnostics.csv`
(`src/06b_gate_diagnostics.py`).

## What failed
- Cell **linear, s = 0.25**: coverage **0.896** (69 of 77 files; 8 misses), below the 0.90 threshold fixed in `plan.md`.
- Every other check passes: coverage 0.935–0.987 in the 7 other plant cells, 0.987 in the placebo; |bias| ≤ 0.0027
  SD(y(0)) in every plant cell (threshold 0.1).

## What the diagnostics say (not a verdict)
- The 8 misses are borderline (|z| from 1.98 to 2.74), 4 above and 4 below the truth; the mean z-score in the cell is
  0.07. The same 8 files missed 3 times in their 56 runs in the other 7 cells.
- If the true coverage were exactly 95%, 8 or more misses out of 77 has probability 0.039 in a single cell, and at least
  one of the 9 checks falls below 90% with probability about 0.30 (independent cells assumed). The gate as fixed has a
  sizeable chance of failing a correctly calibrated method.
- The ratio of the mean SE to the SD of the errors is 0.77 in this cell (0.88–1.30 in the others). With 77 files this
  ratio is itself noisy; I cannot tell from one draw per cell whether the SE is really too small for this shape.
- Conclusion: **I am not sure** whether this is Monte Carlo noise or real undercoverage for small, smooth heterogeneous
  effects. One draw per cell (D6) cannot separate the two.

## What was not done (D13)
- Nothing in `plan.md` or in the method was changed after the gate result.
- `src/07_measure.py` was not run: it refuses to run unless `06_gate.csv` says PASS. `answers/` holds no answers.

## Proposed fixes (for Ludovico to choose; none applied)
1. **Recommended — more draws, same method, same thresholds.** Run 2 more independent draws per plant cell and of the
   placebo (new seeds fixed in advance: plant seed + 8 + k, k = 1, 2; placebo seed + 200, + 300), and apply the D12
   thresholds to the pooled 3 × 77 = 231 runs per cell (coverage MCSE about ±1.4 points instead of ±2.5). Fixed now:
   this is the only rerun, the current draw is included, and a FAIL on the pooled result stops the run for good.
   Runtime about 2.5 h. It answers the open question (noise or real) without touching the estimator.
2. **Change the interval.** Repeated cross-fitting (e.g. 5 random fold splits, median θ̂, SE inflated by the spread
   across splits, as in Chernozhukov et al. 2018), which adds the split variability that the current SE ignores; then
   rerun the whole gate. About 5× the runtime (plant about 6 h). Only worth it if fix 1 shows real undercoverage.
