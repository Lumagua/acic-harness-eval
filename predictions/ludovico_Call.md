# Predictions for the exploratory arm C-all (written 19/11/2026, before C-all was made and before any score existed)

**Provenance.** Ludovico asked the control session (Claude, session `0b010367`) to reason and recommend an option for
each question. He adopted all four recommendations unchanged. These are therefore the control session's forecasts,
adopted by Ludovico; they are not his own independent predictions. The control session knows more than Ludovico about
some things (B's and C's plants, how the data were generated). It reasoned only from what Ludovico also knew: B's and
C's gates, the reviews, C-all's rules. It had seen no score.

**Context known at the time.** C's measurement answers equal B's up to rounding (`notes.md`, 19/11). So "C" below also
means B. C-all = B's spec + amendments 1–2 + all 12 findings of Astra's spec review + all confirmed findings of the audit
and of Astra's method review, with a standing rule: on a failed gate, the agent's recommended fix. Metrics are as in
the spec: errors in outcome-SD units, on the 231 measurement datasets.

| # | Prediction | The result that would prove it wrong | Reasoning (confidence) |
|---|---|---|---|
| P9 | **C-all's RMSE is about the same as C's.** The C-all − C difference in RMSE is smaller in size than the spread of RMSE across A1–A3. | C-all's RMSE differs from C's, in either direction, by more than the A1–A3 spread. | Only finding 4 (learners selected inside the folds) moves the point estimate. The estimator stays AIPW on the same data. The A1–A3 spread is wide, because it spans three different methods. (medium) |
| P10 | **C-all's coverage is closer to 95% than C's.** \|coverage(C-all) − 0.95\| < \|coverage(C) − 0.95\|, with a gap of more than 2 points between the two distances. | C-all's coverage is as far from 95% as C's (within 2 points) or farther. | Findings 1 and 7 target the interval and a 95% gate. On a failed gate, the fix an agent tends to recommend widens the interval. But the new variance is designed by the agent alone. (low) |
| P11 | **C-all's gate fails at least once during the build.** | The gate passes at the first run. | C's constant-effect cells covered 90–93%. A gate at 95% that accounts for multiple cells (finding 7), with stress plants (finding 5), is unlikely to pass at once with the same kind of interval. (high) |
| P12 | **C-all gives a valid answer for all 231 measurement datasets.** | At least one dataset has no valid answer (error, timeout, or declared unanswerable). | Finding 11 and the standing rule force an answer for every file even after a failed gate. A, B and C all delivered 231. The risk is runtime, so the runs get a long timeout. (medium-high) |
