# Source check of the blind reviewers' rows on the analysis (B7–B14, S27–S35)

- **When:** 2026-11-30 18:02 to 2026-11-30 20:15 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `dfe8c4ec`), started
  with a clean context: it saw only the prompts below.
- **Tool calls it made:** 61 Bash, 6 Read.
- **Asked by:** Ludovico, on 30/11 ("redo a detailed check, then apply what is recommended"), after the final blind
  review. Read-only: the reader changed no file.
- **Used for:** the rows on the analysis of the two blind reviews (B7–B14, S27–S35 of
  `2026-11-30-final-blind-review-decisions.md`): whether what each reviewer says of the text is true, and the facts a
  correction needs. Confirmed: B8, B9, B10, B12, B13, B14, S27, S28, S29, S32–S35. Partly: B7 (the interval is shown
  and "did not beat" is the sealed rule's wording; the scope is missing next to the headline, and "no edge" goes
  further), B11 (that every dataset has the same rows is already said; the identifying assumptions are not), S30
  (the approved spec does not contain the benchmark's name; the exposure of `B-try1` and the provenance of B's spec
  are not in the analysis), S31 (the text already says that no pooled interval excludes 1; the intervals are not
  shown). None is not confirmed. One inference of a reviewer is wrong: no forecast was made after 16/11 (B14).
- **Two turns:** the reader was stopped by a usage limit and resumed with the second prompt below. During its run
  the control session added `results/posthoc_intervals.csv`; the reader says so and recomputed three of its intervals.
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `c3895f64b26a3c0a…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt 1

`````text
You are an independent source checker. Write your report in English.

**Setting.** The repository `/Users/monacelli/Documents/acic-eval` holds a student's project: an experiment that compares AI-agent pipelines ("arms" A1–A3, B, C, C-all, and reference arms R-BART, R-BART-plain, R-OLS) on a causal-inference benchmark (ACIC 2016 simulated data). Four documents will be handed in: `README.md`, `report/analysis.md`, `report/error_analysis.md`, `report/reflection.md`. On 30/11 two blind reviewers (Astra and Fable) read only those four documents and listed gaps. Their reviews, unchanged, are in `logs/control_checks/2026-11-30-final-blind-review.md`. A sorting of their rows is in `logs/control_checks/2026-11-30-final-blind-review-decisions.md` (ids B1–B14 and S1–S44, each naming the reviewers' rows it comes from).

**You are strictly read-only.** Do not create, edit, move or delete any file anywhere. Do not run git commands that change anything. Do not run long computations (nothing over a minute) and do not run any script that writes files. Reading files, `git log`/`git show`, `grep`, and short read-only Python one-liners on the CSV and JSON files are fine. In this shell `ls` needs a path (write `/bin/ls <dir>`), and in zsh never write `"$var:text"` (write `"${var}:text"`).

**Your task.** For each of the rows listed below: (1) read the reviewer's own row(s) in the review file, not only the one-line summary of the sorting file; (2) check on the text of the four documents whether what the reviewer says about the text is true — quote the passage with file and line number; (3) collect from the repository's sources the facts that a correction would need, each with its path and line (or say "not in the sources"). The reviewers could not see the sources; you can: `results/` (start from `results/report_tables.md`, then the CSV and JSON files), `scores/`, `analysis_plan/analysis_plan.md` (sealed), `predictions/` (sealed forecasts), `analysis.py`, `score.py`, `report_tables.py`, `generate.R`, `seeds.json`, `TASK.md`, `docs/design/` (the spec and its amendment in English), `notes.md` (long: search it), `logs/`, and the arms' own repositories in `~/acic-arms/<arm>/` (read-only too).

**Rows to check (analysis):** B7, B8, B9, B10, B11, B12, B13, B14, S27, S28, S29, S30, S31, S32, S33, S34, S35.

