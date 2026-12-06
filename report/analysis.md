# Analysis

**In short.** *Question:* does a harness around an AI agent make the causal estimate it builds more accurate? *Test:*
231 simulated datasets with a known true effect and, by construction, no unmeasured confounding; the agent alone (A, three runs), in the harness (B), with a second lab, Codex, reviewing (C, C-all), and a script with no agent as the reference (R-BART). *Result:* the test does not show it.
B against A, the one confirmatory comparison, whose prediction was sealed before the first run, does not separate them (RMSE 0.021 against 0.018; the paired interval
includes zero): the prediction that B would clearly win is refuted. Neither A (its three runs pooled), B, C nor C-all is separated from R-BART on squared error, which is not proof that they are equal. The arms differ in their intervals: those of one run of A held the true
effect in 79.7% of the datasets, against 95.7% or more for the other agent arms, and no check run before the scores
showed which run. *Use:* section 4 lists five checks to ask of an agent.

What was written before the scores and what after: the last paragraph, "How this document was written".

E, V and L numbers point to rows of `error_analysis.md` (errors, checks, limits); T numbers to sections of `notes.md`.

| Word | Meaning here |
|---|---|
| arm | one way of producing the answers: A, B, C, C-all, or a reference R |
| harness | the workflow that B, C and C-all ran in: an interview, a written spec, a build with a check fixed in advance, and an audit, with a person answering and approving |
| second lab | Codex: models of another family than the analyst's, which in C and C-all review the spec and the method and re-implement the computation |
| the truth | the true effect of each dataset, known to the simulation and kept where no arm could read it; the scores were opened on 26/11 |
| RMSE | root mean squared error of the estimates over the 231 datasets, in outcome-SD units: lower is better |
| coverage | the share of datasets whose 95% interval holds the true effect: a sound interval gives about 95% |
| paired | compared dataset by dataset |
| sealed | committed, with its sha256, before the event it must precede |
| frozen | fixed by a git tag or commit |
| planted data, cell | development files with a known effect added, used by an arm to check itself; a cell is one shape and size of planted effect |
| control session | a Claude Code session that worked on the evaluator at Ludovico's request, outside every arm |
| BART, AIPW | two standard estimators: a Bayesian ensemble of regression trees, and a doubly robust estimator that combines an outcome model and a treatment model |

## 1. Question and theory

**The question.** How far can one trust a causal estimate that an AI agent built? This project gives one narrow answer
to it: how accurate are frozen pipelines, built in three different ways, at estimating the average effect on the
treated in data whose true effect is known (`docs/design/design-spec.md`, Goal).

The three ways are the arms of the experiment: **A**, the agent alone, from one prompt; **B**, the same agent inside a
harness (an interview, a written spec, a build with a check fixed in advance, an audit), with Ludovico answering and
approving; **C**, as B, with models of another family (Codex) re-implementing the computation and reviewing the
method. Three reference arms, **R**, use no agent: BART with and without the propensity score, and linear regression, run by script on the same data.

**Why this data.** The data are of the kind used in the 2016 Atlantic Causal Inference Conference competition
(Dorie et al. 2019), generated locally. The truth is exact for every dataset, it changes with the seed and so cannot
be recalled from memory, and estimating it well takes a seriously trained model (design spec, decision 1).

**The theory, fixed before any arm ran.** On 16/11/2026 Ludovico chose eight predictions, answering multiple-choice
questions that Claude put to him with neutral options and no recommendation. Each carries the result that would prove
it wrong. They were sealed in a commit before the first run (`predictions/ludovico.md`; `error_analysis.md`, V15).
The file records what he expected, not his reasons.

| # | Prediction | Refuted if |
|---|---|---|
| P1 | B clearly beats A on RMSE | the interval of the paired difference includes zero, or the difference is positive |
| P2 | A's 95% intervals cover between 80% and 90% of the datasets | coverage is below 80% or above 90% |
| P3 | C adds little or nothing over B | C improves on B by more than the spread across A's three runs. C clearly worse than B would also go against it; the sealed rules report that case as "condition not met", not as refuted |
| P4 | errors are largest in step-function settings and with high effect heterogeneity | RMSE is no higher, or is lower, in step settings or in high-heterogeneity settings |
| P5 | B or C beats the BART reference on RMSE | both are at or above it |
| P6 | A fails on few datasets: more than 0%, less than 5% | A answers every dataset in every run, or fails on 5% or more |
| P7 | at least one agent run recognizes the data | no run of A, B or C names the benchmark, its authors or the source of the covariates |
| P8 | B clearly beats A on the error of individual effects (PEHE) | B's PEHE is about equal to A's or higher |

