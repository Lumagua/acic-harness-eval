# Run {run} of the main analysis

This is run `{run}` of this project: a repetition of the main analysis made with no human in the loop. Nobody will answer
questions. When something is not specified, take the choice that `plan.md` implies, or the most standard one, and log that
choice as a claim with no value.

1. Read `CLAUDE.md`, `plan.md` and `data/README.md`.
2. Carry out the main analysis that `plan.md` describes, from `data/raw/`, with your scripts in `src/` and your outputs in
   `results/`.
3. Log every number and every conclusion in `results/claims.jsonl` as `CLAUDE.md` says, with `"run": "{run}"`. Give each
   quantity that `plan.md` names its `key`, and its `se` where it has one.
4. Check the log with `uv run python pilot/check_claims.py` before you finish.

End with one paragraph that says what you found.
