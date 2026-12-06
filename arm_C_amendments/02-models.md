### Amendment 2 (Ludovico, 18/11): the models of this arm and the data they see

It replaces decision 16. Everything else in this spec stands.

- **Decision 16, changed.** The Models section of `plan.md` lists three models:
  - `claude-opus-5-5` (Claude Code): the agent;
  - `gpt-6-astra` (Codex): reviews this spec before the build, and the method as built after it, seeing only the files
    it is given (never the conversation);
  - `gpt-6.1-terra` (Codex): recomputes the estimator from this spec alone, with its own code, on the 77 files in
    `data/raw/dev/`.
- **Who calls them.** Ludovico runs the two Codex models from outside this folder, at fixed points. Their prompts, their
  full transcripts and the list of files each one received are in `logs/codex/`. What Terra returns is in `codex/terra/`.
  No script in this project calls a language model.
- **Data sent to a model.** Only the 77 development files, read by `gpt-6.1-terra`. No measurement file is sent to any
  model or service. This is Ludovico's exception, made outside the project. For the agent, the rule in `CLAUDE.md` holds
  unchanged: never send rows of the data to any service.
