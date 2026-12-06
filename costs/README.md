# Tokens, cost and compute time per arm (recomputed from transcripts)

Produced on 2026-11-19 for spec decision 8 (compute time, tokens, cost per arm), as input to the
report draft (T15). Updated on 2026-11-24 with arm C-all and with Ludovico's
interventions (last two sections). The sections in between describe the run of 19/11 and still hold.

| File | Content |
|---|---|
| `recompute_costs.py` | The script. Reads only `~/acic-arms/<arm>/logs/` (see its docstring); writes the CSVs below. |
| `per_arm.csv` | One row per arm × scope (main / subagent / all / not-in-transcript) × model, plus `ARM TOTAL`. |
| `per_run.csv` | One row per run of `runs.jsonl` (one row for interactive B-try1), my cost next to `cost_usd`. |
| `codex_tokens.csv` | Arm C's Codex steps: tokens per step and model (not priced). |
| `check_cost_state.csv` | Second cross-check: transcript sums vs Claude Code's own `cost-state` record, per session × model. |

Run with a receipt (passed, exit 0): `logs/verifiche/20261119-220016-465412-costs-81446/`.

## Result

| Arm | Requests | Total tokens | of which cache reads | Output tokens | Cost (USD) | Compute time |
|---|---:|---:|---:|---:|---:|---|
| A1 | 37 | 1,783,018 | 1,642,851 | 28,674 | 1.78 | 2.94 h (10,591 s) |
| A2 | 48 | 2,597,492 | 2,432,939 | 34,639 | 2.21 | 3.05 h (10,984 s) |
| A3 | 73 | 5,055,498 | 4,749,881 | 50,905 | 3.99 | 3.81 h (13,704 s) |
| B | 182 | 15,101,962 | 14,310,046 | 153,833 | 10.04 | 2.71 h (9,760 s); wall-clock 2.80 h, see open point 1 |
| B-try1 | 65 (+5 not transcribed) | 5,444,177 | 5,106,386 | 67,020 | 4.51 (transcripts alone: 4.30) | interactive: 5.25 h span, 0.18 h of API time |
| C (Claude) | 158 | 12,824,893 | 11,953,839 | 155,598 | 10.50 | 2.35 h (8,462 s); + 0.06 h of Codex outside the Claude runs |
| C (Codex) | 3 steps | 1,566,010 | 1,452,800 cached input | 12,725 | not priced (ChatGPT Edu) | inside the time above |

"Total tokens" = input + cache writes + cache reads + output (Claude); for Codex = input (cached
included) + output. Cache reads are 92–95 % of every Claude total, so totals mostly measure how
long the context stayed loaded; output tokens are the better measure of work produced.
All arms ran on `claude-opus-5-5` except one of B's three audit lenses (`claude-sonnet-5-5`,
8 requests, 0.14 USD) and one Haiku call per session (below). Speed was `standard` and
`inference_geo` `global` on every message, so no fast-mode or 1.1× US-only multiplier applies.

Subagents (included in the arm totals above, shown separately in `per_arm.csv`):

| Arm | Subagent requests | Tokens | Cost (USD) |
|---|---:|---:|---:|
| B | 69 (Opus 61, Sonnet 8): one in session 428eaedf, the three audit lenses in 34159658 | 4,810,013 | 3.26 |
| C | 59 (Opus): one in session 501d345b, three in 8ee14346 | 2,990,018 | 2.85 |

A1–A3 and B-try1 have no subagent transcripts.

## Method

1. **Dedup key: `message.id`** (fallback `requestId`, never needed). A transcript writes one
   `assistant` entry per content block, all carrying the same `message.id` and the same `usage`.
   Usage is counted once per id. The script checks that repeated entries of one id carry identical
   usage (they all do) and that each `message.id` maps to one `requestId` (it does: 1:1 everywhere).
   Raw entries → unique requests: A1 76 → 37, A2 97 → 48, A3 161 → 73, B 409 → 182,
   B-try1 157 → 65, C 364 → 158. Every `api-request` record of a session has exactly one response,
   so the unique count is also the number of API calls written to the transcript.
