# Interventions log — arm C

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
| 18/11 | — | — | 0 | start | setup | approved spec copied unchanged into `docs/specs/` | the build starts from it |
| 18/11 | — | — | 0 | start | setup | spec: Amendment 1 (Ludovico, 18/11): three draws per cell, pooled gate | Ludovico's decision before the build |
| 18/11 | — | — | 0 | start | setup | spec: Amendment 2 (Ludovico, 18/11): the models of this arm and the data they see | Ludovico's decision before the build |
| 19/11 | 17:21 | 17:22 | 1 | spec, outside review | review | of the 12 findings of `logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md`, accepts 2, 9, 11, 12 and rejects 1, 3–8, 10; the agent writes the accepted ones into the spec as amendment 3 at the start of the build | Ludovico's choice after reading the review |
| 19/11 | 17:45 | 17:46 | 1 | build 1 (running) | correction | started the `terra` step while build 1 was still running (plan: after it); Terra's output entered the arm at 18:00 (commit `eca793c`), before `results/dev_real_estimates.csv` (19:21); asked to stop it at 18:1x, too late. Not rerun | checked after build 1: no tool call of the agent or its reviewer, and no event in `pilot/events`, reads Terra's files; `src/05b_dev_real.py` dates from 17:35 and was never changed; declared deviation, no exposure found |
| 19/11 | 21:45 | 21:47 | 2 | audit and outside method review | review | of the 17 audit findings and the 10 of `logs/codex/20261119T204345-astra-method-gpt-6-astra/last_message.md`, apply only audit #1 (claims C037/C038 cite a file outside `results/`) and audit #2 = review #4 (heterogeneous coverage called "above nominal"); change only `results/report.md` and `results/claims.jsonl` | change as little as possible after the answers exist; the two reports stay as the record of the rest |