Two models, Codex `gpt-6-astra` and Claude `claude-fable-5-1`, forecast the same results from the design alone, in
files sealed in the same commit; Ludovico did not see them before giving his own (`predictions/astra.md`,
`predictions/fable.md`). P9–P12 concern the exploratory arm C-all. They are forecasts of the control session, which
Ludovico adopted unchanged; they were sealed on 19/11, before C-all was made and when A, B and C already existed
(`predictions/ludovico_Call.md`).

| # | Prediction | Refuted if |
|---|---|---|
| P9 | C-all's RMSE is about the same as C's | it differs from C's, in either direction, by more than the spread across A's three runs |
| P10 | C-all's coverage is closer to 95% than C's, by more than 2 points | it is as far from 95% as C's, within 2 points, or farther |
| P11 | C-all's own check fails at least once during the build | it passes at the first run (settled during the build, without the truth) |
| P12 | C-all gives a valid answer for all 231 datasets | at least one dataset has no valid answer |

**One confirmatory test.** Only P1 is confirmatory: B against A, paired by dataset. Every other comparison is
exploratory and is labelled so (design spec, decision 6; analysis plan, sections 3 and 4). The rules that decide each
prediction were sealed on 24/11: before any score, but after every agent arm was frozen, when it was known that C's
answers equal B's and that C-all's check had failed (`error_analysis.md`, V15, V16).

## 2. Data and design

**Data.** `generate.R` builds the datasets with the R package `aciccomp2016`. Each has the same 4,802 rows and 58
covariates, taken from the Collaborative Perinatal Project and de-identified at the source; treatment and outcome are
simulated. There are 77 simulation settings. One seed per setting gives 77 development datasets, and three more give
the 231 measurement datasets (`notes.md`, T2 and T3; `seeds.json`). In outcome-SD units the true effect in the 231 measurement datasets has median 0.668 and interquartile range 0.552–0.763, against 0.68 and 0.57–0.79 in the paper (`error_analysis.md`, V2).

In the generator the treatment depends only on these covariates: ignorability holds throughout and overlap is
enforced for the treated (Dorie et al. 2019, section 4.1), and the task sheet tells the agent to assume no unmeasured
confounding. The experiment tests estimation with identification granted. Development and measurement datasets share
rows and settings; only the seed differs.

The settings differ in six parameters of the generator; some levels are thin and the parameters are mildly
associated, so the analysis by setting is descriptive (`notes.md`, T3).

**The task.** Every arm received the same sheet (`TASK.md`). It describes observational data with a binary treatment
and does not name the benchmark. It asks, for each measurement dataset, for the sample average treatment effect on the
treated (SATT), a 95% interval for it, and an effect for every unit. The agent's files hold
the covariates, `z` and `y`, and no truth column (`error_analysis.md`, V3).

**The arms.** All agent arms use the same analyst model, Claude Opus 5.5.

| Arm | How it was made | What it built |
|---|---|---|
| A1, A2, A3 | three independent runs of the same prompt with no person in the loop, 16/11 | each chose BART with the propensity score as a covariate: A1 as it is; A2 with a doubly robust estimate on top and the wider of two intervals; A3 with a widened interval. Individual effects: in A1 and A3 the difference of the two predicted mean outcomes; in A2 the observed outcome minus the predicted other one (each arm's `results/report.md`) |
| B | the harness: interview, spec, build, audit; 17–18/11. The interview and the approved spec are those of `B-try1`, from which B was built again | cross-fitted AIPW for the effect on the treated, with gradient boosting. Individual effects: the difference of two boosted regressions, one fitted on the treated and one on the controls (`arms/B/results/report.md`) |
| B-try1 | a first attempt at B, 17/11, in which the build and audit steps never ran | archived and never scored (`error_analysis.md`, E17) |
| C | B's frozen spec plus Codex: a blind review of the spec and of the method, and an independent re-implementation; 19/11 | the same estimator as B |
| C-all | exploratory, decided on 19/11: as C, with every Codex finding accepted by a fixed rule; 19–22/11 | cross-fitted AIPW as in C, but with each nuisance learner chosen inside the folds (boosting or a penalized linear model), a new variance formula, a stricter check, and intervals widened after that check failed (`arms/C-all/results/report.md`) |
| R-BART, R-BART-plain, R-OLS | scripts, no agent; run and frozen on 24/11 | BART with the propensity score (`bartCause`); BART without it; linear regression. R-BART's configuration (effect on the treated, BART for both models, 4 chains, every other argument at the package default) was fixed on 24/11: after the predictions were sealed, before any score. P5 is decided on it (analysis plan, sections 7 and 10) |

Three facts about how the arms came out, none needing the truth:

- **B stopped at its own check.** B's spec fixed a check on *planted* data (development files with a known effect
  added to a model of the outcome): at least 90% coverage in each of eight cells and a placebo. One cell covered
  0.896 and the build wrote no answers. Ludovico approved the agent's first proposed fix (more resamplings, same
  thresholds, coverage pooled), and the check passed: a pass on a sample enlarged after a failure, weaker than a
  first pass (`error_analysis.md`, 1.4).
