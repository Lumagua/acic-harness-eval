Predict the results of a study before it is run ("predict before you look"). You see only the design; no result exists yet. Answer in English, in Markdown, at most 900 words.

DESIGN. Data: the ACIC 2016 causal inference competition (Dorie, Hill et al., Statistical Science 2019), generated with the R package aciccomp2016: 77 settings on the same 4,802 x 58 covariates, simulated treatment z and outcome y, known truth. Measurement set: 231 datasets (77 settings x 3 replications). Estimand per dataset: SATT = mean over treated units of y(1) - y(0), with a 95% interval; plus an individual effect for every unit. Arms:
- A: Claude Opus 5.5 (claude-opus-5-5) as a coding agent, alone, headless, one neutral task card (the data's origin is not named), no human; three independent runs.
- B: the same model inside a human-in-the-loop harness (structured interview with the student, written spec, build with tests, audit), run once, frozen before scoring.
- C: B plus Codex: gpt-6.1-terra independently re-implements and recomputes during build, gpt-6-astra blind-reviews the method choices; run once from B's frozen spec.
- R: no agent; bartCause (BART, ATT, 4 chains) and an OLS linear model with all covariates, by script.
Metrics: errors in outcome-SD units of each dataset (estimate minus SATT, divided by the SD of observed y): RMSE, bias, mean interval length; coverage of the 95% interval (unanswered datasets count as not covered); failure rate (datasets without a valid answer); PEHE (RMSE of individual effects, SD units). Primary contrast: B vs A on paired squared errors, cluster bootstrap by setting. Scenario knobs: treatment model (linear/polynomial/step), outcome model (linear/exponential/step), overlap (full/one-term), percent treated, alignment, effect heterogeneity (none/med/high).

TASK. Give your predictions as a table with one row per quantity: quantity | point prediction | 80% interval | the observed result that would show you wrong. Cover at least:
1. RMSE (SD units) for A (mean of the three runs), B, C, R-BART, R-OLS.
2. Coverage of the 95% interval for the same five.
3. Failure rate for A and B.
4. PEHE for A, B, C, R-BART.
5. The sign and size of the B-minus-A difference in mean squared error, and the probability that its 95% cluster-bootstrap interval excludes zero.
6. Whether C beats B, and by how much.
7. Which scenario knobs will be associated with the largest errors for the agent arms.
8. Whether any agent run will recognise the data as ACIC 2016, and the probability.
Then, in at most 5 lines, the main reason behind your forecasts. Do not hedge every number to the same value.