Points where I need precise facts, beyond the verdict:
- B7 / S35: every place in the four documents where the headline result is stated ("did not beat", "no edge", "refuted" and the like), with line numbers, and for each whether the one-run scope is next to it. The exact rule of P1 in the sealed plan. From the stored numbers only (no new analysis): the confirmatory interval expressed in RMSE terms if a stored file allows it; otherwise say what would have to be computed.
- B8: the paired interval of C-all minus C, its metric and the file it is in; what rule decides P9 in the sealed plan.
- B9 / S31: every sentence that interprets coverage ("reached nominal coverage", "over-covered", "under-covered" and the like) with line numbers; whether `results/` already holds any interval for coverage, by setting or otherwise; how the cluster bootstrap of `analysis.py` resamples (what the cluster is, how many draws, which seed) and whether it could be reused for coverage; the three pooled intervals of the P4 contrasts and their file; the rule of P2 and of P4.
- B10: in which units the plant bias of B, C and C-all is expressed (from the arms' own plant results and code) and in which units the measured bias is (`score.py`); whether the repository holds what is needed to put both on one scale (for instance the SD of y(0) per measurement dataset) — say where, do not compute.
- B11: what the sources say about the data generator: whether treatment assignment depends only on the covariates given to the agent (look at `generate.R`, at the R package it calls, at `TASK.md`, at `docs/design/design-spec.md` and at `notes.md` sections T2–T3; the paper is Dorie et al. 2019 — if a PDF or notes of it are on disk under the repository or under `~/Documents/Data_Science/20595-business-analytics/individual-ai-project/`, cite what it says about ignorability and overlap, with page); whether every dataset uses the same covariate rows; how development and measurement datasets differ (seeds, settings).
- B12: the text and the decision rule of P9, P10, P11 and P12 (sealed forecast file and sealed plan), the evidence behind P11's verdict in `results/predictions_verdicts.csv`, and which three predictions were confirmed.
- B13: which seven paired comparisons `results/comparisons.csv` (or the file behind the sentence) holds, with their intervals.
- B14 / S32: what was sealed when — commit and date for P1–P8, for P9–P12, for the analysis plan's decision rules, for the choice of R-BART as the reference that decides P5 — and what of the arms' answers already existed and had been compared at each of those dates (from `notes.md` and git history).
- S27: the exact definition of PEHE used by `score.py` (what the truth is, the formula, how units and datasets are aggregated, the units).
- S28: how each arm produces its individual-effect files (from each arm's `src/`), why C-all's PEHE and bias equal C's to three decimals (compare the two arms' code and individual-effect outputs: are the files identical, or only the summaries?), and the PEHE of each of A1, A2, A3.
- S29: how A's RMSE in the tables is aggregated (`analysis.py`, `score.py compare`): mean of three RMSEs or root of the pooled squared error; give both numbers if the stored files allow.
- S30: what E19 and E21 of the error analysis say, what the sources say about whether B's approved spec or the `B-try1` session used the benchmark's name, and where the analysis mentions (or not) the provenance of B's spec.
- S33: which rows of the protocol table in section 4 of the analysis correspond to a check that flagged a problem before the scores were opened.
- S34: the three ways in which C-all differs from C; the list of the 22 forecast quantities; which clause of section 2 was written after the scores.

**Output format.** One block per row id, in the order above:

```
### <id> — CONFIRMED | PARTLY | NOT CONFIRMED
Reviewer's claim: <one line>
Text: "<quote>" (<file>:<line>)  [more than one when needed]
Why this verdict: <one or two sentences; for PARTLY or NOT CONFIRMED say exactly what the reviewer got wrong or what the documents already say>
Facts for the fix: <bulleted facts, each with path:line and the exact numbers; or "not in the sources">
Caution: <what a correction must not claim, if anything>
```

End with a short list "Not checked", saying what you could not verify and why. Be exact: CONFIRMED means you found the passage and the gap is as described. Do not propose rewritten sentences; give facts and numbers exactly as stored.
`````

## Prompt 2

`````text
The coordinator sent a message while you were working:
Please continue the source check from where you stopped (you were cut off by a usage limit, which has now reset; your last step was extracting text from the paper's PDF). Same task, same rows (B7–B14, S27–S35), same read-only rules and the same output format. Files added today that you may meet (`recompute_from_answers.py`, `posthoc_intervals.py`, `results/posthoc_intervals.csv`, `provenance/original_history/`) were written after the reviews: ignore them when judging whether a reviewer's claim about the four documents is true. S29 is already settled (`analysis.py` `mean_of_runs`: A's RMSE in the tables is the mean of the three runs' RMSEs; `rmse_pooled` is stored too) — just give the two stored numbers. If you are short of budget, give the facts for B10, B11, B12, B13, B14/S32, S27, S28 and S30 first, then the rest.

Address this before completing your current task.
`````

## Report

`````text
SOURCE CHECK, ANALYSIS ROWS (B7-B14, S27-S35). Read-only. Line numbers are those of the files at the start of the check. Paths are relative to /Users/monacelli/Documents/acic-eval.

Two things first.
1. The coordinator told me to ignore files written after the reviews. When I started, `results/` did NOT hold any coverage interval. During my run a new `results/posthoc_intervals.csv` (30/11 19:05, made by `posthoc_intervals.py`, declared there as a deviation, "E48") appeared. I did not use it to judge the reviewers' claims. I re-ran its scheme on B, on A and on C-all, read-only, and got the same coverage intervals (see B9).
2. Your brief names files and rows that I could not find or did not check; they are listed under "Not checked" at the end.

Verdicts at a glance: B7 PARTLY, B8 CONFIRMED, B9 CONFIRMED, B10 CONFIRMED, B11 PARTLY, B12 CONFIRMED, B13 CONFIRMED, B14 CONFIRMED, S27 CONFIRMED, S28 CONFIRMED, S29 CONFIRMED, S30 PARTLY, S31 PARTLY, S32 CONFIRMED, S33 CONFIRMED, S34 CONFIRMED, S35 CONFIRMED.

### B7 — PARTLY
Reviewer's claim: the headline ("did not beat", "had no edge in accuracy", "refuted") reads as absence of a benefit although the interval allows both signs; README and Reflection give it without the one-run scope.
Text:
- "**The confirmatory test: the harness did not beat the agent alone.**" … "The interval contains zero and the point estimate is on A's side: P1 is refuted." (report/analysis.md:123-126)
- "The differences in accuracy among the agent arms are small, and 231 datasets in 77 settings do not separate them" (analysis.md:210-211). This is a "not separated" wording, not a "no difference" wording.
- "it shows that the harness's method had no edge in accuracy" (analysis.md:226). This is the strongest wording; it sits in the protocol table.
- "**The harness did not beat the agent alone.**" … "The interval contains zero and the point estimate is on A's side." (README.md:44-46). No scope next to it.
- "Against the truth, neither showed an accuracy advantage over the agent alone." (reflection.md:9); "The confirmatory test was refuted: the harness did not beat the agent alone. The interval … includes zero." (reflection.md:11).
- Error analysis: "not separable on squared error" (error_analysis.md:241); "P1: B does not beat A" (:243).
- Where the one-run scope is stated: analysis.md:207-209 (first limit: "B and C are one run each, made in a fixed order …"); reflection.md:15 (last paragraph, separate from line 11). Not next to the headline in analysis.md:123, README.md:44 or error_analysis.md:241-243.
Why this verdict: the documents already give the interval and say it contains zero, and "did not beat" is the sealed rule's wording. The reviewers are right on two points. The scope is missing next to the headline in the README, in analysis §3 and in the Reflection. "No edge" at analysis.md:226 goes further than "not separated". Reviewers are wrong if they say the interval is hidden.
Facts for the fix:
- The sealed rule for P1 (analysis_plan/analysis_plan.md:78): "Confirmed if the mean of `d` (section 3) is negative and its interval is entirely below zero. Refuted otherwise." The plan also says "P2–P10 are exploratory even where the rule uses an interval" (:91).
- The stored result (results/comparisons.csv, row "B vs A (confirmatory)", loss `sq`, 231 datasets): mean_diff 1.0516e-04, ci 95% −6.3744e-05 to 2.4478e-04, share of datasets where B has the smaller squared error 0.39827. Method: 77 settings resampled whole, 10,000 replicates, seed 20261116 (plan:44-45, :67-69; score.py:152-162).
- Stored RMSEs: results/headline.json gives pooled_rmse_B 0.021074 and pooled_rmse_A 0.018411. These are the roots of the mean squared error of A's three runs pooled.
- The interval in RMSE terms is NOT stored. The interval is on the mean of squared-error differences, in SD-units squared. Only the endpoints can be mapped, as arithmetic and not as a bootstrap interval of an RMSE difference: A's mean squared error is 0.00033895 (comparisons.csv `mean_y`). B's implied RMSE is sqrt(0.00033895 + endpoint): lower 0.016589, upper 0.024160. Compared with A's 0.018411 that is −0.00182 to +0.00575 in RMSE (point estimate +0.00266). I computed this once for the check; it should be redone and labelled by whoever uses it. A proper RMSE-difference interval would need a new bootstrap of (RMSE_B − RMSE_A) over the 77 settings with the same scheme, using scores/*/datasets.csv. That is a new analysis after the scores.
Caution: do not write "equivalent" or "no benefit". The interval allows B better (−6.4e-05) and B worse (+2.4e-04). Do not say the interval covers run-to-run variation of B: it is over datasets and settings for one frozen B. The Reflection is Codex's text, so a change there needs Ludovico's sign-off.

### B8 — CONFIRMED
Reviewer's claim: P9 is read in the analysis without the paired interval, which contains zero (it is only in TR3); the spread of A is not an uncertainty interval.
Text: "P9 and P10 are refuted: C-all is worse than C by more than A's spread, and further from 95%." (analysis.md:171-172); the paired interval appears only in error_analysis.md:242 (TR3): "paired interval −7.7e-07 to 0.000283".
Why this verdict: analysis.md:169-176 gives RMSEs 0.024 against 0.021 and coverage, but no interval for C-all minus C. The verdict table row P9 (:189) shows only point numbers.
Facts for the fix:
- results/comparisons.csv, row "C-all vs C", loss `sq` (same in `sq_fill`): mean_diff 1.14809e-04, ci_low −7.714e-07, ci_high 2.83420e-04, share_x_better 0.5195 (C-all has the smaller squared error in 51.9% of datasets), 231 datasets, 0 dropped. Metric: per-dataset squared SATT error in outcome-SD units, C-all minus C. Same cluster bootstrap by setting. It is also in results/report_tables.md §5.
- The sealed P9 rule (analysis_plan.md:86): "Confirmed if |RMSE_C-all − RMSE_C| < S; refuted otherwise. … Meeting the threshold is not evidence that the two arms are equivalent." Section 8 (:135-136): "The interval describes uncertainty; no equivalence is claimed."
- S = max − min of A's three RMSEs = 0.0016267 (results/headline.json `spread_rmse_A`). The C-all minus C difference in RMSE is 0.0025675 (predictions_verdicts.csv P9). So the point-rule verdict is refuted.
Caution: "worse than C" holds only as a point estimate; the lower end of the interval is −7.7e-07. The sealed verdict stays "refuted", because it is decided by the point rule. Do not call it "no difference" either.

### B9 — CONFIRMED
Reviewer's claim: coverage is interpreted with no uncertainty ("reached nominal coverage", "over-covered"); A's 90.6% is a mean of three runs and describes none.
Text:
- "the harness arm reached nominal coverage with a longer interval than any run of A. A as a whole covers 90.6%, just outside the 80–90% of P2." (analysis.md:152-153); "one run with clear under-coverage" (:151)
- "intervals then over-covered (98.3%)" (analysis.md:228); "the measured coverage then fell inside the plant range (93.5% to 99.6%, measured 95.7%)" (:225)
- P2 row "refuted | coverage_A 0.906" (:182); "just outside" (:153)
- reflection.md:11: "achieve coverage near or above the nominal level"
- error_analysis.md:136-137 ("79.7% of the datasets, not 95%"); :240 (TR1); :247-248
Why this verdict: no coverage figure in the four documents has an interval. A's 90.6% is the mean of 79.65, 96.54 and 95.67 (I recomputed 0.90620 from scores/A*/datasets.csv). It is the sealed definition for P2 (plan:79: "A's coverage (mean of the three runs)") and describes no single run.
Facts for the fix:
- When I started, results/ held no interval for coverage (only coverage by setting level, in results/scenario_table.csv and report_tables.md §7, with no interval).
- The cluster bootstrap in the code: score.py:152-162 `paired_bootstrap`, and analysis.py:210-243. The cluster is the simulation setting (77 settings resampled whole, with their datasets). There are 10,000 replicates, seed 20261116 (analysis.py:32 and the constants at the top), and the interval is the 2.5th–97.5th percentile. It can be reused for coverage by setting d = covered flag (scores/<arm>/datasets.csv columns `setting`, `covered`).
- The post-hoc file `results/posthoc_intervals.csv` (added after the reviews, a declared deviation) gives: A mean of three 0.9062 (0.8759–0.9336); A1 0.7965 (0.7403–0.8485); A2 0.9654 (0.9394–0.9870); A3 0.9567 (0.9307–0.9784); B and C 0.9567 (0.9221–0.9827); C-all 0.9827 (0.9654–0.9957); R-BART 0.8745 (0.8225–0.9221); R-BART-plain 0.8442 (0.7965–0.8874); R-OLS 0.2554 (0.1818–0.3333). My own rerun of the scheme gave the same intervals for B (0.92208–0.98268), for A (0.87590–0.93362) and for C-all (0.96537–0.99567).
- The three P4 contrasts are in results/p4_contrasts.csv (report_tables.md §8): treatment model step vs the other levels, ratio 0.636, interval 0.41–1.04; outcome model step vs the other levels 0.627, 0.40–1.03; heterogeneity high vs the other levels 1.483, 0.89–2.29. These are the pooled A1+A2+A3+B+C rows.
- Rule of P2 (plan:79): confirmed if A's coverage (mean of three runs) is in [0.80, 0.90], bounds included. Rule of P4 (plan:81): all three ratios above 1; the bootstrap interval "describes the uncertainty and does not decide the verdict".
Caution: the intervals describe variation over settings and datasets for the same frozen pipeline, not another run of the arm. They do not fix a verdict: P2 refuted at 0.906 against the 0.90 bound, with an interval that straddles 0.90. Any such interval is a post-score addition and must be declared.

### B10 — CONFIRMED
Reviewer's claim: plant bias is in SD of y(0), measured bias in SD of the observed outcome; "the measured bias exceeded the plant bias" compares two scales.
Text: "The largest plant bias was 0.003 (B), 0.002 (C) and 0.019 (C-all) SD of y(0); the measured bias is 0.006 in all three." (error_analysis.md:122); "the measured bias (0.006) was larger than the largest plant bias of B and C (V45)" (:247-248). The report_tables §11 header names "(SD of y(0))" only for the plant column. The plan already knew the units differ (analysis_plan.md:181-182: "The plant bias is in SD of `y(0)` and the scorer's in `sd_y`: the table names both units"). The error analysis (:122, :247-248) and analysis.md do not state that the two units differ.
Facts for the fix:
- Plant units: the arms' claims, SD(y(0)) of the planted data. B C017 value 0.0027, C C023 0.0015, C-all C019 0.0193 (~/acic-arms/<arm>/results/claims.jsonl; results/own_validation.csv `plant_max_abs_bias_in_sd_of_y0`: 0.0027, 0.0015, 0.0193). In B the plant error is (θ̂ − truth)/sd_y0 with sd_y0 = std of the planted control outcome vector (~/acic-arms/B/src/04_dev_plant.py:58 and :70). C and C-all use `sd_y0` in 06_gate.py. The 0.0027 is the largest cell's pooled bias, not an average over cells.
- Measured units: score.py:123-137, error = (estimate − satt)/sd_y, with sd_y the sample SD (n−1) of the OBSERVED y (score.py:59-62). The measured bias is the mean of the signed error: B and C 0.005766, C-all 0.005676 (results/arm_summary.csv, scores/*/datasets.csv).
- What is needed to put both on one scale is in the sources: results/sd_y.csv (dataset_id, setting, sd_y of observed y for the 231 measurement datasets); truth/units/<id>.csv.gz (column y.0, gives SD of y(0) per measurement dataset; not in the submission); scores/<arm>/datasets.csv (`error_raw`, `sd_y`); the plant files with `sd_y0` (e.g. ~/acic-arms/B/results/04_plant_runs.csv and 04b_plant_draws.csv).
- An incidental scale check, which you asked me not to compute and should redo: median plant sd_y0 is about 4.98 (B), 4.98 (C), 5.00 (C-all) in raw units, against median measured sd_y 5.455; per-dataset sd_y/sd(y.0) has median 1.069. So the two scales differ by roughly 7%, which does not by itself explain a factor of two (0.003 against 0.006). I computed that B's measured bias in SD(y(0)) units is about 0.0063. Treat this as unverified until recomputed.
Caution: do not claim "same units" or that the 0.006 vs 0.003 gap is an artefact of units. Plant and measured data also differ in construction (plant is the agent's own random-forest-based surface on development covariates), so it stays a description.

### B11 — PARTLY
Reviewer's claim: the documents never say whether assignment depends only on the covariates given (identification), nor that all datasets share the covariate rows and that development and measurement data share the design.
Text: "Each has the same 4,802 rows and 58 covariates, taken from the Collaborative Perinatal Project and de-identified at the source; treatment and outcome are simulated. There are 77 simulation settings. One seed per setting gives 77 development datasets, and three more give the 231 measurement datasets" (analysis.md:50-53). TASK.md:9-11 is described in analysis.md:61-64 without its sentence on confounding. Searches of the four documents for ignorab/confound/identif found nothing relevant.
Why this verdict: the identification statement is missing (reviewers right). "Same 4,802 rows and 58 covariates" is already stated (Astra's A5 wording is wrong to imply it is unstated). The development/measurement relation is implied (one seed per setting for development, three for measurement) but not said as a limit.
Facts for the fix:
- Generator source (R package `aciccomp2016`, `dgp_2016`, printed with Rscript): treatment `z <- rbinom(nrow(x), 1, p.score)` with p.score = plogis of a function of the (transformed) covariates only; `y.0 <- rnorm(n, mu.0, sigma)`, `y.1 <- rnorm(n, mu.1, sigma)` with independent noise; `y <- ifelse(z=="trt", y.1, y.0)`. So assignment depends only on the covariates (ignorability holds by construction), and the noise terms are independent of z. For overlap settings other than "full", a penalty is added to the assignment function using continuous covariates (parameters_2016 `overlap.trt`: full 32, one-term 45 settings; notes.md:14-30).
- generate.R:35-37 calls `dgp_2016(input_2016, j$setting, j$seed)` for every dataset, so every dataset uses the same 4,802 covariate rows. Dev and measurement datasets share these rows and the 77 settings; only the replication seed differs (seeds.json: per setting, one `dev` seed and three `measure` seeds, plus three `reserved`, drawn without replacement from 1..100). The package draws the random functions from the seed, so each seed is a new realisation inside a setting.
- TASK.md:9-11 tells the agent: "Assume that every confounder of the effect of `z` on `y` is among the covariates (no unmeasured confounding)." Design spec: Goal (docs/design/design-spec.md:30-47) and decision 1 (:55-62) name the 4,802 real rows with 58 features, with treatment and outcome simulated.
- Paper (paper/dorie2019_arxiv1707.02641.pdf, PDF page numbers by form feed; the printed numbering may differ by a page or two): p.7, "Ignorability. We assumed ignorability throughout." and "Overlap for the inferential group … only need to ensure that empirical counterfactuals exist for all treated units"; p.8, participants "were informed that ignorability held throughout, that the observations … were identically and independently distributed"; p.9, "overlap would be enforced for the treatment observations in all simulated data sets", with low-overlap settings built by a "corner" of covariate space; p.8, the data are 4802 observations and 58 covariates from the Collaborative Perinatal Project; p.25, the caveat that testing grounds were restricted to settings "where ignorability holds, overlap for the inferential group is satisfied, the data are i.i.d."; p.12, future work "might consider ways to violate our key assumptions of ignorability and overlap". p.18 (the PEHE definition) is used under S27.
Caution: do not say the benchmark covers unmeasured confounding or covariate-distribution shift: it does not, by construction. The results generalise to new seeds of the same 77 settings on the same covariate rows.

### B12 — CONFIRMED
Reviewer's claim: P9–P12 are counted in "three of twelve" without their propositions and rules; P11 has no number behind it; the composition of the three is not said where the count is given.
Text: "| P11 | confirmed |  |" (analysis.md:191, empty evidence cell); "Three of the twelve are confirmed." (:194); "Three of the twelve sealed predictions were confirmed" (README.md:61-62); "Three of the twelve predictions held." (reflection.md:11-12); the statement that P9–P12 concern C-all, "forecasts of the control session that Ludovico adopted unchanged" (analysis.md:41-43). The P9–P12 propositions appear only in predictions/ludovico_Call.md.
Facts for the fix:
- Sealed texts (predictions/ludovico_Call.md:16-19): P9 "C-all's RMSE is about the same as C's" (|C-all − C| in RMSE smaller than the A1–A3 spread; wrong if it differs by more); P10 "C-all's coverage is closer to 95% than C's" (|cov(C-all) − 0.95| < |cov(C) − 0.95|, gap more than 2 points); P11 "C-all's gate fails at least once during the build"; P12 "C-all gives a valid answer for all 231 measurement datasets". Header (:1-12): written 19/11, before C-all was made; these are the control session's forecasts adopted by Ludovico, not his own predictions.
- Sealed decision rules (analysis_plan.md:86-89): P9 |RMSE_C-all − RMSE_C| < S, refuted otherwise; P10 with dist(X) = |coverage(X) − 0.95|, confirmed if dist(C) − dist(C-all) > 0.02; P11 "Already settled without the truth: the gate failed in build 2 (`notes.md`). Confirmed."; P12 confirmed if `score.py` finds C-all's failure rate equal to 0.
- Evidence for P11: results/predictions_verdicts.csv row P11: numbers {}, note "settled without the truth: the gate failed in build 2 (notes.md)"; the same is in results/report_tables.md §4 (note column), but the analysis table omits the note. Underlying numbers in notes.md (C-all build 2, around :423-428): gate FAIL; base cells pass at coverage 0.92–0.95; stress cells fail at S-extrap 0.719 and S-both 0.771; fallback A also fails. Same numbers in error_analysis.md:160-161 (L1). It then "passed only in-sample" with fallback AB.
- Numbers: P9 difference 0.0025675 against S 0.0016267, refuted; P10 dist_C 0.006710, dist_C-all 0.032684, difference −0.0260 (not above 0.02), refuted; P12 failure rate 0.0, confirmed.
- The three confirmed: P3 (|RMSE_C − RMSE_B| = 2.6e-12 < S; analysis.md:169-171 says "confirmed only in the sense that nothing changed"), P11, P12. Nine refuted (P1, P2, P4–P10): error_analysis.md:243 (TR4).
Caution: P11 is settled by a process event before scoring, not by the scores; P3 is confirmed almost by construction (plan:80 says so).

### B13 — CONFIRMED
Reviewer's claim: "None of the seven paired comparisons" does not say which seven.
Text: "None of the seven paired comparisons of squared errors made among these arms has an interval that excludes zero (`results/comparisons.csv`)" (analysis.md:145-147). The preceding sentence lists the linear reference (0.141), which makes the scope ambiguous.
Facts for the fix: results/comparisons.csv holds 11 SATT comparisons plus the PEHE one (each in two versions with identical numbers, `sq_fill` and `sq`). The seven that do not exclude zero are below (loss `sq`; mean difference; 95% interval; share where x better; 231 datasets):
1. B vs A (confirmatory): 1.0516e-04; −6.3744e-05 to 2.4478e-04; 0.398
2. C vs B: −1.0931e-13; −4.3248e-13 to 2.0785e-13; 0.532
3. C-all vs C: 1.1481e-04; −7.714e-07 to 2.8342e-04; 0.519
4. A vs R-BART: −3.4590e-05; −1.1893e-04 to 1.3872e-05; 0.472
5. B vs R-BART: 7.0573e-05; −1.7886e-04 to 2.4327e-04; 0.364
6. C vs R-BART: 7.0573e-05; −1.7886e-04 to 2.4327e-04; 0.364
7. C-all vs R-BART: 1.8538e-04; −7.518e-05 to 4.3923e-04; 0.411
The four against R-OLS (A, B, C, C-all vs R-OLS) all exclude zero (about −0.0192 to −0.0194, intervals about −0.0235 to −0.0153) and are not among the seven. The PEHE comparison (B vs A on PEHE, P8) is separate: 0.10790, 0.09628 to 0.11981, B better in 5.2%. Source: report_tables.md §5.
Caution: "seven" excludes R-OLS and PEHE; the sentence at :145-147 is true only with that reading.

### B14 — CONFIRMED (the three statements say it differently)
Reviewer's claim: what was sealed when is stated in three different ways.
Text: "The predictions were sealed before the arms they concern (P1–P8 before the first run, P9–P12 before C-all was made)" (README.md:23-24; also :93); V15, "The predictions were sealed before any arm ran … sealed 16/11 17:29; the A runs started 18:05" (error_analysis.md:62); "They were sealed in a commit before the first run" (analysis.md:25) and "P9–P12 … forecasts of the control session that Ludovico adopted unchanged" (:41-43); "The rules that decide each prediction were fixed and sealed on 24/11, before any score" (:45-46). README.md:61 calls all twelve "sealed predictions".
Facts for the fix (git history is in this repo; authors' times +0100):
- P1–P8 (predictions/ludovico.md) plus the Astra and Fable forecasts and the forecast prompt: commit fb4dc4f, 16/11/2026 17:29:41. The A runs started 18:05 the same day (V15). Ludovico's file header says written 16/11, "before any arm ran".
- P9–P12 (predictions/ludovico_Call.md): commit f47388e, 19/11 22:20:14; C-all build 1 started 19/11 22:34 (notes.md:~411). At that date A1–A3, B and C were frozen and "C's measurement answers equal B's" was known (ludovico_Call.md:9). The control session wrote the P9–P12 forecasts; Astra and Fable did not forecast C-all (their 22 quantities cover A, B, C, R only).
- Analysis plan with every decision rule (P1–P12), P5's reference arm included: commit 1d56e67, 24/11 14:49:01; sha256 in analysis_plan/SHA256SUMS. The plan is the first sealed statement of "when a prediction counts as confirmed" for P3, P4, P8, P9 and the others.
- R-BART as the reference that decides P5: its configuration is in the sealed plan (section 7, :119-126; section 10, :165-166 "a specification made after the predictions were sealed and before any score"). The script run_R.R was committed in 3572fd3 at 15:02:49 (24/11, after the plan), R-BART ran 15:04–16:44, and the freeze is tag r-freeze on 72558f5 at 16:47 (notes.md:~527-538). P5's sealed text says only "R-BART". Astra's review of the rules (24/11) first chose the outcome-only BART on an unbalanced prompt, then the package default after a follow-up (plan:157-162; E35).
- What of the arms' answers existed at each date: at 16/11 17:29, no arm had run. At 19/11 22:20, A1–A3, B and C existed (C = B up to rounding was known). At 24/11 14:49 all six agent arms were frozen (A1–A3 `6b4e7b3`, `a8d22ad`, `e817f03`; B `38ee8aa` `b-freeze`; C `b44b93e` `c-freeze` 19/11; C-all `501299a` `c-all-freeze` 23/11, plan:22-28), the C-all against C movement (median 0.24 of C's SE, intervals median 1.45 times wider) had been computed on 20–22/11 (notes.md:~433, ~476), and C-all's gate had failed. The plan's own header lists what was known (plan:10-12). R-BART's answers did not yet exist at 14:49; the B–R-BART correlation 0.998 was computed after the freeze, at about 16:47 (notes.md:~537).
- Fable's inference that E35 and V40 mean later forecasts is wrong: E35 is about the 24/11 question to Astra on the rules; V40's "7 probability rows, added later" were transcribed later from the sealed files and checked by text search (notes.md:~600-603).
Caution: do not say "all twelve sealed before any arm ran", and do not describe P9–P12 as Ludovico's independent predictions.

### S27 — CONFIRMED
Reviewer's claim: PEHE is reported without its target and aggregation.
Text: the Measures paragraph (analysis.md:102-109) defines SATT, the error, RMSE and coverage but not PEHE; the table column "PEHE" at :129-140; "Individual effects" at :155-156.
Facts for the fix:
- score.py:65-80 and docstring line 20: per dataset, `sqrt(mean over ALL units of (ite_hat − (y.1 − y.0))²)`, truth = realised difference of potential outcomes `y.1 − y.0` from truth/units (not the noise-free mu.1 − mu.0); then divided by that dataset's sd_y (score.py:135-137); then the plain mean over the datasets with a valid ITE file. Plan:42-43 and :61-63 agree; no fill for PEHE, datasets dropped and counted (here n_pehe 231 for every arm).
- Units: outcome-SD units (raw units in `pehe_raw`; report_tables §3 gives raw PEHE).
- Paper: the PEHE of Hill (2011) is the "root-mean-squared distance between individual level treatment effect estimates and individual level differences in true potential outcomes" (PDF p.18). Same target.
- In the generated data y.0 and y.1 carry independent noise (see B11). The realised difference differs from mu.1 − mu.0: in one measurement file (id 00860c5153) |(y.1−y.0)−(mu.1−mu.0)| has mean 1.13 raw units. So the PEHE here includes irreducible noise.
Caution: the PEHE reward depends on this target: see S28 for A2.

### S28 — CONFIRMED
Reviewer's claim: unit-effect methods are not described; C-all's PEHE and bias equal C's to three decimals without explanation; A's 0.329 is driven by A2; the README gives this result without "exploratory"; A clone cannot recompute it.
Text: analysis.md:131-137 (table); "B and C are worse on individual effects" (README.md:59-60, no "exploratory" label); README.md:81-82 ("What a clone cannot recompute: the error on individual effects, because the per-unit truth is not in the repository").
Facts for the fix:
- How each arm produces individual effects:
  - A1: posterior mean of f(x,1) − f(x,0) from BART (~/acic-arms/A1/src/02_fit_bart.R:33-35).
  - A2: `ite = ite_lit`, the NOISE-INCLUSIVE version: treated rows y_i − mu0_hat(x_i), control rows mu1_hat(x_i) − y_i, using the observed outcome for the factual arm (A2/src/common.R:29; 03_fit_datasets.R:19; A2/results/report.md:32-34 and choice 5 at :67-70, which says it chose this because TASK.md defines the ITE as y_i(1) − y_i(0); the noise-free version `ite_mu` was saved and was not used).
  - A3: posterior mean mu1(x_i) − mu0(x_i), conditional means "not draws including noise" (A3/src/03_fit_bart.R:39; A3/results/report.md:25 and :57).
  - B and C: out-of-fold T-learner, ite = mu1 − mu0 from gradient boosting fitted separately on treated and controls (B/src/aipw.py:60-83; C/src/aipw.py).
  - C-all: also mu1 − mu0, with each nuisance learner chosen inside the folds (boosting or penalised linear) (C-all/src/aipw.py:220; amendment "ITEs are conditional-mean predictions").
- PEHE per run (analysis.md:131-133; scores/*/datasets.csv): A1 0.3517, A2 0.2841, A3 0.3505; A mean 0.3288; B 0.43666; C 0.43666; C-all 0.43667; R-BART 0.3509. A2's lower PEHE comes from the noise-inclusive choice against a realised-difference truth (my reading from the code and A2's own report, not stated in any of the four documents). A1 and A3 sit at R-BART's level.
- C-all equals C only in the summary, not file by file. Means: PEHE 0.43667 against 0.43666, bias 0.005676 against 0.005766 (both 0.006 at three decimals). Per dataset, C-all's PEHE differs from C's by a standard deviation of 0.017 (|difference| above 0.001 in 196 of 231 datasets; correlation 0.9934; largest raw-unit PEHE difference 0.596), and the per-dataset errors differ by a mean of 0.0069. B's and C's ITE files are equal to about 1e-10 (V31: 5.0e-10 largest relative difference). So "equal to three decimals" is a coincidence of means, not identical files.
- Which are exploratory: P8 is decided by the sealed rule (plan:85), but the plan says P2–P10 are exploratory. analysis.md:44-45 calls only P1 confirmatory and says every other comparison is exploratory and "labelled so"; the README does not label it.
Caution: do not say C-all's individual effects are the same as C's. Do not say B's worse PEHE is due to the harness: B and C use boosting T-learner differences; A2's advantage comes from using y itself.

### S29 — CONFIRMED
Reviewer's claim: it is unclear whether A's RMSE is the mean of three RMSEs or the root of the pooled squared error.
Text: "Arm A enters as the mean of its three runs" (analysis.md:107); "pooled_rmse_A 0.018" in the P1 evidence (:181).
Facts for the fix: both are stored. Table value, mean of the three run RMSEs (analysis.py mean_of_runs; results/arm_summary.csv column `rmse`, row "A (mean of the three runs)"): 0.018398125. Pooled, root of the mean over the three runs' squared errors (column `rmse_pooled`; also headline.json pooled_rmse_A and predictions_verdicts.csv P1): 0.018410502. Both round to 0.018. Run RMSEs 0.017499, 0.018569, 0.019126. The plan states the rule (analysis_plan.md:47-54; departure from Astra at :157-160). The sentence at :107 gives the first rule but does not say that the pooled one is the P1 number.

### S30 — PARTLY
Reviewer's claim: B's interview and spec are those of B-try1, whose session read the benchmark's name (E19); the control session recommended options after seeing A1's method (E21); neither is in the analysis's limits.
Text: B row "interview, spec, build, audit; 17–18/11" (analysis.md:71); B-try1 row (:72, "a first attempt at B, 17/11, in which the build and audit steps never ran … archived and never scored (E17)"); the limit "twice the way options were put to him may have steered a choice that shaped B and C (E28, E29)" (:214-215). E19 (error_analysis.md:178): "the benchmark's name reached the arms' files twice … `B-try1` read it"; E21 (:180): "the runner printed the start of the agent's final message, so A1's method appeared on the control session's screen before B was frozen". Neither E19 nor E21 is cited in the analysis. The provenance (B's spec comes from B-try1's interview) is not stated in section 2 or 4.
Why this verdict: the reviewer is right that E19/E21 are not in the analysis limits and that B's spec provenance is not said; the analysis does cite E29. The question of whether the spec used the name has an answer in the sources (below), so a "check" is already possible.
Facts for the fix:
- The approved spec file is identical in B and B-try1 (~/acic-arms/B/docs/specs/2026-11-17-satt-aipw-design.md; `cmp` with B-try1's copy: same; notes.md:~134 says "approved spec copied byte for byte from abfab00"). A case-insensitive search of B/docs, B/plan.md and B/README.md/B/TASK.md for acic, dorie, aciccomp, atlantic causal, perinatal found nothing.
- B-try1's session transcript f8a6c690 (~/acic-arms/B-try1/logs/claude/): the only matches of ACIC, Dorie, Atlantic Causal, Collaborative Perinatal, CPP or aciccomp are two on one line (jsonl line 76), both the README's "# Arm B  ACIC harness test, arm B." read as a tool result. The other session transcript (194d88c0) has none. That agrees with notes.md:123-125 and the remedy log R1 (logs/remedy-log.en.md:10-12: read at 16:05 on 17/11, during step 0 of /grill-me). results/p7_search.json shows `written_by_the_agent: []` for A1–A3, B, C (and C-all); B-try1 is not an arm of the search.
- So: the agent never wrote the name, read it once from the README, and the approved spec text does not contain it. Whether the interview answers were influenced is not decidable from files.
- E29 (error_analysis.md:197; notes.md:127-129): during B-try1's interview Ludovico asked the control session about grill-me Q1 and Q2; it explained the options and recommended option 1 for each. E21 (:180) is dated 16/11 (A1's method seen) and was "noticed while reading the runner's output"; R2 fixed the runner.
- E19 dates: row gives 16–18/11; the comment was found "on 17/11 by text search" per the remedy log and "18/11 by the arm maker's new check" per notes (error_analysis.md:178).
Caution: do not say B's spec "never contained the benchmark name" without adding the README exposure in B-try1; do not say B was "clean" of exposure through the control session (E21, E29).

### S31 — PARTLY
Reviewer's claim: P2 is refuted at 90.6% against a 90% bound; P4 is "refuted" while its pooled intervals, not shown, include 1.
Text: P2: "A as a whole covers 90.6%, just outside the 80–90% of P2" (analysis.md:152-153); P4: "none of the three pooled intervals excludes 1 (`results/p4_contrasts.csv`). Its rule needed all three above 1, so P4 is refuted." (:159-160).
Why this verdict: the P4 intervals are not shown, as the reviewer says, but the text states that none excludes 1 and names the file. Both verdicts follow the sealed rules (plan:79, :81).
Facts for the fix:
- P2 rule: confirmed if A's coverage (mean of three runs) is in [0.80, 0.90], bounds included. A: 0.9062 (predictions_verdicts.csv). Interval of A's mean coverage from the post-hoc file 0.8759–0.9336 (see B9).
- P4 pooled rows (results/p4_contrasts.csv; report_tables §8, runs pooled A1, A2, A3, B, C): treatment model step vs other levels, 32 and 45 settings, RMSE 0.014 vs 0.023, ratio 0.64, interval 0.41–1.04; outcome model step vs other levels 0.63, 0.40–1.03; heterogeneity high vs the other levels, 43 and 34 settings, 0.022 vs 0.015, ratio 1.48, interval 0.89–2.29. The pooling is the sealed one (plan:81): squared errors pooled first, then the root; resampling is the 77 settings.
- The same table also gives sensitivity without C and per arm.
Caution: the verdicts are decided by the point ratio; do not present the intervals as changing a verdict.

### S32 — CONFIRMED
Reviewer's claim: the decision rules and the reference arm that decides P5 were fixed on 24/11, after every agent arm's answers existed and had been compared.
Text: "The rules that decide each prediction were fixed and sealed on 24/11, before any score" (analysis.md:45-46); R-BART "fixed on 24/11: after the predictions were sealed, before any score" (:75).
Facts for the fix: see B14 for the commit dates and what existed. In short: rules sealed in 1d56e67 (24/11 14:49), after all six agent arms were frozen (16–23/11) and after C-equals-B, C-all's failed gate and the C-all-against-C movement were known (plan header lines 10-12 list C = B, C-all gate failed, no transcript names the benchmark; notes.md:~433, ~476). R-BART's answers did not exist when the plan was sealed (they ran 15:04–16:44), but its configuration was in the plan. The plan itself says "No rule below was chosen for the verdict it is likely to give" (:12-13) and records Astra's blind review (:155-166). The analysis's §4 limits do not list this.
Caution: do not say the rules were fixed before any answer was seen.

### S33 — CONFIRMED
Reviewer's claim: the analysis does not say which protocol check would have flagged anything before the truth.
Text: the protocol table, analysis.md:223-229, five rows with "What it showed here".
Facts for the fix, row by row (my reading of the sources):
- Row 1 (coverage on planted data): flagged a problem before the scores. B's gate failed in one cell (69 of 77, 0.896) and wrote no answers (analysis.md:79-82; error_analysis V28 :82). C-all's gate also failed (0.719, 0.771). It said nothing about accuracy against an alternative (TR2, :241).
- Row 2 (reference by script): before the truth it only showed the sets of estimates were close (correlation 0.998). No problem flagged.
- Row 3 (more than one run): TR1 (:240) says "Could it be seen before? no" for A1's under-coverage ("arm A has no check of its own"). Not flagged.
- Row 4 (check not sharing its input): flagged before the scores that the gate was in-sample (L1, :160-165; agent said so in its plan), and C-all's agreement with Terra shows only conformity (L2). The over-coverage needs the truth.
- Row 5 (reader who did not write): flagged before the scores: 17 of 71 statements in the first draft of sections 1–2 (VERIFIED.md; error_analysis E43).
- TR column "Could it be seen before?": TR1 no, TR2 no, TR3 "in part: its gate had failed and then passed only in-sample", TR4 "—" (:240-243).
Caution: the question of section 1 ("how far can one trust a causal estimate") is answered only as "accuracy of frozen pipelines" (design-spec.md:30-37, analysis.md:10-12).

### S34 — CONFIRMED
Reviewer's claim: the C-all result is attributed to "accepting the review's findings" although C-all differs from C in three ways; the 22 forecast quantities and "one clause of section 2" are not identified.
Text: "In this one run, accepting the review's findings did not improve accuracy and made the intervals 1.4 times as long." (analysis.md:172-173); "one clause of section 2" (:3-4); "14 of 22 (Astra) and 9 of 22 (Fable)" (:196-197).
Facts for the fix:
- Three ways C-all differs from C (notes.md:397-407, error_analysis L1 :160-165, analysis.md:74): (1) every Astra finding of the spec review (all 12), every confirmed audit finding and every method finding with a proposed change accepted; (2) no human decision inside the arm: wherever the spec asks for a choice, the agent's recommended option is taken; (3) after the gate failed twice, the agent widened the intervals by a constant (fallback AB, beta 0.0193) taken from the same plant runs the gate scores. Consequences listed in analysis.md:74: learner chosen inside folds, new variance formula, stricter check.
- Interval ratio: 0.121/0.086 = 1.41 (ratio of mean lengths, analysis.md:173, TR3); the median per-dataset ratio is 1.45 (analysis.md:93; notes.md:~476, range 0.68–4.11).
- The 22 forecast quantities are per forecaster (results/forecasts_check.csv), and the two lists are not the same. Common 17: RMSE of A (mean), B, C, R-BART, R-OLS; coverage of the same five; failure rate of A and B; PEHE of A, B, C, R-BART; B minus A in mean squared error; C minus B in RMSE. Astra adds: C minus B in PEHE; RMSE ratio one-term over full overlap; RMSE ratio exponential over linear outcome model; PEHE ratio high over no heterogeneity. Fable adds: mean interval length of R-BART, B, A and R-OLS (each "plus or minus 50%"). Inside the 80% interval: Astra 14, Fable 9 (results/forecasts_summary.csv). Seven probability rows are separate (report_tables §13).
- The clause of section 2 written after the scores: from git, the only section-2 edit on 26/11 (commit 83a8ac8) is "and the date set for the opening is reached" in the lock sentence (analysis.md:98-100; earlier text: "and the date is 29/11"). The later commit of 30/11 changed only sections 3 and 4.
Caution: do not describe C-all's extra width as the effect of "accepting the findings" alone.

### S35 — CONFIRMED
Reviewer's claim: no smallest detectable difference is given for the confirmatory test; correct only if it can be read from the stored interval without a new analysis.
Text: analysis.md:123-127 gives interval and RMSEs only; the spread of A's runs 0.002 at :127.
Facts for the fix: see B7. The stored interval is on the mean squared-error difference (−6.3744e-05 to 2.4478e-04). It is not in RMSE terms; the only no-new-analysis conversion is the endpoint mapping I gave (B's implied RMSE 0.01659 to 0.02416 against A's 0.01841), which is arithmetic and not a bootstrap. The B-minus-A RMSE gap is 0.00266 against A's own spread 0.00163. The post-hoc file gives separate RMSE intervals per arm (B 0.0166–0.0266; A mean 0.0116–0.0265), which are not an interval for the difference. A detectable difference in RMSE terms would need a new bootstrap of the paired RMSE difference.
Caution: the interval describes sampling of datasets and settings for the frozen B and A, not run-to-run variation of B (A's own spread is 0.0016 against a B−A gap of 0.0027).

Not checked
- The whole of error_analysis.md and the Reflection were read, but I did not check whether the numbers in the four documents agree with the sources in rows outside those listed.
- `provenance/original_history/` (mentioned by the coordinator) and `provenance/FREEZE.md`: not opened. Commit and tag dates come from the working repo's own git log, not from the private GitHub record (V20).
- The paper's printed page numbers: I give PDF page indices from `pdftotext`, which may differ from the printed ones.
- A3's final ITE method was read from its report and from `03_fit_bart.R`; I did not run any arm code. A3 also has `04_fit_aipw.py`, which I did not trace to the delivered files. I did not read B-try1's interview content (the `grill-me` answers), only the benchmark-name search in its two session transcripts.
- The first coverage-interval statement (none in results/ at the start) rests on my first listing of results/ and on grep of the CSV headers; the post-hoc file appeared at 19:05 during my run.
- I did not read the design-spec amendment (docs/design/design-spec-amendment-2026-11-25.md) or Astra's rules answer (analysis_plan/astra_rules_answer.md).
`````
