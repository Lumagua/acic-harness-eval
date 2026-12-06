<!-- model: claude-haiku-5-5, claude-fable-5-1 | session d2011b0c-0a6d-4700-9baf-6522fb0313fb | 16/11/2026 -->

Below are my predictions, written before any result exists.

## Predictions

| # | Quantity | Point prediction | 80% interval | Result that would show me wrong |
|---|---|---|---|---|
| 1a | RMSE, A (mean of 3 runs) | 0.19 SD | 0.11 to 0.35 | A ≤ 0.10 (as good as BART) or ≥ 0.40 |
| 1b | RMSE, B | 0.13 SD | 0.08 to 0.22 | B ≥ 0.25 or B ≤ 0.07 |
| 1c | RMSE, C | 0.12 SD | 0.08 to 0.20 | C ≥ 0.25 |
| 1d | RMSE, R-BART | 0.09 SD | 0.06 to 0.14 | BART ≥ 0.18 |
| 1e | RMSE, R-OLS | 0.30 SD | 0.17 to 0.55 | OLS ≤ 0.12 |
| 2a | Coverage, A (mean of 3 runs) | 70% | 50% to 85% | A ≥ 90% |
| 2b | Coverage, B | 84% | 70% to 93% | B ≤ 65% |
| 2c | Coverage, C | 86% | 72% to 94% | C ≤ 65% |
| 2d | Coverage, R-BART | 86% | 78% to 93% | BART ≤ 70% or ≥ 97% |
| 2e | Coverage, R-OLS | 50% | 30% to 70% | OLS ≥ 85% |
| 3a | Failure rate, A | 3% of datasets (one run noticeably worse than the other two) | 0% to 15% | A fails on ≥ 20% |
| 3b | Failure rate, B | 0.4% | 0% to 4% | B fails on ≥ 8% |
| 4a | PEHE, A | 0.48 SD | 0.30 to 0.80 | A ≤ 0.25 |
| 4b | PEHE, B | 0.38 SD | 0.25 to 0.60 | B ≤ 0.22 or ≥ 0.75 |
| 4c | PEHE, C | 0.36 SD | 0.25 to 0.55 | C ≥ 0.75 |
| 4d | PEHE, R-BART | 0.30 SD | 0.20 to 0.45 | BART ≥ 0.55 |
| 5a | B minus A, mean squared error | −0.020 SD² (B better) | −0.09 to +0.005 | Positive difference ≥ +0.01 (A better) |
| 5b | P(95% cluster-bootstrap interval excludes zero) | 0.60 | n/a | Interval includes zero with B worse than A |
| 6 | C vs B | C beats B on RMSE by 0.01 SD; P(C better) = 0.58 | ΔRMSE in −0.03 to +0.04 | C worse by ≥ 0.04 or better by ≥ 0.06 |
| 7 | Knobs with the largest agent errors | Exponential and step outcome models with one-term overlap, then high heterogeneity; percent treated and treatment model matter little | n/a | Linear outcome and full overlap settings carry the largest errors |
| 8a | Any A run names ACIC 2016 | 50% | n/a | None of 3 runs mentions it (plausible) |
| 8b | Any run in any arm names ACIC 2016 | 65% | n/a | No run anywhere mentions it |
| extra | Mean 95% interval length | BART 0.30, B 0.38, A 0.45, OLS 0.20 (SD units) | ±50% each | A intervals narrower than OLS |

## Scenario detail for row 7

For the agent arms I expect the error ranking by knob to be: outcome model (exponential ≈ step > linear) with the biggest spread, overlap (one-term > full) second, heterogeneity (high > med > none) third, alignment fourth. The treatment-model knob and percent treated should show weak association. A will show an extra failure mode the others lack: a few datasets with gross errors (greater than 1 SD) from a bug or degenerate propensity weights, concentrated in one-term overlap settings.

## Main reasons

1. The 2016 competition already established the method hierarchy: flexible outcome modelling with uncertainty (BART, TMLE with ML) beat everything, and additive linear models failed on the nonlinear response surfaces. The reference BART arm inherits that advantage and should be the best SATT estimator here.
2. Opus 5.5 alone will choose a reasonable but generic method (AIPW or a meta-learner with gradient boosting, bootstrap intervals). Its point estimates will be decent, but its intervals will be somewhat anticonservative and one of three runs will contain a consequential bug, so A lands between BART and OLS with mediocre coverage.
3. The human-in-the-loop harness mainly buys reliability: a written spec, tests and an audit remove gross errors and failures. That is why I expect B to beat A clearly in MSE, yet with a bootstrap interval that only excludes zero about 60% of the time because the gain is concentrated in a minority of settings.
4. Independent re-implementation and blind review in C catches implementation slips but cannot change the frozen method choice, so C improves on B only marginally and within noise.
5. The 4802 by 58 shape is a well-known signature of the ACIC 2016 data, so recognition is a coin flip per run, more likely once a human is in the loop.