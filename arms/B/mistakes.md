# mistakes.md

Where the agent went wrong, and how I found out. One entry per mistake, written when it happens, with date and time.
Checks that found nothing are recorded too (the method is what is marked, not whether errors were found).

Each entry: **what** happened · **how I found it** (what I checked, how, against what) · **why** it happened (cause in
the course's terms: missing context, unclear instruction, silent choice, code that runs but is wrong, early "done") ·
**remedy** and its level (1 rule in `CLAUDE.md`, 2 fixed step in a procedure or prompt, 3 a check that would catch it,
4 a block in the harness: a deny rule, a test, a script that refuses) · **did it come back**.

## Mistakes

### 2026-11-17 23:13 — pre-registered gate failed (one plant cell at 89.6% coverage)
- **What:** the D12 falsifier failed: the linear, s = 0.25 plant cell covered the truth in 69 of 77 dev files (threshold
  90%). All other cells and the placebo pass; bias is negligible everywhere. Details: `results/06_gate_failure.md`.
- **How found:** `src/06_gate.py` against the thresholds written in `plan.md` before any plant run (receipt
  `logs/verifiche/*t6-gate*`, exit code 2).
- **Why:** not known. Either Monte Carlo noise (probability of ≥ 8 misses in one cell at true 95% is 0.039; of any of 9
  checks below 90%, about 0.30) or a real SE deficit for small, smooth heterogeneous effects (SE/SD of errors 0.77 in
  that cell). In the course's terms, possibly a design issue of the gate itself (one draw per cell makes a single-cell
  threshold at 90% fail a calibrated method about 30% of the time) rather than an agent error.
- **Remedy:** none applied (D13). Two fixes proposed in `results/06_gate_failure.md`; level 4 already in place:
  `src/07_measure.py` refuses to run unless the gate says PASS.
- **Did it come back:** no. Ludovico chose fix 1 (2026-11-17 23:27). The pooled gate over 3 draws passed
  (`results/06c_gate_pooled.csv`), with the formerly failing cell at 0.935.

## Checks that found nothing
| Date | What I checked | How | Against what | Result |
|---|---|---|---|---|
| 2026-11-18 | Answer files reproducible | `src/07_measure.py` rerun, SHA-256 of all 232 answer files compared (receipt `t7-rerun-identical`) | first run's `results/07_hashes.txt` | identical |
| 2026-11-18 | Answer format | `src/09_validate_answers.py` (receipt `t9-validate`) | `TASK.md` answer format | all checks pass |
