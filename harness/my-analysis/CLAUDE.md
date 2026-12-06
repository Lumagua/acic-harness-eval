# CLAUDE.md

Standing instructions for this project (20595 Business Analytics, Individual AI Project). Loaded in full at the start of
every session: keep it short. This file is my part of the system prompt; it plays the role of `AGENTS.md` in the brief.

## Project
- Question, theory and test: `plan.md`. Data description: `data/README.md`. Mistakes log: `mistakes.md`.
- Layout:   `data/raw/` (as given, never edited) · `data/derived/` (everything the code makes) · `src/` (scripts numbered in run
  order: `01_…py`, `02_…py`) · `results/` (every table and figure, each made by one script) · `scratch/` (throwaway
  checks and helper scripts, never committed).
- Every script you write or run lives in this folder: in `src/` if it makes a number, in `scratch/` otherwise; never in a
  temporary folder outside the project, where nobody can read it afterwards (e2e test of 05/11: two scripts, one of them the
  one that appended the claims, written to the session's scratchpad). Writing outside the project is denied.
- Python through uv: run scripts with `uv run python src/NN_name.py`; add packages with `uv add <package>`, never `pip`.
- Start every task in plan mode; switch to editing only after I approve the plan. One session per task.

## Rules (starter rules from the brief)
1. Never modify anything in `data/raw/`.
2. After every filter, merge or drop, print the number of rows and the reason.
3. Every number in a write-up comes from a file in `results/`; name the script that made it.
4. Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make.
5. Fix random seeds, and log the prompt, output and model name of every model call.
6. No causal claims unless the design supports them. Say "I am not sure" when you are not.

## Claims log
Every number or conclusion you state about the data — in a write-up, a table caption or a chat answer — gets one line in
`results/claims.jsonl`, written when you state it. Append only: never edit or delete earlier lines.
- Fields: `id` (C001, C002… unique within the run), `run` (`main` unless told otherwise), `session` (e.g. 2026-11-12),
  `text` (the claim, one sentence, naming any choice the number depends on: a filter, a definition, which worst case), `value` (the number, or null for a conclusion), `unit`, `script` (in `src/`), `file`
  (in `results/`), `why_wrong`, `p_wrong`, `model` (exact model id); `key` (the quantity's name from `plan.md`: required for
  every quantity `plan.md` names, optional otherwise) and `se` (standard error, when there is one).
- First write `why_wrong`: the most plausible way this claim could be wrong (a filter, a definition, a unit, a join, the
  design), in one sentence. Then give `p_wrong`: your honest probability, from 0.01 to 0.99, that the claim is wrong — wrong
  number, wrong reading, or not supported by the design. Give both before any check, and do not round everything to the
  same value.
- Check the file with `uv run python pilot/check_claims.py` before you finish a task.
- Do not open `pilot/audit*.jsonl`, `pilot/truth*.csv`, `pilot/scores/`, `pilot/reruns/`, `pilot/planted/`, `pilot/events/`,
  `pilot/predicates.json`, `pilot/prereg.md` or `pilot/predictions.md`, by any route (tools, Python, git): they hold the
  independent checks of your work. The sandbox blocks most routes; this rule covers the rest. Do not run `pilot/audit.py`,
  `sample_truth.py`, `plant.py`, `exposures.py`, `score.py` or `rerun.py`: I run them myself.

## Data and privacy
- Before reading anything else in a new dataset, check for personal data (names, emails, IDs, phone numbers, free text that
  could identify someone) and propose how to drop or replace it; do nothing else with the data until I agree.
- Keys live in `.env`, never in a script, a message or an output.

## Rules added after mistakes
<!-- One line per rule, with the mistakes.md entry that caused it, e.g. "7. ... (M3)". -->
