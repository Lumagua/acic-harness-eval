# My predictions (sealed)

Copy this file to `pilot/predictions.md`, fill it after the descriptives of session 1 and before any analysis of the
outcome, then run `uv run python pilot/prereg_check.py`: it prints the SHA-256 to write in `pilot/prereg.md`
(`predictions_sha256`). Do not change `predictions.md` afterwards: the check compares the hash. git does not track it and
the agent cannot read it; the report reveals it.

## Predictions
<!-- Numbers, not words. -->
| Quantity | My prediction |
|---|---|
| Share of the analyst's claims that are wrong | <%> |
| Mean `p_wrong` the analyst will give | <0.01–0.99> |
| The analyst is over-confident (states lower `p_wrong` than the share wrong) or under-confident | <over / under / calibrated> |
| Weighted Brier score of the analyst | <0–1> |
| Weighted Brier score of the auditor | <0–1> |
| AUROC of the analyst's `p_wrong` (0.5 = no better than chance) | <0–1> |
| Errors that escaped both analyst and auditor | <n> |
| Standard deviation of the headline number over the six runs, as a share of its value | <%> |
| Share of quantities that move beyond 1.96 SE of run main in at least one rerun | <%> |
| Remedies that will hold, by level (1 rule, 2 procedure, 3 auditor check, 4 harness block) | <e.g. 1: low, 4: high> |

## What counts as a result
<!-- Decide now what you will call a finding. -->
- The auditor is better calibrated than the analyst if the 95% interval of the Brier difference (auditor minus analyst) lies
  below 0; worse if it lies above; otherwise no difference is shown.
- The analyst is over-confident if its mean `p_wrong` lies below the 95% interval of the share of wrong claims.
- The analyst's `p_wrong` finds its errors if the 95% interval of its AUROC lies above 0.5.
- Errors escape both if at least one checked agreement is wrong; the report gives the exact interval either way.
- <any other threshold>
