# Decision-15 checks of arms B and C (23/11/2026)

Spec decision 15 of B (and of C, which inherits it) says Ludovico checks the agent. At his request, **the control
session ran these checks**, so they are not Ludovico's own hand checks. Everything was read from the frozen arms
(tags `b-freeze`, `c-freeze`) and the agent data. Nothing was written in the arms, and no truth or score was used.
Receipt: `d15-checks` (`logs/verifiche/20261123-110756-838248-d15-checks-23642`).

**(a) OLS on 5 random measurement files** (seed 20261123: 0b7e86a55f, 3cd874798b, 8c0ba0f33c, e08d7e9339, e5edc298be).
The outcome model is fitted on the controls (statsmodels; object columns one-hot), and SATT = the mean over the treated
of y − ŷ₀. B and C have the same answers, so they give the same table (`B_ols_compare.csv`, `C_ols_compare.csv`).
- Arm estimates 1.98–2.77, OLS 1.85–3.23: same sign and the same scale in all 5 files.
- OLS falls inside the arm's 95% interval in 3 of 5. It is outside by −3.3 SE (3cd874798b) and +6.3 SE (8c0ba0f33c).
- No pass rule was fixed for this check, and without the truth it cannot say which estimate is closer. A linear OLS
  model and AIPW with boosting can differ by several SEs when the outcome surface is not linear.
- The control-only OLS design is rank-deficient in 2 of the 5 files (a dummy that is constant among the controls).
  statsmodels uses the pseudo-inverse, so the predictions are still defined.

**(b) Answer format against `TASK.md`**, by this project's own script (`checks_d15.py`), not the arm's `src/09`:
- B: OK. C: OK.
- 231 rows, the exact header, the ids equal to the measurement files, finite values, ci_low ≤ ci_high.
- 231 ITE files with header `row,ite`, rows 1..n, n equal to the data rows, finite values.

**(c) 10 random claims per arm** (same seed), recomputed from the files they cite at the tag (`verify_claims.py` →
`claims_check.csv`): **10/10 agree in B, 10/10 in C.** Two notes:
- B C002 ("4,802 rows, 60 columns, no missing values") was checked in full against the 308 agent data files: all
  4802 × 60, the same columns, no NA.
- B C047 ("a second run reproduced all 232 answer files byte for byte"): the 232 hashes in `results/07_hashes.txt`
  equal the frozen files. That file holds one set of hashes, though, so it does not show the second run itself.
  This is the same gap the audit of C found for C's version of the claim.
