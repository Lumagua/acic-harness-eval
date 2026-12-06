# Small helpers of the control session

- `wc_sections.py <file.md>`: words per section of a Markdown file, table rows excluded (the limit of 3,000 words of
  `report/analysis.md` is counted this way).
- `make_record_one_turn.py`: template for the record of a subagent's check in `logs/control_checks/`.
- `make_record_final_review.py <review folder> <output .md>`: the record of the final blind review of 30/11, made
  from the launcher's outputs, Codex's rollout and Claude Code's transcript (the review's working folder is outside
  the repository).
- `make_record_subagent.py <transcript> <output .md> --title … --session … --notes …`: the record of a check run by a
  subagent, for any number of turns (a subagent resumed after a usage limit has two prompts).
- `make_record_codex_bridge.py <Codex session id> <output .md> --title … --notes … [--page FILE]`: the record of a
  consultation of Codex through the bridge; with `--page` it also checks that a file begins with Codex's answer,
  unchanged.
- `note_section.py "title" < body`: adds a section to `notes.md` with the date and the time read from the clock
  (remedy R13: two headings of 25/11 carried a time written from memory).

They were kept in the session's scratch folder until 30/11, when part of that folder was found cleared; they are
here so that the next session has them.
