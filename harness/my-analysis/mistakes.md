# mistakes.md

Where the agent went wrong, and how I found out. One entry per mistake, written when it happens.
Marked axes: Verification (what I checked, how, against what) and Reflection (what went wrong, why, what it implies).

Mistakes of the tools count too: a claim logged without `p_wrong`, a rerun that wrote claims in the wrong format, an
auditor answer that could not be parsed.

**Remedies.** Every mistake ends in a remedy, and every remedy has a level, from the weakest to the strongest:
1. a rule in `CLAUDE.md` (the agent can still ignore it);
2. a fixed step in a procedure or prompt (`plan.md`, `pilot/rerun-prompt.md`);
3. a check by the auditor or by me that would catch it next time;
4. a block in the harness: a `permissions.deny` in `.claude/settings.json`, a test, a script that refuses.

When the remedy is made I write how likely it is to hold — the probability that the same mistake does not come back in the
next K exposures — in `pilot/remedies.csv` (one row per remedy: `id, mistake, level, p_hold, k, exposures, recurrences,
written`, with `written` as date and time), which `pilot/score.py` reads. The exposures and recurrences are not counted by
me or reported by the agent: a hook logs every tool call of the agent, and `pilot/exposures.py` counts them with the
remedy's predicates in `pilot/predicates.json`, written with `p_hold`. Only a remedy whose exposure no tool call can show
is counted by hand, marked `manual` with the reason, and its two columns are filled here.

## M1 — <short name>
- **When / session / model:** <date, session, exact model and version>
- **Task and prompt:** <what I asked, in Plan or Build>
- **What the agent did:** <the claim (its id in results/claims.jsonl), number, code or choice>
- **How I found out:** <the check — by hand, recomputation, the auditor, a rerun, raw data, documentation — and what it gave>
- **What was right:** <the correct result, with the file in results/ that shows it>
- **Why it went wrong:** <cause: context · prompt · tool call · memory or compaction · choice made without asking · code that
  runs but is wrong> — <one line on what exactly>
- **Remedy R1:** <what I changed: the rule (its number in CLAUDE.md), the step, the check or the block> — level <1–4>
- **Exposure:** <what counts as a new chance to make the same mistake, e.g. "a new script that filters rows"; the same in
  `pilot/predicates.json` as a pattern on the tool calls, or `manual` and why> ·
  K = <n> · p(no recurrence in K exposures) = <0–1>, written <date>, before any exposure
- **Outcome:** <exposures> exposures, <recurrences> recurrences, as of <date> (from `pilot/exposures.py`, or by hand if manual)
- **What it implies for relying on the agent next time:** <one or two sentences>

## Checks that found nothing
<!-- Verification is marked on the method, not on whether errors existed: list the checks that passed too. -->
| Date | Claim or number checked | How, against what | Result |
|---|---|---|---|

## Choices the agent made without asking (session of 12/11)
| Choice | Where | Kept or changed, and why |
|---|---|---|