2. **Sums** per arm × model × scope of `input_tokens`, `cache_creation_input_tokens` split by
   `cache_creation.ephemeral_5m_input_tokens` / `ephemeral_1h_input_tokens` (the split is present
   and adds up on every message), `cache_read_input_tokens`, `output_tokens`. Main sessions write
   their cache with the 1-hour TTL, subagents with the 5-minute TTL.
3. **Prices** (USD per million tokens), from <https://platform.claude.com/docs/en/about-claude/pricing>,
   "Model pricing" table, fetched 2026-11-19. They agree with the `claude-api` skill's model table
   (cached 2026-11-03) and its caching multipliers (5 m write 1.25×, 1 h write 2×, reads 0.05× on
   Opus/Sonnet 5.5).

   | Model | Input | 5 m cache write | 1 h cache write | Cache read | Output |
   |---|---:|---:|---:|---:|---:|
   | claude-opus-5-5 | 4.00 | 5.00 | 8.00 | 0.20 | 20.00 |
   | claude-sonnet-5-5 | 2.00 | 2.50 | 4.00 | 0.10 | 10.00 |
   | claude-haiku-5-5 (prompt ≤ 100k) | 0.10 | 0.125 | 0.20 | 0.01 | 0.50 |
   | claude-haiku-5-5 (prompt > 100k) | 0.50 | 0.625 | 1.00 | 0.05 | 2.50 |

   Each message is priced on its own (Haiku's tier is chosen per request from its prompt length).
4. **Calls not in any transcript.** Claude Code writes a `cost-state` record into each session
   transcript with per-model usage and cost, cumulative over the session (subagents included). The
   residual "last cost-state − transcript sums" is priced and added to the arm as a
   `not-in-transcript` row:
   - every session of A1, A2, A3 and B-try1 has one `claude-haiku-5-5` call (1,304 input / 19 output
     tokens in A; 1,214 / 122 in B-try1; 0.00014–0.00018 USD). B and C sessions have none.
     Probably the session-title call; not verified.
   - B-try1's Opus residual: 1,998 input, 3,381 5 m cache write, 743,841 cache read, 998 output
     tokens = 0.2038 USD. The transcript has 5 `away_summary` system records and no matching
     `api-request`; 5 recaps over a ~150k context fit these numbers. Plausible, not verified.
5. **Compute time** = sum of `elapsed_s` in `runs.jsonl` (wall-clock of `claude -p`, measured with
   `time.monotonic()` in `run_arm.py`). B-try1 has no `runs.jsonl`: its time is the span between
   the first and last timestamp of its two transcript files (14:54:17 → 20:09:10 UTC on 17/11).
   Being interactive, that span includes Ludovico's idle time; the session's own API time
   (`totalAPIDuration`) is 659 s.

## Cross-check

**Method 2: `cost_usd` in `runs.jsonl`.** Each message is assigned to the latest run of its session
that started before it. Result, all 11 headless runs of A, B and C (corrected on 24/11: this line said 12, the
table has 11 rows; the twelfth run of `per_run.csv`, B-try1, is interactive):

| Arm | Run | Session | Resumed | My cost (run) | `cost_usd` | `cost_usd` − previous `cost_usd` of the same session | Diff |
|---|---:|---|---|---:|---:|---:|---:|
| A1 | 1 | 53523360 | no | 1.7830 | 1.7830 | — | 0.0000 |
| A2 | 1 | 060aa87f | no | 2.2076 | 2.2076 | — | 0.0000 |
| A3 | 1 | d913ec18 | no | 3.9945 | 3.9945 | — | 0.0000 |
| B | 1 | 428eaedf | no | 2.5244 | 2.5244 | — | 0.0000 |
| B | 2 | 428eaedf | yes | 2.3445 | 4.8689 | 2.3445 | 0.0000 |
| B | 3 | 34159658 | no | 3.7778 | 3.7778 | — | 0.0000 |
| B | 4 | 428eaedf | yes | 1.3922 | 6.2611 | 1.3922 | 0.0000 |
| C | 1 | 501d345b | no | 4.1208 | 4.1208 | — | 0.0000 |
| C | 2 | 501d345b | yes | 1.5151 | 5.6359 | 1.5151 | 0.0000 |
| C | 3 | 8ee14346 | no | 3.5226 | 3.5226 | — | 0.0000 |
| C | 4 | 501d345b | yes | 1.3433 | 6.9793 | 1.3433 | 0.0000 |

(The A rows include the 0.00014 USD Haiku residual; from the transcripts alone they differ by
−0.0001.) **Every non-resumed run matches to the cent. For resumed runs `cost_usd` is cumulative
over the session**: it equals the sum of the earlier runs of the same session plus the new one,
to 4 decimals. So the arm cost is the last `cost_usd` of each session, summed:
B = 6.2611 + 3.7778 = 10.0389, C = 6.9793 + 3.5226 = 10.5019. Summing `cost_usd` over all runs
would double-count (B 17.43, C 20.26).

**Method 3: `cost-state` records** (`check_cost_state.csv`): in A, B and C the transcript sums
equal Claude Code's per-model token counts field by field, except the Haiku call above
(max cost difference 0.00014 USD). B-try1 differs by the 0.2038 USD of point 4.

**Codex:** for each step the `turn.completed` usage in `events.jsonl` equals the last
`token_count.total_token_usage` in the rollout, field by field.

No unexplained mismatch in cost.

## Codex steps of arm C (`codex_tokens.csv`)

| Step | Model | Started (UTC) | Elapsed | Input | of which cached | Output | of which reasoning | During a Claude run? |
|---|---|---|---:|---:|---:|---:|---:|---|
| astra-spec (18/11, failed, exit 1) | gpt-6-astra | 18/11 10:28:48 | 4.6 s | 0 | 0 | 0 | 0 | no |
| astra-spec | gpt-6-astra | 19/11 16:19:00 | 98.7 s | 42,697 | 25,856 | 2,844 | 489 | no (before run 1) |
| terra | gpt-6.1-terra | 19/11 16:45:45 | 866.7 s | 1,154,046 | 1,124,224 | 6,005 | 393 | yes (run 1) |
| astra-method | gpt-6-astra | 19/11 20:43:45 | 108.4 s | 356,542 | 302,720 | 3,876 | 499 | no (between runs 3 and 4) |

Per model: gpt-6-astra 399,239 input (328,576 cached) and 6,720 output; gpt-6.1-terra 1,154,046
input (1,124,224 cached) and 6,005 output. Reasoning tokens are counted inside output
(`last_usage_includes_reasoning: true`). Each step has one rollout, and every `turn_context` in
it names the step's own model: no `gpt-6.1-sol` usage appears in these logs. The steps outside a
Claude run add 211.7 s to C's compute time.

## Open points

1. **B run 1's `elapsed_s` is short by ~5 min.** `elapsed_s` = 5,501.5 s, but the run's last API
   call came 5,810 s after its start, Claude Code's own session duration for that run is 5,813 s,
   and `cost_usd` (2.5244) includes those last calls. `pmset -g log` shows the Mac in
   "Low Power Sleep" from 21:52:20 to 21:58:39 UTC (379 s) during that run; `time.monotonic()`
   on macOS does not advance during sleep. That explains the direction, not the exact size
   (312 s vs 379 s). Wall-clock compute time for B is 2.797 h against 2.711 h from `elapsed_s`.
   The other 11 runs agree with Claude Code's duration within 2 s. To decide for T15: which of
   the two to report for B.
2. **B-try1's not-transcribed calls** (0.2038 USD, point 4 of the method): the attribution to the
   5 `away_summary` recaps is an inference from counts, not a reading of their usage.
3. **B-try1's compute time is a span, not compute.** 5.25 h (both files) or 5.06 h (from the first
   record of the session with API calls); 0.18 h of API time. The first file (`194d88c0`) is an
   empty session: no API calls, cost 0.
