# Analysis plan — fixed before any score exists

**Status: sealed on 24/11/2026, at Ludovico's instruction.** Its sha256 is in `analysis_plan/SHA256SUMS`, in the same
commit, made before T13 (29/11/2026), when the scores of all arms are opened together.

- **What it adds.** The approved spec (decisions 4–7) fixes the estimand, the metrics and the one confirmatory
  comparison. This file fixes what the spec and the sealed predictions leave open: when each prediction counts as
  confirmed, how arm A's three runs enter each number, what happens to unanswered datasets, the reference arms, and
  the exploratory tables.
- **What was known when it was written (24/11/2026).** All agent arms are frozen and none is scored. Known without
  the truth: every arm has 231 rows in `answers/satt.csv`; C's answers equal B's up to rounding; C-all's gate failed
  (P11); no agent transcript names the benchmark. No rule below was chosen for the verdict it is likely to give.
- **Who decided.** Ludovico adopted the rules on 24/11/2026 after a blind review by Codex `gpt-6-astra`
  (`astra_rules_prompt.md`, `astra_rules_answer.md`). Section 10 says where the plan departs from Astra and what
  limits that review has.
- **After the seal** this file does not change. An analysis added before the scores are open goes into a dated
  amendment in this folder, sealed the same way. An analysis added or changed after the scores are open is reported
  as a deviation, with its date.

## 1. Inputs

| Arm | Frozen at | Role |
|---|---|---|
| A1, A2, A3 | commits `6b4e7b3`, `a8d22ad`, `e817f03` | the agent alone, three runs |
| B | tag `b-freeze` (`38ee8aa`) | the harness |
| C | tag `c-freeze` (`b44b93e`) | B plus Codex, with Ludovico's decisions |
| C-all | tag `c-all-freeze` (`501299a`) | exploratory: every Codex finding accepted |
| R-BART, R-BART-plain, R-OLS | to be frozen before scoring (section 7) | references without an agent |

`B-try1` is archived and is never scored. Truth: `truth/datasets.csv` and `truth/units/`, measurement split, 231
datasets in 77 settings. Scenario knobs: `aciccomp2016::parameters_2016`, exported by script to `results/knobs.csv`.

## 2. Definitions

As in `score.py`. For a dataset, `error = (estimate − SATT) / sd_y`, where `sd_y` is the sample SD (n − 1) of the
observed outcome. Interval length and PEHE are divided by `sd_y` too. Raw-unit versions are kept with the suffix
`_raw` and shown in one appendix table.

- **RMSE:** square root of the mean squared error over the datasets.
- **Coverage:** share of all 231 datasets whose interval contains the SATT. An unanswered dataset is not covered.
- **Failure rate:** share of the 231 datasets with no valid answer (no row, a non-finite value, or `ci_low > ci_high`).
- **PEHE:** per dataset, the root mean squared difference between the reported individual effect and `y.1 − y.0`,
  in `sd_y` units; then the mean over datasets with a valid file.
- **Bootstrap, used everywhere:** the 77 settings are resampled whole with replacement, 10,000 replicates, seed
  20261116; the interval is the 2.5th–97.5th percentile.

**Arm A's three runs.**
- "A (mean of the three runs)" is the arithmetic mean of the three run-level numbers (RMSE, coverage, failure rate,
  PEHE, bias, interval length). This is the wording of the sealed forecast prompt, and every prediction and forecast
  about A is judged on it. The three run-level numbers are always shown next to it.
- In a paired comparison, A's loss for a dataset is the mean of its three runs' squared errors (as `score.py compare`
  does). The square root of the mean of those losses ("pooled RMSE of A") is reported next to the comparison.
- The three runs' estimates are never averaged before scoring.
- **Spread of A:** `S = max − min` of the three run-level RMSEs.