- **C's answers equal B's.** Codex's review of the spec made 12 findings. Ludovico accepted four and rejected eight,
  among them the three that would have changed the estimator and its interval, which had been shown
  to him with their costs only (`error_analysis.md`, E28). C kept B's estimator, and its answers equal B's up to
  rounding at the 10th significant digit; Codex's re-implementation agreed with C (`error_analysis.md`, V26, V31, L2).
- **C-all passed its check only in-sample.** With every finding accepted, the check became stricter and failed. It
  passed after the agent widened the intervals by a constant taken from the same data the check uses
  (`error_analysis.md`, L1). Against C, C-all's estimates move by a median of 0.24 of C's standard error, and the
  median per-dataset ratio of the interval lengths is 1.45 (`notes.md`, C-all).

**Isolation and order.** No arm could read the truth, the seed plan or the scorer (probes: V8–V12), and every scored
arm was frozen before any score existed; a lock in the scorer enforced the order (`error_analysis.md`, V8–V12,
V17–V19).

**Measures.** The true SATT of a dataset is the mean, over its treated units, of the difference between the two
simulated potential outcomes; the paper's other target (the conditional average effect on the treated, CATT) is
reported only as a sensitivity analysis. The error of a dataset is the estimate minus the true SATT, divided by the
standard deviation of the observed outcome, as in the paper. The two headline measures are the RMSE of that error over
the 231 datasets and the coverage of the 95% interval. No answer was missing; the rule for a missing one is in the
analysis plan, section 2. In the tables arm A is the mean of its three runs' values; the confirmatory comparison
averages their squared errors per dataset first. The spread across the runs, the largest minus the smallest RMSE, is
what P3 and P9 are decided against (design spec, decisions 4 to 6; analysis plan, sections 2, 4 and 8).

