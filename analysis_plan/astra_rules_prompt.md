# Blind review: decision rules to fix before any score exists

You are reviewing an analysis plan for an experiment. Answer from this text alone. **Do not read any file and do not
run any command**: the project folder holds a hidden truth that no reviewer may see before the scoring date.

## The experiment

- Task: 231 simulated observational datasets (77 settings × 3 seeds; 4,802 rows, 58 covariates, binary treatment `z`,
  continuous outcome `y`). For each dataset an arm reports the sample average treatment effect on the treated (SATT),
  a 95% interval for it, and an individual effect for every row. The truth is known to the scorer only.
- Arms, all frozen, **none scored yet**:
  - A1, A2, A3: an AI agent alone, three independent headless runs of the same prompt;
  - B: the same agent inside a human-supervised workflow (spec, build, audit), one run;
  - C: B plus reviews by a second AI lab, one run. Known without the truth: C's answers equal B's up to rounding,
    because the human rejected the review findings that would have changed the estimator;
  - C-all: exploratory arm in which every review finding was accepted, one run;
  - R-BART and R-OLS: reference arms run from a script with no agent (not built yet).
- Metrics, per dataset, in units of the SD of the observed outcome: error = (estimate − SATT)/sd_y. Headline numbers:
  RMSE of the SATT over the 231 datasets and coverage of the 95% interval. Secondary: PEHE (root mean squared error of
  the individual effects, per dataset, averaged over datasets), bias, interval length, failure rate.
- The single confirmatory comparison is B against A: per-dataset difference in squared error, B minus the mean of
  A1–A3, with a bootstrap clustered by setting (the 77 settings are resampled whole, 10,000 replicates, fixed seed).
  Everything else is declared exploratory.
- The settings vary six design knobs. Number of settings per level: treatment model linear 6, polynomial 39, step 32;
  outcome model linear 6, exponential 39, step 32; effect heterogeneity high 43, medium 32, none 2; overlap full 32,
  one-term 45; share treated 0.35 → 40, 0.65 → 37; alignment 0 → 2, 0.25 → 36, 0.75 → 39. The knobs are mildly
  associated (largest Cramér's V 0.27). The approved design says the per-setting analysis stays descriptive and that
  no significance test is run for a single setting.

## The human's predictions, sealed before any arm ran (text unchanged)

- P1. B clearly beats A on RMSE: the mean paired difference in squared error, B − A, is negative and its 95% cluster
  bootstrap interval excludes zero. Wrong if the interval includes zero or the difference is positive.
- P3. C adds little or nothing over B: the C − B difference in RMSE is smaller in size than the spread of RMSE across
  A1–A3. Wrong if C improves on B by more than the spread across A's runs.
- P4. Agent errors are largest in step-function settings and in settings with high effect heterogeneity: the agent
  arms' RMSE is higher where the treatment model or the outcome model is `step`, and where heterogeneity is `high`,
  compared with the other levels. Wrong if RMSE is no higher, or is lower, in step settings or in high-heterogeneity
  settings.
- P5. B or C beats R-BART on RMSE: at least one harness arm has a lower RMSE than BART.
- P8. B clearly beats A on PEHE. Wrong if B's PEHE is about equal to A's or higher.
- P9 (sealed later, before C-all existed). C-all's RMSE is about the same as C's: the C-all − C difference in RMSE is
  smaller in size than the spread of RMSE across A1–A3.

Some of these do not say exactly when they count as confirmed. The rules below must be fixed now, before scoring, and
must not be chosen for the verdict they are likely to give.

## Questions

For each question: say which option you would fix (or propose a better rule), why, what the choice costs, and what it
gains. Say also if a choice could reasonably be read as changing the prediction after the fact.

1. **"Spread of RMSE across A1–A3" (P3, P9).** (a) Range, max − min of the three RMSEs. (b) Sample SD (n − 1) of the
   three RMSEs.
2. **When does a P4 contrast hold?** Planned: pool the agent arms A1–A3, B, C; three contrasts (step vs the other
   levels for the treatment model; step vs the other levels for the outcome model; high vs the other levels for
   heterogeneity); P4 is confirmed if all three hold, and each is also reported on its own. (a) A contrast holds if the
   RMSE ratio is above 1 (point value only). (b) It holds if the 95% bootstrap interval of the ratio, clustered by
   setting, excludes 1. Comment also on the pooling of arms (C equals B) and on the choice of comparison levels.
3. **When does B "clearly" beat A on PEHE (P8)?** (a) As in P1: per-dataset PEHE difference, B minus the mean of
   A1–A3, with the 95% cluster bootstrap interval entirely below zero. (b) B's mean PEHE is at least 10% lower than
   A's. (c) Both.
4. **Configuration of R-BART** (R package `bartCause` 1.0.10), which P5 depends on. (a) Package defaults with
   `estimand = "att"`: BART for the outcome with a BART propensity score added as a covariate, summary target
   `"sate"` (the sample effect), fixed seed. (b) BART on the outcome only (`method.trt = "none"`), the plain "BART"
   of the 2016 competition paper, whose published figures are used as context.
5. **Anything else that must be fixed before the scores are opened** and is missing here. List at most five items, the
   most consequential first. Consider: how A's three runs enter each number; unanswered datasets in the paired
   comparison; how knob-level results are computed; the exploratory C-all against C comparison; a sensitivity analysis
   that scores the same answers against the conditional effect on the treated instead of the sample effect.

Be concrete and brief: a short paragraph per question, no preamble.

---

## Follow-up in the same session (24/11/2026), after the first answer

A correction to question 4: my description of the two options was incomplete, and it favoured (b). As before, do not read any file and do not run any command.

Two facts I left out:
- The 2016 competition paper reports both methods as separate entries: "BART" (outcome only) and "BART on PScore" (BART with the estimated propensity score as a covariate, which is what option (a) does). So the paper's published figures give a context line for either option. Read from the paper's figures, over its own 7,700 datasets: both have RMSE about 0.02 outcome-SD; coverage of the 95% interval is about 0.81 for "BART" and 0.88 for "BART on PScore".
- The design text given to the forecasters on 16/11, when the predictions were sealed, described the reference arm as: "R: no agent; bartCause (BART, ATT, 4 chains) and an OLS linear model with all covariates, by script." It did not say whether the propensity score enters. `bartCause::bartc` uses `method.trt = "bart"` with the propensity score as a covariate unless told otherwise. The approved design calls R "the only expert reference that is really comparable" to the agent arms.

With these facts, does your answer to question 4 change? Say which configuration should be the R-BART that decides P5, whether the other should be run as a separately named exploratory reference, and what each choice costs and gains. One short paragraph.