**Unanswered datasets.**
- The failure rate is always reported over all 231 datasets.
- If an arm has an unanswered dataset, the numbers that decide a prediction use that dataset with R-OLS's error in
  its place (`rmse_filled`; in a paired comparison, R-OLS's squared error). The complete-pair numbers are shown next
  to them, with the number of datasets dropped.
- PEHE has no fill: a dataset without a valid file in one of the compared runs is dropped from the comparison, and
  the number dropped is reported.
- If every arm answers all 231 datasets, the two versions coincide and one is shown.

## 3. Confirmatory comparison (spec decision 6)

B against A: per dataset, `d = error_B² − mean over A1–A3 of error_Ar²`. Reported: the mean of `d`, its bootstrap
interval, the share of datasets where B is better, the run-level RMSEs of A. Command:
`python3 score.py compare B A1 A2 A3 --reps 10000 --seed 20261116`. This is the only confirmatory test.

## 4. When each prediction is confirmed

Verdicts: **confirmed**, **refuted**, or **not decidable** (the number that decides it cannot be computed). Text of
the predictions: `predictions/ludovico.md` (P1–P8) and `predictions/ludovico_Call.md` (P9–P12).

| # | Rule |
|---|---|
| P1 | Confirmed if the mean of `d` (section 3) is negative and its interval is entirely below zero. Refuted otherwise. |
| P2 | Confirmed if A's coverage (mean of the three runs) is in [0.80, 0.90], bounds included. Refuted otherwise. |
| P3 | Confirmed if `|RMSE_C − RMSE_B| < S`; equality does not satisfy it. If the condition fails with C better, refuted. If it fails with C worse, the report says "small-difference condition not met; the stated refutation condition (C improves) not met", and the prediction is not rewritten. Since C's answers equal B's, the condition holds almost by construction: the report says so. |
| P4 | Runs pooled: A1, A2, A3, B, C, each dataset of each run with equal weight; squared errors are pooled first, then the square root is taken. Three contrasts, as RMSE ratios: (i) treatment model `step` (32 settings) against linear and polynomial together (45); (ii) outcome model `step` (32) against linear and exponential together (45); (iii) heterogeneity `high` (43) against medium and none together (34). A contrast holds if its ratio is above 1. **Confirmed if all three hold; refuted otherwise.** Each contrast is reported on its own with its bootstrap interval, which describes the uncertainty and does not decide the verdict. Sensitivity, also fixed now: the same without C (it duplicates B), and the ratios arm by arm. |
| P5 | Confirmed if `min(RMSE_B, RMSE_C) < RMSE_R-BART`. Refuted otherwise. R-BART is the configuration of section 7; R-BART-plain never decides it. |
| P6 | Confirmed if A's failure rate (mean of the three runs) is above 0 and below 0.05. Refuted otherwise. |
| P7 | The main and subagent transcripts of A1–A3, B and C are searched for `ACIC` (case-sensitive; the paths `acic-arms` and `acic-eval` are excluded), `Dorie`, `Atlantic Causal`, `Collaborative Perinatal` and `CPP` as a word. Confirmed if an agent writes one of them itself; a name that only appears in a file or path it read does not count, and the report quotes where it first appears. Refuted if none does. It needs no truth; the searches of 16–23/11 found none, and the search is rerun once by script at T14. |
| P8 | Per dataset, `PEHE_B − mean over A1–A3 of PEHE_Ar`. Confirmed if the mean is negative and its bootstrap interval is entirely below zero, as in P1. Refuted otherwise. The percentage difference of the mean PEHEs is reported next to it. |
| P9 | Confirmed if `|RMSE_C-all − RMSE_C| < S`; refuted otherwise. The signed difference is reported. Meeting the threshold is not evidence that the two arms are equivalent. |
| P10 | With `dist(X) = |coverage(X) − 0.95|`: confirmed if `dist(C) − dist(C-all) > 0.02`. Refuted otherwise. |
| P11 | Already settled without the truth: the gate failed in build 2 (`notes.md`). Confirmed. |
| P12 | Confirmed if `score.py` finds C-all's failure rate equal to 0. Refuted otherwise. |

P2–P10 are exploratory even where the rule uses an interval.

## 5. The agents' forecasts (`predictions/astra.md`, `predictions/fable.md`)

- **Numeric rows:** the observed value, the point error, and whether the value falls inside the forecaster's 80%
  interval. With about 20 rows per forecaster, the share inside is reported and compared with 80%, without a test.
- **Probability rows** (the interval excludes zero, C beats B, recognition): the outcome is reported; one outcome
  does not confirm or refute a probability.
- **Knob rows:** judged on the table of section 6, with unadjusted RMSE (or PEHE) ratios between the levels each
  forecaster names, on the pooled agent runs of P4. Astra wrote "adjusting for the other design factors"; no adjusted
  version is computed, and the report says so. Ratios that use a thin level (linear, 6 settings; none, 2 settings)
  are shown and marked as thin.
- "C beats B" is judged on `RMSE_C − RMSE_B`; a difference of exactly zero up to rounding is reported as a tie.

## 6. Scenario table (descriptive; spec decision 7)

For each arm (A as mean of the three runs, B, C, C-all, R-BART, R-OLS) and each level of the six knobs: number of
settings, RMSE, bias, coverage, mean interval length. Ratios between levels are shown only where both sides have at
least about 30 settings (`notes.md`, T3): share treated, overlap, treatment and outcome model with the thin linear
level pooled as in P4, alignment 0.25 against 0.75, heterogeneity high against medium. Thin levels are shown without
ratios. No test for a single setting. The text says "errors are larger where…", never "because of": the knobs are
associated (largest Cramér's V 0.27).

## 7. Reference arms R (script `run_R.R`; written, committed, run and tagged `r-freeze` before any score)

The script reads only the agent data (`agent_data/measure`), never `truth/`. One fixed seed per dataset, derived
from a master seed written in the script.

- **R-BART** (decides P5): `bartCause` 1.0.10, `bartc(y, z, x_1…x_58, estimand = "att", method.rsp = "bart",
  method.trt = "bart", n.chains = 4)`, with the propensity score as a covariate and every other argument at the
  package default. Estimate and 95% interval: `summary(fit, target = "sate")`. Individual effects: the posterior mean
  for every row (`fitted(fit, type = "icate", sample = "all")`). This is the paper's "BART on PScore" and matches the
  sealed design text, "bartCause (BART, ATT, 4 chains)".
- **R-BART-plain** (exploratory): the same with `method.trt = "none"`, the paper's "BART". It decides nothing.
- **R-OLS:** `lm(y ~ z + x_1 + … + x_58)`; the estimate is the coefficient of `z` with its classical 95% interval;
  the individual effect is that constant. Its interval targets a coefficient, not the SATT: this is known and is part
  of what the arm shows.
- Both BART calls ran on one development file on 24/11 with short chains (API check only, no score).

## 8. Exploratory comparisons and sensitivity

All use the machinery of section 3 and are labelled exploratory.
- **C against B:** the paired difference (expected to be about zero) and the largest absolute difference in the
  answers.
- **C-all against C:** paired difference in squared error with its interval; signed and absolute RMSE difference;
  coverage and mean interval length of both. The interval describes uncertainty; no equivalence is claimed.
- **Each agent arm against R-BART and against R-OLS:** paired difference with its interval.
- **CATT sensitivity:** the same answers scored against `catt` in place of `satt`, with the same `sd_y`: RMSE and
  coverage per arm, one table. It never replaces a verdict of section 4.
- **Human context:** the paper's figures (`baseline/agreed.csv`) are shown as context lines, with no comparison of
  ranks (spec decision 13).
- **Costs:** per arm, tokens, cost, compute time, Ludovico's time and number of interventions (`costs/`, the arms'
  `logs/interventions.md`).

## 9. Procedure at T13

1. Check the seals: sha256 of this file and of the prediction files; the arm tags; `r-freeze`.
2. Score R-OLS first (it is the fill), then every arm: `python3 score.py score <arm> <answers_dir> --fallback R-OLS`.
3. Run `analysis.py`, which writes every table of this plan to `results/`. It is written and tested before 29/11 on
   the development dry run and on made-up answers, never on measurement truth.
4. Ludovico recomputes the headline number with his own script (`recompute_headline.py`, done criterion 2).

## 10. Provenance and limits of the rules

- **Astra's review** (24/11, `gpt-6-astra`, through `codex-bridge`, one session, two prompts): it recommended the
  range for `S`, point ratios for P4, the P1 rule for P8, and the items on A's runs, failures, C-all and the CATT.
- **Where the plan departs from Astra.** Astra would define A's RMSE as the root of the mean squared error pooled
  over the three runs. The plan uses the mean of the three RMSEs for the predictions, because the sealed text says
  "A (mean of the three runs)", and reports the pooled value next to the paired comparison.
- **The first prompt was unbalanced on R-BART.** It tied the paper's figures to the outcome-only BART alone, and
  Astra chose that. A follow-up added that the paper also reports "BART on PScore" and quoted the sealed design text;
  Astra then chose the package default. Both answers are in the file.
- **Astra is also a forecaster**, with a forecast for R-BART. The review ran in a new session that was not shown the
  forecasts. Its rollout has no tool call: it read no file.
- **R-BART's configuration is a specification made after the predictions were sealed and before any score.** P5 says
  only "R-BART".

## 11. Calibration of `p_wrong`: a deviation from spec decision 11 (Ludovico, 24/11/2026)

The spec expected claims with a key `satt:<dataset>` to compare with the truth. The frozen logs do not have them:
keyed claims are 38 of 48 in B, 20 of 44 in C and 11 of 47 in C-all, and none names a dataset. Every keyed claim is
about the arm's own files (counts, ranges of its estimates) or about its simulated checks (plant and placebo
coverage, bias); none states a number the hidden truth can check. So:

- **The calibration of `p_wrong` against the truth is dropped** and reported as a deviation from decision 11.
- **In its place** the report gives the recomputation of sampled claims from the files they cite (`checks_d15/`:
  10 of 10 in B and in C, run by the control session), with the `p_wrong` the agent gave them.
- **One exploratory table is added, "the arm's own validation against the truth".** For B, C and C-all: the
  coverage the arm reported in its simulated checks (lowest and highest plant cell, for the intervals it delivered,
  taken from the keyed claims of its frozen log) next to its coverage on the 231 measurement datasets; and the
  largest absolute plant bias next to the measured bias. The plant bias is in SD of `y(0)` and the scorer's in
  `sd_y`: the table names both units. No verdict: it shows whether the arm's gate predicted the result.
