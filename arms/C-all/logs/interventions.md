# Interventions log — arm C-all

Every time Ludovico acts on arm C goes here, one row each, written when it happens (spec, decision 8). The report uses
it for the number of interventions and Ludovico's time per arm.

**Types**
- `answer`: a reply to a question the harness asked (a build or audit step).
- `approval`: a go-ahead the harness asked for (a stage, a fix).
- `correction`: direction Ludovico gave without being asked (a different method, a fix, "stop", "redo").
- `edit`: a file Ludovico changed by hand.
- `exposure`: something from outside C that Ludovico saw and that may change C: another arm's code, reports or
  transcripts, any score, the paper. Write it down even if it seems harmless.
- `review`: a decision on a finding of the outside reviews (which to apply, which to leave).
- `setup`: a change to the arm before the analysis begins. It is recorded, not counted.

**Time:** local time, `HH:MM`. Write down the minutes of Ludovico's own work, not the agent's computing time.

| Date | Start | End | Min | Phase | Type | What | Why |
|---|---|---|---|---|---|---|---|
| 19/11 | — | — | 0 | start | setup | approved spec copied unchanged into `docs/specs/` | the build starts from it |
| 18/11 | — | — | 0 | start | setup | spec: Amendment 1 (Ludovico, 18/11): three draws per cell, pooled gate | Ludovico's decision before the build |
| 18/11 | — | — | 0 | start | setup | spec: Amendment 2 (Ludovico, 18/11): the models of this arm and the data they see | Ludovico's decision before the build |
| 19/11 | — | — | 0 | start | setup | outside blind review of this spec copied from an earlier run into `logs/codex/20261119T161900-astra-spec-gpt-6-astra/` (same spec and TASK.md, checked by sha256) | Ludovico's decision: the review is reused, not rerun |
| 19/11 | — | — | 0 | start | setup | standing rule: every finding of the outside reviews accepted; where the spec or the workflow asks for Ludovico's choice, the agent's recommended option is taken | Ludovico's decision for this exploratory arm (19/11) |