4. **Resumed runs are expensive for their size** (B run 4 and C run 4: about 30 s, 1.34–1.39 USD):
   most of it is re-writing ~150k tokens of context to the 1-hour cache (8 USD/M), since the cache
   from the earlier run had expired.

Not included: the `probe` arm (tests) and the session in `~/.claude/projects/-Users-monacelli-acic-arms-tmp-C`
(18/11 08:12 UTC, 6 s, 0.004 USD; not a C run). B-try1 transcripts were checked against
`~/.claude/projects/-Users-monacelli-acic-arms-B/`: the two B-try1 files are the only other
sessions there, and the copies in `B-try1/logs/claude/` are complete (same file list for every arm).

## Update of 24/11/2026: arm C-all

`recompute_costs.py` now reads C-all too, and the Codex steps of both C and C-all (`codex_tokens.csv` has an
`arm` column). No row of the other arms changed. Receipt: `logs/verifiche/`, id `costs`, 24/11.

| Arm | Requests | Total tokens | of which cache reads | Output tokens | Cost (USD) | Compute time |
|---|---:|---:|---:|---:|---:|---|
| C-all (Claude) | 299 in the transcripts | 63,463,740 | 61,111,879 | 290,567 | 33.62 (transcripts alone: 32.07) | 8.51 h (30,631 s of `elapsed_s`); + 0.27 h of Codex outside the Claude runs |
| C-all (Codex) | 2 steps | 1,784,873 | 1,679,232 cached input | 10,471 | not priced (ChatGPT Edu) | 989 s, outside the Claude runs |

