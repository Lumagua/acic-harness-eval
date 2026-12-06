Ludovico has read the audit report `docs/audits/2026-11-18-satt-aipw-build-audit.md`. Of its 13 findings he approves
only #1: reword `results/report.md` where it calls the interval "slightly conservative for the SATT" (line 20) and the
large-effect sentence near line 89, so that both match `results/06c_gate_pooled.csv` and the report's own lines 50-53.
No other finding is to be fixed. Change only `results/report.md`: nothing in `src/`, the tests, the other files of
`results/`, `answers/`, `plan.md` or `mistakes.md`. Commit the change and stop.
