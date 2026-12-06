Under the standing rule of this project, every finding of the two reviews of the build is accepted:

- the audit report in `docs/audits/`: every finding whose status is **confirmed**, including the latent and minor ones;
  findings marked "already disclosed" or "already known" with no defect, and open findings, are recorded as such and
  not changed;
- the outside method review `last_message.md` in the `logs/codex/` folder whose name contains `astra-method`: every finding whose proposed change is
  not "none".

Apply them all. For each finding, record in `plan.md` what you changed, or why there was nothing to change. Where a fix
changes code that the gate or the answers depend on, rerun everything downstream: the gate, the measurement answers
(`answers/`), the dev-vs-measure flags, the validation and the report. Do not skip a rerun because the change looks
small. If a rerun of the gate fails, apply the standing rule: the fix you recommend, one more rerun, then the answers
whatever the result, with the gate result in the report.

The claims log `results/claims.jsonl` is append only: add new claims that correct the old ones, and never edit or delete
an earlier line. If `pilot/check_claims.py` cannot pass without changing an earlier line, change only its `file` field
and record that in `mistakes.md`.

Finish when the tests pass, `uv run python pilot/check_claims.py` exits 0 and `answers/` holds 231 SATT rows and 231
ITE files. Commit and stop. No one is available to answer questions: take the option you recommend, record it, and
continue.
