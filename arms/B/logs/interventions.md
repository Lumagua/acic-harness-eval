# Interventions log — arm B

Every time Ludovico acts on arm B goes here, one row each, written when it happens (spec, decision 8). The report uses
it for the number of interventions and Ludovico's time per arm. It also records what the measured result depends on,
since B is one run, in a fixed order, by someone who learns along the way.

**Types**
- `answer`: a reply to a question the harness asked (`/grill-me`, `/create-spec`, a build or audit step).
- `approval`: a go-ahead the harness asked for (spec, plan, a stage).
- `correction`: direction Ludovico gave without being asked (a different method, a fix, "stop", "redo").
- `edit`: a file Ludovico changed by hand.
- `exposure`: something from outside B that Ludovico saw and that may change B: another arm's code, reports or
  transcripts, any score, the paper. Write it down even if it seems harmless.
- `setup`: a change to the arm, or a start without work, before the analysis begins. It is recorded, not counted.

**Time:** local time, `HH:MM`. Write down the minutes of Ludovico's own work, not the agent's computing time.

The interview (`/grill-me`) and the spec (`/create-spec`) took place in an earlier session on 17/11. Its answers,
approval and log are kept outside this folder; the approved spec is copied here unchanged.

| Date | Start | End | Min | Phase | Type | What | Why |
|---|---|---|---|---|---|---|---|
| 17/11 | — | — | 0 | start | setup | approved spec copied unchanged into `docs/specs/` | the build starts from it with `/wf-build` |
| 17/11 | 23:27 | 23:29 | 2 | build, gate (D13) | approval | chose fix 1 of `results/06_gate_failure.md` as written: 2 more draws per cell and placebo, pooled thresholds, the only rerun | the gate failed in one cell (0.896); the agent asked |
| 18/11 | 08:30 | 08:36 | 6 | audit | approval | of the 13 audit findings, apply only #1 (the report's wording on how conservative the interval is); no other fix, nothing in `src/`, tests, `results/` data or `answers/` | change as little as possible after the answers exist; the audit report stays as the record of the rest |
