### Amendment 1 (Ludovico, 18/11): three draws per cell, pooled gate

It changes decision 6 and, through it, decisions 10, 12 and 13, done criterion 1 and the runtime edge case. Everything
else in this spec stands.

- **Decision 6, changed:** the plant runs **3 independent draws** per cell on all 77 dev files, and the placebo
  (decision 10) runs 3 independent draws as well. "3 draws per cell" moves from *Rejected* to the decision. With the
  draws pooled, n = 3 × 77 = 231 per cell, and the SE of a coverage estimate is about ±1.4 points instead of ±2.5.
- **Seeds:** every draw of every cell, and every placebo draw, has its own seed. All of them are fixed in `plan.md` and
  committed before the first plant run, and no seed is used twice.
- **Decision 12, changed:** the thresholds (coverage ≥ 90% in every plant cell and in the placebo, |bias| ≤ 0.1 in every
  plant cell) apply to the **pooled 231 runs** of each cell and to the pooled 231 placebo runs.
- **Decision 13** applies to the pooled gate unchanged: on a FAIL, stop, write the failure, propose one or two fixes and
  change nothing until Ludovico approves.
- **Done criterion 1:** the gate file shows every plant cell and the placebo passing on the pooled runs.
- **Runtime:** about three times the plant and placebo runs of the edge case on runtime.