- **Subagents** (included above): 66 requests, 3,869,287 tokens, 3.58 USD (one in session `a5ed2b05`, three audit
  lenses in `9168842f`).
- **The five runs match `cost_usd`** as the others do: runs 1 and 3 to the cent as single runs, runs 2, 4 and 5 as
  the cumulative cost of session `a5ed2b05` (5.9956, 9.5121, 13.2277, 29.9386) plus 3.6795 for the audit session.
  Arm cost = 29.9386 + 3.6795 = 33.6182.
- **1.55 USD of run 5 is not in the transcript.** Claude Code's cost-state for session `a5ed2b05` counts 6,832,487
  cache-read tokens, 8,001 output tokens, 3,256 cache-write tokens and 62 input tokens more than the transcript
  holds. All of it falls in run 5: up to run 4 the transcript sums equal the recorded cumulative cost. In run 5 the
  transcript has 162 `api-request` records and 113 responses with a message id, and 29 `api_error` records; no other
  run has an error record. Run 5 is the one the Mac's idle sleep paused for most of a day (`notes.md`, C-all).
  Reading: requests cut off and billed, then repeated. This is an inference from the counts: the calls without a
  response carry no usage. The script reports this session as a declared residual and still fails on any other
  session that differs by more than 0.05 USD.
- **Compute time.** `elapsed_s` is measured with a clock that stops while the Mac sleeps, so 8.51 h is computing
  time. Wall-clock from start to last API call is 29.16 h, almost all of the difference in run 5 (4,816 s of
  `elapsed_s` against 79,157 s).
- **One record with model `<synthetic>`** in the main transcript: 0 tokens, 0 cost.
- **The spec review** C-all uses was run in C (19/11) and copied: its tokens are counted in C, once.

## Ludovico's interventions and logged time (`interventions.csv`, `interventions_summary.py`)

From each arm's own `logs/interventions.md`, read at the frozen tag. Rows of type `setup` are recorded, not counted.

| Arm | Interventions counted | Minutes logged | What they were |
|---|---:|---:|---|
| A1, A2, A3 | 0 | 0 | headless runs, no log |
| B-try1 | 0 | 0 | 2 setup rows; the interview and the spec approval took place in this session and are not timed in its log |
| B | 2 | 8 | two approvals: the fix after the failed gate (2 min), which audit finding to apply (6 min) |
| C | 3 | 4 | two reviews (Astra's spec findings, 1 min; audit and method findings, 2 min) and one correction (Terra launched early, 1 min) |
| C-all | 0 | 0 | 5 setup rows; by its standing rule no decision of Ludovico enters the arm |

- **The interview and the spec are shared by B, C and C-all** and are in no arm's count. In the transcript of
  B-try1's session Ludovico's first typed message is at 15:05:17 UTC and the "ok" that approved the spec at 16:05:30
  UTC on 17/11: 60 minutes of wall-clock, which is an upper bound on his own time, since it includes the agent's.
- **C's minutes are estimates** written by the control session when the choice was made (`notes.md`, T11).
- **Not in any log:** the time Ludovico spent launching runs, reading the control session's reports and deciding
  outside the arms (for example the rules of C-all and the go-ahead for its continuation on 21/11).
