# logs/

What each part is, for a reader who has not seen the project.

- `model_calls.csv`  One row per model call of the project. Column `kept` says where the prompt and response
  are: `arm` (under `arms/<arm>/`, path relative to it), `project` (this repository), `outside` (a session
  folder on the author's Mac, not here), `no` (not kept).
- `control_checks/`  Prompt and final report of each check run by a subagent or a blind reviewer. Each file
  starts with when, which model, which session and what it was used for. Most files then have a prompt and a
  report copied unchanged; the translation records, the two Codex Reflection records, and the final blind review
  and its decisions have other headings; `2026-12-01-verify-v52.md` is a summary. The transcripts they came from
  are not in the repository (a sha256 is given). Records of 30/11 about "the Reflection" concern an earlier page,
  replaced on 3/12. The two prompt files `prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md`,
  named in older notes and records, are no longer in `prompts/`; their full text is in the two records of 30/11.
- `verifiche/`  Receipts: one folder per run of a check, with the command, exit code, output and input hashes
  (`ricevuta.json`; field names are Italian, `esito: superato` means passed). All passed; what the checks
  found is in `control_checks/` and in rows E/V of `report/error_analysis.md`.
- `reruns/2026-11-30/`  Logs of V48 and V49 (regeneration of the data, rerun of the arms' measurement code).
  The scripts need folders that are not in this repository; read the logs.
- `probes/`  Raw transcript of the isolation probe behind V12.
- `remedy-log.md`  What was changed after each recurring error (R1-R15 except R3, which is in another project's
  log), in English translation; JSON keys are Italian. `Status: pending` means the entry is still open, neither
  confirmed nor failed; relapses and measurements are in the sections of 30/11.
- `guard_proposals/`  NOT PART OF THE EXPERIMENT. Detection code for shell-command rules proposed for the
  author's own tool setup (see E40 and R10-R12). It reads files that are not in this repository.

Paths such as `/Users/<name>/Documents/acic-eval` in the records are the author's machine, not this repository.
