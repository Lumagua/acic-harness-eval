# Interventions log — arm B

Every time Ludovico acts on arm B goes here, one row each, written when it happens (spec, decision 8). The report uses
it for the number of interventions and Ludovico's time per arm. It also records what the measured result depends on,
since B is one run, in a fixed order, by someone who learns along the way.

**Types**
- `answer`: a reply to a question the harness asked (`/grill-me`, `/create-spec`, a build or audit step).
- `approval`: a go-ahead the harness asked for (spec, plan, a stage).
- `correction`: direction Ludovico gave without being asked (a different method, a fix, "stop", "redo").
- `edit`: a file Ludovico changed by hand.
- `exposure`: something from outside B that Ludovico saw and that may change B: arm A's code, reports or transcripts,
  any score, the paper. Write it down even if it seems harmless.
- `setup`: a change to the arm, or a start without work, before the analysis begins. It is recorded, not counted.

**Time:** local time, `HH:MM`. Write down the minutes of Ludovico's own work, not the agent's computing time.

| Date | Start | End | Min | Phase | Type | What | Why |
|---|---|---|---|---|---|---|---|
| 17/11 | 15:54 | 15:54 | 0 | start | setup | `./analyst` session `194d88c0`: `/grill-me` answered "Unknown command", nothing else ran | the harness skills were not in the arm |
| 17/11 | — | — | 0 | start | setup | grill-me, create-spec, wf-build, wf-audit copied unchanged into `.claude/skills` (commit `a8a7ae1`) | `./analyst` loads project skills only |
