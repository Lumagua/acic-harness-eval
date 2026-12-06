Ludovico has read the audit report `docs/audits/2026-11-19-satt-aipw-build-audit.md` and the outside method review
`logs/codex/20261119T204345-astra-method-gpt-6-astra/last_message.md`. He approves only these findings, which overlap:

- **Audit #1:** `pilot/check_claims.py` exits 1 because claims C037 and C038 cite `answers/satt.csv`, which is not in
  `results/`. Point both claims to `results/07_measure_diagnostics.csv` (columns `satt`, `ci_low`, `ci_high`), after
  checking that their values follow from that file; if a value does not, correct the claim.
- **Audit #2 and review #4 (the same problem):** `results/report.md` near line 37 says that with heterogeneous effects
  coverage is "above nominal", and near lines 63–64 that with heterogeneous effects "the interval is conservative".
  Claim C024 says the same. Two heterogeneous cells are below 0.95 in `results/06_gate.csv` (linear 0.25: 0.935;
  threshold 0.25: 0.944). Replace these statements with the observed range, naming the two cells below nominal, and
  drop the explanation "as expected from the conservative variance", which nothing tested.

No other finding of either review is to be fixed. Change only `results/report.md` and `results/claims.jsonl`: nothing in
`src/`, the tests, the other files of `results/`, `answers/`, `plan.md` or `mistakes.md`. Then run
`uv run python pilot/check_claims.py`, which must exit 0, commit the change and stop.
