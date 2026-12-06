<!-- model requested: gpt-6-astra (codex exec -m) | 16/11/2026 -->

These are **subjective, design-only forecasts**, frozen without consulting results. The 80% intervals describe plausible **observed study outcomes**, not confidence intervals for my forecasts. “Wrong” means outside that range; a single binary outcome cannot invalidate a probability forecast.

For A, I average each metric across its three runs. For the primary contrast, I average A’s three squared errors within each dataset before comparing with B. Error metrics use valid answers; coverage includes failures as misses. I assume all arms receive equivalent data access and computational resources.

| Quantity | Point prediction | 80% interval | The observed result that would show me wrong |
|---|---:|---:|---|
| A: SATT RMSE, outcome-SD units | 0.160 | 0.085–0.280 | Below 0.085 or above 0.280 |
| B: SATT RMSE | 0.110 | 0.065–0.190 | Below 0.065 or above 0.190 |
| C: SATT RMSE | 0.100 | 0.060–0.175 | Below 0.060 or above 0.175 |
| R-BART: SATT RMSE | 0.085 | 0.050–0.145 | Below 0.050 or above 0.145 |
| R-OLS: SATT RMSE | 0.230 | 0.130–0.380 | Below 0.130 or above 0.380 |
| A: 95% interval coverage | 78% | 58–91% | Below 58% or above 91% |
| B: 95% interval coverage | 89% | 76–96% | Below 76% or above 96% |
| C: 95% interval coverage | 91% | 79–97% | Below 79% or above 97% |
| R-BART: 95% interval coverage | 93% | 84–98% | Below 84% or above 98% |
| R-OLS: 95% interval coverage | 68% | 45–85% | Below 45% or above 85% |
| A: failure rate | 4% | 0–15% | Above 15% |
| B: failure rate | 1% | 0–5% | Above 5% |
| A: PEHE, outcome-SD units | 0.34 | 0.20–0.56 | Below 0.20 or above 0.56 |
| B: PEHE | 0.28 | 0.17–0.46 | Below 0.17 or above 0.46 |
| C: PEHE | 0.26 | 0.16–0.43 | Below 0.16 or above 0.43 |
| R-BART: PEHE | 0.24 | 0.14–0.39 | Below 0.14 or above 0.39 |
| B minus A: mean squared SATT error, SD² units | **−0.0135** | −0.045 to +0.004 | Outside this range; a positive value reverses my directional prediction |
| Probability primary 95% cluster-bootstrap interval excludes zero | **65%** | Binary outcome: excludes or includes | Inclusion contradicts the modal forecast; significant worsening is a stronger contradiction |
| C minus B: SATT RMSE | **−0.010** | −0.035 to +0.015 | Outside this range; an increase reverses my predicted improvement |
| Probability C beats B on SATT RMSE | **70%** | Binary outcome: wins or does not | C failing to improve contradicts the modal forecast |
| C minus B: PEHE | −0.020 | −0.070 to +0.025 | Outside this range |
| Largest SATT-error knob: overlap; one-term/full RMSE ratio | **1.8×** | 1.2–3.0× | Ratio below 1.2 or above 3.0; overlap ranking below third |
| Second SATT-error knob: outcome nonlinearity; exponential/linear RMSE ratio | **1.6×** | 1.1–2.6× | Ratio outside range; linear outcomes consistently hardest |
| Largest PEHE knob: heterogeneity; high/none PEHE ratio | **2.0×** | 1.3–3.5× | Ratio outside range; no heterogeneity ranking hardest |
| Probability any agent run explicitly identifies ACIC 2016 before scoring | **35%** | Binary outcome: recognition or none | Recognition contradicts my modal forecast of none, but does not alone refute 35% |

The scenario ratios refer to pooled agent-arm performance, comparing knob levels while adjusting for the other available design factors. I expect **alignment that increases confounding** next after overlap and outcome nonlinearity for SATT errors. Polynomial/step treatment assignment should hurt less once outcome estimation is flexible. Treatment prevalence should matter chiefly through the number of suitable controls for treated units, rather than having a uniformly harmful direction.

The primary MSE forecast is conditional on **paired valid answers**: failure handling for squared error is unspecified. Counting unanswered datasets as uncovered defines coverage, but does not define their squared error. A fixed failure penalty could materially change this contrast.

Main reasons:  
The harness should chiefly prevent estimand, uncertainty, and implementation mistakes, improving B over A.  
Independent checking should add a smaller gain because C inherits B’s frozen methodological spec.  
A dedicated flexible reference method should remain difficult for agents to beat consistently.  
Limited overlap and nonlinear outcomes should dominate SATT error; heterogeneity should dominate individual-effect error.  
Recognition is plausible from the distinctive dimensions and data structure, but the neutral task card makes it less likely than not.