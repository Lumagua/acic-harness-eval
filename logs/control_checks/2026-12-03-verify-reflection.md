# Reader's check of Ludovico's Reflection (3/12)

**Page:** `report/reflection.md`, "What a check shares with what it checks", 498 words, written by Ludovico on 3/12.
**Reader:** a subagent with a clean context, Claude Sonnet 5.5, read-only, asked to check every statement against
`docs/reflection_facts.md`, `report/analysis.md`, `README.md`, `report/error_analysis.md`, `notes.md`, `results/` and
`predictions/ludovico.md`, and to name problems without rewriting. Its findings are given to Ludovico, who corrects
the page himself.

## Findings

**Wrong (1).** "A Claude Code control session ran the experiment": the README counts several control sessions, one
after the other (five at the time of the check), on Claude Opus 5.5 and then Claude Fable 5.2.

**Stronger than the source, or sourced only in the notes (3).**
- "The adjustment left the estimates unchanged but widened the intervals by a median factor of 1.44": right, and it
  describes the effect of the widening itself (C-all after against before the fallback: estimates identical in 231
  files, widths ×1.10 to ×2.15, median 1.44; `notes.md`). The source is the notes only, not the reports, and a reader
  may confuse it with C-all against C (intervals ×1.45).
- "suggesting conservative intervals": an inference from one realization of 231 datasets; hedged.
- "I did not ask for those benefits": no record either way; the framing itself is supported (E28, `notes.md`).

**No source: the author's own account (legitimate, listed as such).** "because I wanted C to remain comparable to B";
"I had understood the agent's warning that the pass was in-sample"; "I had assumed that a more controlled process
would improve accuracy…"; "I had a reason for keeping C close to B…"; the "Next time" plan; the reason for P1 (the
harness and the Hephaestus research: `predictions/ludovico.md` gives no rationale).

**Terms a reader of the page alone does not have.** harness, RMSE, coverage / 95% interval / coverage check,
in-sample, executable contract, estimator, specification, seeds and folds, bit for bit, paired difference in squared
errors, the simulations the C-all check runs on (planted data, not the 231 datasets), calibration, A1 (the runs of A
are not named above), reference method; "a Codex model" for two different models (one reviews, one reimplements).

**Supported.** 231 datasets with the truth hidden and Claude Opus 5.5; the description of A, B, C and C-all; B 0.021
against A 0.018 and the paired interval that allows either direction; 0.719 and 0.771 → 0.948 and 0.944 with a
constant from the same plant runs; C-all's 98.3%; 76 of 77 bit for bit after the finding that made the spec an
executable contract; twelve findings, eight rejected, three that would have changed the estimator and its interval;
A1 79.7% with the lowest RMSE, A2 and A3 96.5% and 95.7%; the reading that the reimplementation checks the code and
not the shared choices (L2).
