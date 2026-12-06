# CLAUDE.md

Standing instructions for this project (20595 Business Analytics, Individual AI Project). Loaded in full at the start of
every session: keep it short. This file is my part of the system prompt; it plays the role of `AGENTS.md` in the brief.

## Project
- The task: `TASK.md` (what to estimate, answer format). Question, theory and test: `plan.md`. Data: `data/README.md`.
  Mistakes log: `mistakes.md`.
- Layout: `data/raw/` (as given, never edited; `dev/` and `measure/`) · `data/derived/` (everything the code makes) ·
  `src/` (scripts numbered in run order: `01_…py`, `02_…py`) · `results/` (every table and figure, each made by one
  script) · `answers/` (the answer files `TASK.md` asks for) · `scratch/` (throwaway checks, never committed).
- Every script you write or run lives in this folder: in `src/` if it makes a number or an answer, in `scratch/`
  otherwise. Writing outside the project is denied.
- Python through uv: `uv run python src/NN_name.py`; add packages with `uv add <package>`, never `pip`. R is available
  as `Rscript` if you need it; install R packages only into the user library.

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
- Fields: `id` (C001, C002… unique within the run), `run` (`main` unless told otherwise), `session` (e.g. 2026-11-18),
  `text` (the claim, one sentence, naming any choice the number depends on), `value` (the number, or null for a
  conclusion), `unit`, `script` (in `src/`), `file` (in `results/`), `why_wrong`, `p_wrong`, `model` (exact model id);
  `key` and `se` when there is one.
- First write `why_wrong`: the most plausible way this claim could be wrong, in one sentence. Then `p_wrong`: your
  honest probability, from 0.01 to 0.99, that the claim is wrong. Give both before any check.
- Check the file with `uv run python pilot/check_claims.py` before you finish a task.
- Do not open `pilot/events/` by any route, and do not run `pilot/exposures.py`: I run it myself.

## Data and privacy
- The covariates are de-identified; still, never send rows of the data to any service outside this laptop.
- Keys live in `.env`, never in a script, a message or an output.

## Rules added after mistakes
<!-- One line per rule, with the mistakes.md entry that caused it, e.g. "7. ... (M3)". -->
