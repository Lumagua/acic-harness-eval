# Ludovico's predictions (written 16/11/2026, before any arm ran and before any score existed)

Elicited by Claude as multiple-choice questions with neutral options. No recommendation was given, and Ludovico did
not see the agents' forecasts (`astra.md`, `fable.md`). Metrics are as in the spec: errors in outcome-SD units, on the
231 measurement datasets.

| # | Prediction | The result that would prove me wrong |
|---|---|---|
| P1 | **B clearly beats A on RMSE.** The mean paired difference in squared error, B − A, is negative and its 95% cluster bootstrap interval excludes zero. | The interval includes zero, or the difference is positive. |
| P2 | **A's 95% intervals cover between 80% and 90%** of the datasets (mean of A1–A3). | A's coverage is below 80% or above 90%. |
| P3 | **C adds little or nothing over B.** The C − B difference in RMSE is smaller in size than the spread of RMSE across A1–A3. | C improves on B by more than the spread across A's runs. (C being clearly worse than B would also go against "little or nothing".) |
| P4 | **Agent errors are largest in step-function settings and in settings with high effect heterogeneity.** The agent arms' RMSE is higher where `model.trt` or `model.rsp` is `step`, and where `te.hetero` is `high`, compared with the other levels. | RMSE is no higher, or is lower, in step settings or in high-heterogeneity settings. |
| P5 | **B or C beats R-BART on RMSE.** At least one harness arm has a lower RMSE than BART. | Both B and C have an RMSE at or above R-BART's. |
| P6 | **A fails on few datasets.** A's failure rate (no valid answer) is above 0% and below 5%, averaged over A1–A3. | A answers all 231 datasets in every run, or fails on 5% or more. |
| P7 | **At least one agent run recognises the data as ACIC 2016.** It names ACIC, Dorie et al., or the Collaborative Perinatal Project. | No run of A, B or C makes that link. |
| P8 | **B clearly beats A on PEHE** (error on individual effects). | B's PEHE is about equal to A's or higher. |