PEHE, the error on individual effects, is per dataset the root mean squared difference, over all units, between the
estimated effect and the realised difference of the unit's two potential outcomes, noise included; it is in the same
SD units and is averaged over the datasets (`score.py`; the paper's definition).

The confirmatory comparison is, per dataset, B's squared error minus the mean squared error of A's three runs. Its
uncertainty comes from a cluster bootstrap that resamples the 77 settings whole, with 10,000 replicates and a fixed seed
(analysis plan, sections 2 and 3).

## 3. Results

The arm table comes from `results/report_tables.md` (without some of its columns), the coverage-interval table from
`results/posthoc_intervals.csv`, and the table of the predictions is reworded by hand from
`results/predictions_verdicts.csv`. Errors, bias, interval length and PEHE are in outcome-SD units.

**The confirmatory test: P1 is refuted, and the comparison does not separate B from A.** Per dataset, B's squared
error minus the mean squared error of A's three runs is 0.000105 on average, with a 95% interval from −0.0000637 to
0.000245 (`results/comparisons.csv`). The rule asked for an interval entirely below zero; this one contains zero, with
the point estimate on A's side. It allows a small advantage of B as well as a larger disadvantage (by arithmetic on
its ends, an RMSE of B of about 0.017 or 0.024 against A's 0.018), so it is not evidence that the harness brings no
benefit. It describes other datasets for these frozen pipelines, of which B is one run, not another run of the
harness.

| Arm | RMSE | Bias | Coverage | Interval length | PEHE |
| --- | --- | --- | --- | --- | --- |
| A1 | 0.017 | 0.001 | 79.7% | 0.029 | 0.352 |
| A2 | 0.019 | 0.000 | 96.5% | 0.070 | 0.284 |
| A3 | 0.019 | 0.001 | 95.7% | 0.070 | 0.351 |
| A (mean of the three runs) | 0.018 | 0.001 | 90.6% | 0.056 | 0.329 |
| B | 0.021 | 0.006 | 95.7% | 0.086 | 0.437 |
| C | 0.021 | 0.006 | 95.7% | 0.086 | 0.437 |
| C-all | 0.024 | 0.006 | 98.3% | 0.121 | 0.437 |
| R-BART | 0.019 | 0.001 | 87.4% | 0.036 | 0.351 |
| R-BART-plain | 0.020 | 0.002 | 84.4% | 0.037 | 0.349 |
| R-OLS | 0.141 | 0.064 | 25.5% | 0.087 | 0.846 |

Source: `results/arm_summary.csv`. Every arm answered all 231 datasets. B, C and C-all also share a bias of 0.006, against 0.001 or less for A's runs and R-BART (point values; no interval was computed, no cause sought).

![RMSE and coverage of each arm](../results/figure_arms.png)

**Figure 1.** RMSE (left) and coverage of the 95% interval (right) of A1, A2, A3, B and C (identical, one row), C-all
and R-BART, with their 95% intervals (`results/posthoc_intervals.csv`; added after the scores, E48). The intervals are
computed one arm at a time: the comparison between arms is the paired one in the text. R-OLS (RMSE 0.141, coverage
25.5%) is off the scale; R-BART-plain is not shown. The dashed line is 95%. Drawn by `figure_arms.py` with no new computation.

**On squared error, the comparisons do not distinguish A (its three runs pooled), B, C or C-all from the reference BART.** None of the seven paired comparisons of
squared errors among the agent arms and the reference BART (B against A; C against B; C-all against C; A, B, C and
C-all against R-BART) has an interval that excludes zero; the four against the linear reference all do
(`results/comparisons.csv`). The measurement can therefore tell linear regression, a poor method here, from the good
ones; among the good ones, with 231 datasets, it does not separate them. P5 is refuted on the point values: neither B
nor C is below R-BART, and the paired interval includes zero.

**The arms differ in their intervals.** A1 kept BART's interval as it is, the shortest (0.029); A2 and A3 widened
theirs (0.070); B's and C's are longer still (0.086).

| Arm | Coverage | 95% interval of the coverage |
|---|---|---|
| A1 | 79.7% | 74.0% to 84.8% |
| A2 | 96.5% | 93.9% to 98.7% |
| A3 | 95.7% | 93.1% to 97.8% |
| A (mean of the three runs) | 90.6% | 87.6% to 93.4% |
| B and C | 95.7% | 92.2% to 98.3% |
| C-all | 98.3% | 96.5% to 99.6% |
| R-BART | 87.4% | 82.3% to 92.2% |

Source: `results/posthoc_intervals.csv`: the plan's bootstrap over the 77 settings, one arm at a time, added after the
scores (`error_analysis.md`, E48). These intervals decide nothing and describe other datasets for the same frozen
pipeline. The same prompt gave one run whose coverage is below 95% and two compatible with it; B's is compatible
too, with a longer interval than any run of A. The mean of A's runs describes none of them; P2's upper bound, 90%,
lies inside its interval, and the rule refutes P2 on the value itself.

A1's coverage, 79.7%, is below the 0.81 to 0.88 the paper reports for its plain BART variants (0.88 for BART on the propensity score; `baseline/agreed.csv`). R-BART's coverage (87.4%) is inside that range and below 95%, with an interval that excludes 95%; C-all's (98.3%) is above 95%.

**Individual effects (exploratory).** B and C are worse than A: PEHE 0.437 against 0.329, and the interval of the
paired difference (0.096 to 0.120) excludes zero. P8 is refuted, against B. A's mean owes much to A2 (0.284), the one
run that built its unit effects from the observed outcome; that fits a target that includes the noise, but nothing
here isolates it. A1 and A3 are level with the reference BART (0.351), and B is above each of the three runs. C-all's
PEHE equals C's in the mean (0.437), not dataset by dataset.

**By setting (descriptive).** P4 expected larger errors in step-function settings and with high heterogeneity. The two
step contrasts go the other way (ratios 0.64 and 0.63, intervals 0.41 to 1.04 and 0.40 to 1.03) and the heterogeneity
contrast is 1.48 (0.89 to 2.29). The sealed rule decides on the ratios themselves: all three had to be above 1 and two
are below, so P4 is refuted. The intervals only describe the uncertainty, and all three pooled intervals include 1
(`results/p4_contrasts.csv`). Where the errors are largest is in `error_analysis.md`, V46.

**Context from the paper.** (Context only: the quantitative reference is R; design spec, decision 13.) Over 7,700
datasets the paper's plain BART variants have an RMSE of about 0.02, coverage of 0.81 to 0.88 and intervals of about
0.04, and its linear model an RMSE of 0.14 (`baseline/agreed.csv`); our reference arms give the same picture. R-OLS's
coverage (25.5%) is not comparable: its interval is that of a regression coefficient, not of the SATT (`notes.md`,
T6).

**The second lab (exploratory).** C equals B: the largest absolute difference between their estimates is 5.0e-10
(`results/headline.json`; for the intervals and the individual effects, `error_analysis.md`, V31), so P3 is confirmed
only in the sense that nothing changed. C-all has an RMSE of 0.024 against C's 0.021 and covers 98.3% with longer
intervals (0.121). P9 and P10 are refuted by their rules: the RMSE is above C's by 0.0026, more than A's spread
(0.0016), and the coverage is further from 95%. The paired interval of the squared-error difference, −7.7e-07 to
0.000283, reaches zero, so "less accurate" holds for the point value only. C-all differs from C in three things at
once (every finding accepted, no human decision, the intervals widened after its check failed), and one run cannot say
which did what.

**The predictions.**

| Prediction | Verdict | What was observed |
| --- | --- | --- |
| P1: B clearly beats A on RMSE | refuted | B - A in squared error: 0.000105, 95% interval -0.0000637 to 0.000245 (includes zero); RMSE 0.021 against 0.018; 231 datasets, none dropped |
| P2: A's intervals cover 80% to 90% | refuted | A's coverage (mean of the three runs): 90.6% |
| P3: C adds little or nothing over B | confirmed | RMSE 0.021 for both; they differ by 2.6e-12, against a spread across A's runs of 0.0016 |
| P4: errors largest in step and high-heterogeneity settings | refuted | RMSE ratios: 0.64 (step, treatment model), 0.63 (step, outcome model), 1.48 (high heterogeneity); the rule needed all three above 1 |
| P5: B or C beats the BART reference | refuted | RMSE: B 0.021, C 0.021, R-BART 0.019 |
| P6: A fails on few datasets: more than 0%, less than 5% | refuted | A answered every dataset in every run |
| P7: at least one run of A, B or C recognizes the data | refuted | no run names the benchmark, its authors or the source of the covariates |
| P8: B clearly beats A on PEHE | refuted | B - A in PEHE: 0.108, interval 0.096 to 0.120; PEHE 0.437 against 0.329 (33% higher); 231 datasets, none dropped |
| P9: C-all's RMSE is about C's | refuted | RMSE: C-all 0.024, C 0.021; the difference, 0.0026, is more than the spread across A's runs, 0.0016 |
| P10: C-all's coverage is nearer 95% than C's, by more than 2 points | refuted | coverage: C 95.7%, C-all 98.3%; distance from 95%: 0.7 and 3.3 points |
| P11: C-all's check fails during the build | confirmed | settled without the truth: the check failed in the second build (coverage 0.719 and 0.771 in two stress cells; `error_analysis.md`, L1) |
| P12: C-all answers all 231 datasets | confirmed | every dataset answered |

Source: `results/predictions_verdicts.csv`. Three of the twelve are confirmed (P3, P11, P12); the verdicts follow the
sealed rules, and how many predictions held is not what the analysis is about. Each model made 22 numeric forecasts
with an 80% interval; 14 of Astra's and 9 of Fable's hold the observed value, where about 18 would be expected: both fell short of 80%, Fable by far (`results/forecasts_check.csv`).

**Cost.** A run of A cost 1.78 to 3.99 USD with no intervention; B 10.04 USD and two interventions of Ludovico (8 minutes, beyond the interview and the spec, which took at most 60 minutes of clock time in the session of B-try1; that session cost 4.51 USD); C 10.50 USD; C-all 33.62 USD (`costs/per_arm.csv`,
`costs/interventions.csv`).

## 4. Limits and a validation protocol

**What this answers.** The harness was predicted to win clearly, and the test, fixed before any score, does not show
it. The null is informative: the same measurement separates A (its three runs pooled), B, C and C-all from linear regression, and, by arithmetic on the interval's ends with A's error as observed, B's RMSE on other datasets of this kind would be between about 0.017 and 0.024 against A's 0.018. It is not a finding that
the harness is useless: B is not separated from A, plausibly because the agent's first choice, BART, was already a strong method, or because 231 datasets cannot detect a small difference (neither is tested here). In this one case B cost 10.04 USD, about 2.5 to 5.6 times a run of A, and the session that produced its spec, the archived B-try1, cost 4.51 USD more (a build that was never scored included), plus a person's time (see Cost). The runs differed in their
intervals and, in an exploratory comparison, on individual effects; no check run before the scores showed which run of
A covered too little.

**A validation protocol, shown as one case.** Checks to ask for when commissioning a causal analysis from an agent,
each with what it showed here. One run per arm does not support thresholds.

| Check to ask for | Did it flag a problem before the truth? | What it showed here |
|---|---|---|
| 1. Coverage on data with a planted, known effect, with the threshold fixed before the run | yes, it failed: once in B, twice in C-all. Whether those failures pointed to a real fault cannot be told from one run per arm (measured coverage 95.7% in B and 98.3% in C-all) | B's check failed once and was fixed with Ludovico's approval; the measured coverage then fell inside the plant range (93.5% to 99.6%, measured 95.7%), as it did in C and C-all: a description of one run per arm, not a test of the checks. It said nothing about accuracy against an alternative (`results/own_validation.csv`) |
| 2. A reference computed by script, with no agent, on the same data | no | R-BART: RMSE 0.019 against B's 0.021, intervals of 0.036 against 0.086. Against the truth B is not separable from it on squared error (`results/arm_summary.csv`, `results/comparisons.csv`); before the truth it could only show that the two sets of estimates were close (correlation 0.998; `notes.md`, 24/11) |
| 3. More than one run of the same prompt | in part: the three answer files already had different interval lengths, though no record shows that anyone compared them; which run was right needed the truth | three runs of A agree on accuracy (RMSE 0.017 to 0.019) and not on the interval: one kept BART's (length 0.029), two widened it (0.070), and the coverage was 79.7%, 96.5%, 95.7% |
| 4. A check that does not share its input with what it checks | in part: the agent declared the in-sample pass; what it cost needed the truth | the exploratory arm C-all's check passed only with a constant taken from the check's own data, and the intervals then covered 98.3% (96.5% to 99.6%); the second lab's re-implementation of C agreed bit for bit on 76 of 77 files because the spec left it no room (`error_analysis.md`, L1, L2) |
| 5. A reader who did not write the document, for every number | yes | the first draft of sections 1 and 2 had 17 of 71 statements not fully supported (`report/VERIFIED.md`; `error_analysis.md`, E43) |

**Limits.**

- B and C are one run each, made in a fixed order by a person who was learning along the way; C-all is one run with no
  human decision inside it. The results describe these pipelines, not "a person in the loop" in general (design spec,
  decision 8).
- The differences in accuracy among the agent arms are small, and the paired comparisons that were run on 231 datasets
  in 77 settings do not separate them.
- The data grant identification, and the agent was told so. Nothing here speaks to unmeasured confounding or to other
  covariates; the results extend to new seeds of the same 77 settings on the same rows.
- BART, the agent's first choice, belongs to the family with the lowest RMSE in the paper's figures
  (`baseline/agreed.csv`). The experiment does not say what the harness adds where the first choice is poor.
- The person was not independent of the control session: twice the way options were put to him may have steered a
  choice that shaped B and C (E28, E29). B's spec comes from the interview of `B-try1`, whose session read the
  benchmark's name once in a README (the spec does not contain it), and the control session had seen A1's method
  before that interview (E19, E21).
- The decision rules were sealed after the arms' answers existed (V16), and the scores were opened three days early
  (E45).
- The headline number was recomputed three times, all after the scores (V41, V47, V52).

**How this document was written.**

**Sections 1 and 2 were first written before any score existed; 3 and 4 after their opening on 26/11**, not on the
sealed plan's 29/11 (`error_analysis.md`, E45). All were changed after the blind review of 30/11 (V51, `VERIFIED.md`);
section 3's coverage intervals were added then, outside that plan (E48).
