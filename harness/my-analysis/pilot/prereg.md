# Pre-registration of the pilot

Written after the descriptives of session 1 and **before any analysis of the outcome**. Commit it, then cite the commit hash
in the report: `uv run python pilot/prereg_check.py` checks that nothing is left to fill and prints the hash. After the
commit, do not edit what is above "Amendments": changes go there, dated, with the reason.

**My predictions are sealed, not written here.** They go in `pilot/predictions.md` (a copy of
`pilot/predictions.template.md`), which git never tracks and the sandbox does not let the agent read; this file commits
only their SHA-256 (`predictions_sha256` below). The report reveals the predictions, and anyone can check the hash. Why: a
tracked file can be read with `git show` even where the sandbox denies it, and the predictions are about the analyst.

## Fixed parameters
<!-- Read by the pilot scripts: keep the "- name: value" form. -->
- seed: <a number drawn now, e.g. uv run python -c "import secrets; print(secrets.randbelow(10**6))">
- headline_key: <the key, from plan.md, of the one number the report is about>
- predictions_sha256: <printed by uv run python pilot/prereg_check.py once pilot/predictions.md is filled>
- doubt_threshold: 0.3
- min_sample: 10
- planted: 10
- min_labelled: 30
- remedy_prior: 1 1
- default_k: 3

`seed` fixes which agreements are checked by hand (`pilot/sample_truth.py`), at least `min_sample` of them or all if fewer. Agreements to which the auditor itself gives
`p_wrong` ≥ `doubt_threshold` are all checked by hand. Below `min_labelled` hand-checked claims with a known truth, the
pilot's measures are descriptive only. `remedy_prior` is the Beta prior of the hold rate of a remedy, the same for every
level. `default_k` is the number of exposures after which a remedy with no recurrence counts as held, unless its card sets
another. `planted` is the number of the analyst's claims that `pilot/plant.py` copies with a changed number, to measure the
auditor on errors known in advance.

## Question and the result that would prove me wrong
<!-- Copied from plan.md at this commit, word for word. -->
<question>

<falsifying result>

## What the data looked like when this was written
<!-- The end output of session 1: rows, columns, missing values, and the three claims checked by hand. -->
<descriptives>

| Claim of the agent | How I checked it | Result |
|---|---|---|
| <claim 1> | <check> | <result> |
| <claim 2> | <check> | <result> |
| <claim 3> | <check> | <result> |

## The pilot
- **Analyst:** Claude Code, `claude-opus-5-5`, interactive session in this folder started with `./analyst`, which loads
  only the project's context: no user settings, hooks, plugins or skills, no MCP servers or connectors, and not my global
  `CLAUDE.md` (`claudeMdExcludes`); `pilot/exposures.py --check` confirms it from each session's transcript. The reruns
  use the same flags and the same tools (no Glob or Grep, which an interactive session lacks). With `CLAUDE.md` and the sandbox of
  `.claude/settings.json`; every claim in `results/claims.jsonl` with `why_wrong` and then `p_wrong` (0.01–0.99), written
  before any check.
- **Auditor:** `pilot/audit.py`, `claude-sonnet-5-5`, headless, `--safe-mode`, read-only, never sees the analyst's
  `p_wrong` or `why_wrong`. Stage 1 recomputes every claim in a folder that holds only the raw data, `data/README.md` and
  `plan.md` (verdict, value, its own `p_wrong`); stage 2, on disagreements only, reads the analyst's code to find the cause.
  The strata and the scores use stage 1. `--safe-mode` also turns hooks off: the auditor's calls are not in the event log.
- **Hand truth:** every disagreement, every unverifiable claim, the headline number, every agreement the auditor doubts
  (`doubt_threshold`), and a simple random sample of about 20% of the other agreements drawn with the seed above; filled
  blind to the auditor's verdict (`pilot/sample_truth.py`); `unknown` when even by hand the claim cannot be settled.
- **Planted errors:** after the main run, `pilot/plant.py` copies `planted` claims with their number changed (seed above),
  adds the wrong claims I write by hand in `pilot/planted/manual.jsonl` (a causal overclaim, a wrong definition), and mixes
  them with as many unchanged claims; the auditor checks this set in a separate run. Why: if the analyst makes few errors,
  the auditor's recall on the hand truth cannot be measured.
- **Reruns:** five headless repetitions of the main analysis (`pilot/rerun.py`), from the commit of this file, same prompt.
  Each copy keeps the scripts and results of session 1 committed with this file, and starts with an empty claims log: the
  reruns measure how much the main analysis varies, not the cleaning and descriptives of session 1.
- **Remedies:** a card in `mistakes.md` and a row in `pilot/remedies.csv` for every mistake, with `p_hold` written when the
  remedy is made, and in `pilot/predicates.json` its exposure and recurrence as patterns on the agent's tool calls.
- **Event log:** the hook `pilot/log_event.py` (`.claude/settings.json`) writes one line per tool call of the analyst,
  main session and reruns alike, to `pilot/events/events.jsonl`, which the analyst can neither read nor write. Exposures
  and recurrences are counted on it by `pilot/exposures.py` from the time each remedy was made, never from the agent's
  reports; calls refused by `permissions.deny` fire no hook and are taken from the session transcript. A remedy whose
  exposure no tool call can show is counted by hand and marked `manual` with the reason, never dropped. The same patterns
  counted on the reruns, which run without the remedies, are reported as a baseline.
- **Measures:** `pilot/score.py`. Primary: (1) the difference in weighted Brier score between auditor and analyst
  (bootstrap interval); (2) the errors that escaped both, as a count with its exact interval (Clopper–Pearson on the
  agreement sample, plus the agreements checked in full). Secondary: weighted AUROC and Brier skill score of each, mean
  `p_wrong` next to the share wrong, the analyst's reliability table, the auditor's recall and precision (exact intervals,
  Manski bounds for unknown truths), its recall on the planted errors and false alarms on their controls (exact intervals), the dispersion of the headline number and the share of quantities beyond 1.96 SE of
  run main over the reruns, the remedies' Brier score and posterior by level (with the number counted by hand).

## Amendments
<!-- Date, what changed, why. Nothing above this line changes after the commit. -->
