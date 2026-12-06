# Reader's check of the changes of 5/12 in the analysis and of its figure

- **When:** 2026-12-05 16:57 to 2026-12-05 17:02 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 36 Bash, 2 Read.
- **Asked to check:** the text of `report/analysis.md` changed on 5/12 and its new figure (working tree, before the
  commit), against the result files, recomputing what could be recomputed, without reading the checks made that day
  before the change.
- **What was done with it, the same day.** Corrected with the reader's facts: "Neither A (its three runs pooled), B,
  C nor C-all is separated from R-BART" (the three runs of A are not compared one by one); B's RMSE bounds are said to
  be arithmetic on the interval's ends with A's error as observed; a second possible reason for the null result (231
  datasets cannot detect a small difference); the 4.51 USD are the whole session of B-try1, a build never scored
  included, and the Cost paragraph now gives them with the 60 minutes of clock time; A1's coverage against the
  paper's range, with the 0.88 of BART on the propensity score, and R-BART inside that range; the clause on Astra's
  forecasts and chance removed (it was a computation of that day); row 1 of the protocol says which coverage is whose;
  row 3 says that the answer files already had different interval lengths and that no record shows anyone compared
  them; "second lab" in "In short"; "harness" and "second lab" added to the table of words; the caption names the
  dashed line.
- **Not changed:** the title "No agent arm is separated from the reference BART on squared error" (the paragraph
  under it lists the comparisons that were run); what the cuts removed and the error analysis still states (the
  probes behind the isolation, what V41 does not check, the rule for a missing answer, the ratio 1.41); P7's wording
  in the table of the predictions; terms used before their definition (PEHE, the spread across A's runs, gate).
- **Not checked again:** the corrections above.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `3494ae67db2d9e15…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only reader with a clean context. Do not modify, create or delete any file in `/Users/monacelli/Documents/acic-eval`, do not commit, run no script of the repository that writes files (do NOT run `figure_arms.py`; read-only ones such as `python3 tools/wc_sections.py report/analysis.md` are fine). Your own throwaway scripts go under `/private/tmp/claude-501/s/592274572521/scratchpad/reader-analysis-5dec/` only. Write your report in English.

Repository: `/Users/monacelli/Documents/acic-eval` (a student's course project: an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets; arms A1–A3 = the agent alone, B = the agent in a harness, C = B plus a second lab, C-all = exploratory, R-BART / R-BART-plain / R-OLS = reference scripts with no agent). `report/analysis.md` (50% of the mark: "The analysis is appropriate to the data and to the question asked, and the results are interpreted correctly") was changed today (5/12/2026) in the working tree and is not committed; a figure was added (`figure_arms.py`, `results/figure_arms.png`). The diff against HEAD is `/private/tmp/claude-501/s/592274572521/scratchpad/analysis_5dec.diff`; `git show HEAD:report/analysis.md` gives the earlier text. Do not read the files dated 2026-12-05 in `logs/control_checks/`: your reading must be independent. Your job is to find what is wrong, stronger than its source, unsupported, dangling or unclear in the NEW text. Open the source each time and recompute what can be recomputed.

1. Every new or changed sentence in the diff, one by one: SUPPORTED, STRONGER THAN ITS SOURCE, WRONG or NO SOURCE FOUND. Sources: `results/arm_summary.csv`, `results/comparisons.csv`, `results/posthoc_intervals.csv`, `results/predictions_verdicts.csv`, `results/p4_contrasts.csv`, `results/forecasts_check.csv` and `results/forecasts_summary.csv`, `results/own_validation.csv`, `results/report_tables.md`, `scores/` (per-dataset files), `costs/per_arm.csv`, `costs/interventions.csv`, `baseline/agreed.csv`, `analysis_plan/analysis_plan.md`, `predictions/`, `report/error_analysis.md` (rows cited by id), `notes.md` (sections T2, T3, T6 and others cited). In particular: the new "In short" (each of its statements); "What this answers" (the bounds 0.017 and 0.024 for B's RMSE; "about 2.5 to 5.6 times a run of A"; the 4.51 USD of B-try1; the clause "plausibly because …(not tested here)"); the forecast sentence ("about 18 would be expected … Fable clearly (9 of 22), Astra by an amount that 22 forecasts cannot separate from chance"); the sentences on PEHE (A2 0.284; A1, A3 and R-BART; "B is above each of the three runs"; "equals C's in the mean (0.437), not dataset by dataset": recompute from `scores/C/` and `scores/C-all/`); the sentences under the coverage table on A1, the paper's range and R-BART.
2. The table of the predictions, rewritten by hand: each of its twelve rows against `results/predictions_verdicts.csv` and against the wording of the sealed predictions (`predictions/ludovico.md`, `predictions/ludovico_Call.md`) and of the rules in the analysis plan: any number changed, any bound of a rule dropped, any verdict stated differently?
3. The table "Words used here" and the key line on ids: each definition against `README.md` ("Words used here"), `report/error_analysis.md` and the body of the analysis itself. Any term the document still uses before or without defining it?
4. The table of the validation protocol (five numbered rows, columns reordered): compare each cell with the HEAD version; which cells changed in meaning, and is each change supported (rows 1, 3 and 4 in particular)?
5. The figure. Read `figure_arms.py`: does it read only `results/posthoc_intervals.csv` and compute nothing new? Look at `results/figure_arms.png` (Read tool): do the plotted points and intervals agree with the csv (give the csv values for each row)? Does the caption describe exactly what is drawn? Is the relative link `../results/figure_arms.png` right from `report/analysis.md`?
6. What the earlier text said that the new one no longer says: list every caveat, limit or declared deviation that was removed or weakened by the cuts (the sentences on the missing-answer rule, the two RMSE values of A, the isolation paragraph, the three recomputations, the ratio 1.41, the paper as context) and say whether it is still stated somewhere in the document or in `report/error_analysis.md`.
7. Internal consistency after the change: the same quantity given with two different values or two different names anywhere in the document; references to sections, rows (E…, V…, L…, TR…, P…) and files that do not exist (check each id against `report/error_analysis.md` and each path on disk).
8. Cross-document: compare with `README.md`, `report/error_analysis.md` and `report/reflection.md` as they are in the working tree now (they were also changed today): any contradiction in numbers, in the names of things ("second lab" / "second model"), in what the confirmatory test is said to show?
9. Word count: `python3 tools/wc_sections.py report/analysis.md` (report the total and the per-section numbers). Then name the sentences or clauses, added today, that say the same thing twice or could be shorter with no loss of content, with the saving in words for each (do not rewrite the student's decided sentences: only point).
10. Read the first screen (title to the end of "Words used here") as a grader with two minutes who has not seen the project: is anything unclear or misleading? At most six points, the most serious first.

Report format: numbered as above; for each statement the verdict and the file and line (or the command and its output) you relied on; for every problem, the smallest correction that would make the text true, in English. Then what you did not check. Brief; no praise.
`````

## Report

`````text
READ-ONLY REPORT on report/analysis.md (working tree, 5/12). Nothing in the repo was modified. I did not open logs/control_checks/2026-12-05-*. I did not run figure_arms.py. Line numbers are those of the current file.

**1. New or changed sentences**

SUPPORTED, checked against results/ and recomputed where possible:
- In short (l.3-10), each statement.
  - RMSE 0.021 vs 0.018, and the paired interval includes zero (comparisons.csv).
  - A1 coverage 79.7% against 95.7% or more for A2, A3, B, C and C-all (arm_summary.csv).
- Bounds 0.017 and 0.024 (l.158, 273). Recomputed: sqrt(0.00033895 + (-6.37e-5)) = 0.0166 and sqrt(0.00033895 + 2.45e-4) = 0.0242.
- "About 2.5 to 5.6 times a run of A": 10.04/3.99 = 2.52 and 10.04/1.78 = 5.64 (costs/per_arm.csv).
- 4.51 USD for B-try1: per_arm.csv gives 4.5073, and costs/README.md gives 4.51.
- PEHE sentences (recomputed from scores/*/datasets.csv).
  - A2 0.284. A1 0.3517, A3 0.3505 and R-BART 0.3509.
  - B 0.4367 is above A1, A2 and A3 in the mean. Per dataset, B is above A1 in 92%, A2 in 98% and A3 in 92% of datasets.
  - C-all minus C: mean 1.1e-5, but all 231 datasets differ, up to 0.107 in absolute value. So "equals C's in the mean (0.437), not dataset by dataset" is true.
- Coverage sentences under the table. R-BART's interval 82.3-92.2 excludes 95. C-all's 96.5-99.6 is above. All table values match posthoc_intervals.csv.
- Forecast counts: 14 of 22 for Astra and 9 of 22 for Fable (forecasts_summary.csv); 0.8 x 22 = 17.6.
- "Fable clearly (9 of 22)": binomial P(X<=9 | n=22, p=0.8) = 6e-5.
- "No answer was missing": failure_rate is 0 for all arms. The rule is in analysis_plan section 2 (l.41, 59-62).
- P4 sentence: plan row P4, all three contrasts must be above 1.

PROBLEMS:

(a) STRONGER THAN SOURCE, "plausibly because ... (not tested here)" (l.274). It is hedged, but it offers only one explanation. The interval allows B to be about 30% worse than A (0.024 vs 0.018). Low power is an equally plausible reason. Smallest fix: "...plausibly because BART was already strong, or because 231 datasets cannot detect a small difference (neither tested here)".

(b) WRONG/misleading, 4.51 USD "the interview behind its spec (B-try1)" (l.275-276). costs/README.md l.25 and notes.md l.391 give 4.51 for the whole B-try1 session: 5.25 h span, 65 requests. That session includes the agent's own unscored implementation attempt after the spec was approved (E17). Also "(see Cost)" leads nowhere: the Cost paragraph (l.265-267) gives no B-try1 figure and no interview time. notes.md l.611-612 has 60 min of wall-clock as an upper bound on Ludovico's time for the interview. Smallest fix: "the session that produced its spec, B-try1 (including a build that was never scored), cost 4.51 USD more, plus a person's time (up to 60 minutes of interview, notes.md)", and add B-try1 4.51 to Cost.

(c) STRONGER THAN SOURCE / two intervals for B's RMSE.
- §4 (l.273) says the interval "puts B's RMSE between about 0.017 and 0.024".
- Figure 1 and posthoc_intervals.csv give B's RMSE interval as 0.0166 to 0.0266.
- The 0.017-0.024 range is arithmetic on the paired-difference ends with A's observed squared error held fixed.
- Fix: "B's RMSE would be between about 0.017 and 0.024 if A's were as observed here (A's own uncertainty not included; the one-arm interval in Figure 1 is 0.017 to 0.027)".

(d) STRONGER THAN SOURCE, "No agent arm is separated from R-BART" (In short l.7; heading l.185; also README). comparisons.csv tests only A pooled (the mean of the three runs' squared errors), B, C and C-all against R-BART. A1, A2 and A3 are not compared individually. Fix: "Neither the three runs of A pooled, nor B, C or C-all is separated from R-BART".

(e) NO SOURCE (own computation), "Astra by an amount that 22 forecasts cannot separate from chance" (l.262). forecasts_check.csv has the count only. My binomial calculation gives one-sided P(X<=14) = 0.056, with independence assumed. The forecasts are not independent: B and C are identical. Verdict: borderline, not wrong. Fix: "Astra by an amount not clearly different from chance (one-sided binomial p about 0.06 if the 22 forecasts were independent, which they are not)", or drop the Astra clause.

(f) MISLEADING by omission, "A1 ... just below the 0.81 to 0.88 the paper reports for its plain BART variants" (l.211). baseline/agreed.csv fig3: BART 0.81, BART IPTW 0.83, MChains 0.86, PScore 0.88, Xval 0.81. A1 and R-BART both use the propensity score, so the closest analogue is "BART on PScore" at 0.88. Against that, A1 is 8 points below. R-BART's 87.4% is inside the paper's range, which the next sentence does not say. A1's own interval (74.0-84.8) overlaps the range. The paragraph is headed "context only" (l.227) but is here used as a yardstick. Fix: "below the paper's 0.81 to 0.88 (0.88 for BART on the propensity score)" and add "R-BART's 87.4% is inside that range".

(g) l.211 repeats "A1 kept BART's interval as it is" from l.192 (see item 9).

**2. Table of the predictions (l.244-257)**

All 12 rows match predictions_verdicts.csv for numbers and verdicts, and match the sealed rules (ludovico.md, ludovico_Call.md, analysis_plan l.78-89). The numbers I checked:
- P1: mean difference 0.000105, interval -0.0000637 to 0.000245.
- P3: gap 2.6e-12, spread 0.0016.
- P4: ratios 0.636, 0.627 and 1.483.
- P8: 0.108, 0.096-0.120, 32.8%.
- P9: 0.0026.
- P10: distances 0.7 and 3.3 points.

Changes in meaning, all minor:
- P3 loses the sign of the difference (C is below B by 2.6e-12). The plan (l.80) requires the report to say it holds "almost by construction". §3 l.233-235 says "only in the sense that nothing changed".
- P6 drops "averaged over A1-A3".
- P7 paraphrases the search as "names the benchmark, its authors or the source of the covariates". The plan's search is specific strings and counts only what the agent itself wrote. That is not the same as "names", and the row does not say so.
- No rule bound was dropped.
- In the rows with "refuted if" in §1 (l.49-71), wording equals the sealed text.
- P11's "second build" and the figures 0.719 and 0.771 match plan l.88 and L1.

**3. Words used here and the key line**

- "frozen" (git tag or commit) and "sealed" (commit with its sha256) agree with README l.62-64. The README extras are dropped (hash listed in FREEZE.md).
- "control session" is consistent with README. The first mention of "Ludovico" in the document is inside this table (l.26). "Ludovico" is never introduced as the student or the person in the loop.
- "the truth" mixes in "the scores were opened on 26/11". That is a different fact. It could go in the last paragraph.
- "cell = one shape and size of planted effect" does not fit C-all's stress cells (S-extrap, S-hetero, S-both). Those are built around weak overlap (error_analysis l.174-176).
- Used but undefined:
  - "second lab" (heading l.233, table l.288). It is defined only in README l.59. In this document the same thing is called "a second model" (In short), "models of another family (Codex)" (l.37) and "second lab". Three names.
  - "harness" is used in In short before its §1 definition (l.35-37). The In short gives no hint of what it contains.
  - "cross-fitted", "plant range" (l.285), "stress cells", "SATT" (expanded only in §2), "PEHE" (P8 row, l.58, is before the §2 definition), "spread across A's runs" (P3, P9 rows, l.53, 68, before l.136), "gate" (rows P11/L1 vs "check").
- The key line says E, V and L refer to rows of error_analysis.md, and T to notes.md. All ids cited exist: E17, E19, E21, E28, E29, E43, E45, E48; V3, V8-V12, V15-V19, V26, V31, V41, V46, V47, V51, V52; L1, L2; T2, T3, T6. "1.4" is a section number and is not covered by the key line.

**4. Validation table (l.283-289)**

- Column order changed. Row 5, row 2 and the "what it showed" cells are otherwise unchanged apart from the points below.
- Row 1. "Did it flag" gains a new caveat: "Whether those failures pointed to a real fault cannot be told from one run per arm (measured coverage 95.7% and 98.3%)". "twice in C-all" is supported: L1 gives a first failure, then the fallback failed again. own_validation.csv confirms the plant ranges: B 0.9351-0.9957 (measured 0.9567 inside), C 0.9004-0.987, C-all 0.944-1.0, with C and C-all measured coverages inside. Problems: the new sentence duplicates "a description of one run per arm, not a test of the checks" in column 3. "and" is ambiguous about which arm each coverage belongs to (B 95.7, C-all 98.3).
- Row 3. WRONG/changed meaning: "no" became "in part: the disagreement on the interval was visible without the truth". Interval lengths 0.029 vs 0.070 were in the frozen answer files. Nothing in notes.md or error_analysis shows that anyone saw them before 26/11. TR1 says A1's shortfall could not be seen before. The In short sentence (l.9-10) says "no check run before the scores showed which run". Smallest fix: "in part: the answer files already showed different interval lengths (no record that anyone looked); which run was right needed the truth".
- Row 4. Only "of C" was added after "re-implementation", plus the "second lab's" wording. It is supported (V26, L2: 76 of 77 identical).
- Row 5. "17 of 71" is VERIFIED.md l.11, which is about analysis.md. E43 is about error_analysis.md's first draft (4 wrong and 7 stronger, of 77). Citing E43 beside it is a pre-existing mismatch.

**5. Figure**

- figure_arms.py reads only results/posthoc_intervals.csv. It does no statistics; it only converts to floats and builds error-bar lengths v-lo and hi-v. It draws six rows: A1, A2, A3, B ("B and C"), C-all, R-BART. The docstring matches.
- PNG read with Read, against the csv:

| Row | RMSE (interval) | Coverage (interval) |
|---|---|---|
| A1 | 0.0175 (0.0116-0.0245) | 0.797 (0.740-0.848) |
| A2 | 0.0186 (0.0112-0.0272) | 0.965 (0.939-0.987) |
| A3 | 0.0191 (0.0118-0.0278) | 0.957 (0.931-0.978) |
| B and C | 0.0211 (0.0166-0.0266) | 0.957 (0.922-0.983) |
| C-all | 0.0236 (0.0176-0.0299) | 0.983 (0.965-0.996) |
| R-BART | 0.0193 (0.0115-0.0285) | 0.874 (0.823-0.922) |

  All plotted points and bars agree with these values. The dashed line is at 0.95.
- The caption (l.179-183) is accurate for what is drawn. It omits two things: the dashed red 95% line, and that the "A (mean of the three runs)" row is not drawn (only the docstring says so). "No new computation, and the RMSE intervals appear here for the first time" reads awkwardly. True: README and the report tables show only coverage intervals.
- The relative link ../results/figure_arms.png is right from report/analysis.md. The file exists.
- Not checked: whether provenance/build_repo.py includes the PNG in the submission build. README l.215 lists it.

**6. What was removed or weakened**

- Missing-answer rule: now only "analysis plan, section 2". The R-OLS fill and the PEHE drop (plan l.59-62) are gone from analysis.md. comparisons.csv and report_tables.md still carry "filled with R-OLS" rows with no explanation in the analysis. No dataset was missing, so the effect is nil.
- Two RMSE values for A (0.018398 and 0.018411): gone. The distinction (mean of runs vs pooled squared errors) is still stated at l.136-137. Both round to 0.018. The values are in headline.json and results.
- Isolation paragraph:
  - Dropped: the probes before the first run and before C; the check of each arm's tool calls after its run (V9); the lock's three conditions (seals intact, every arm frozen, date reached).
  - Now unqualified: "No arm could read the truth...".
  - Sources: E23 (default read-only mode failed the Codex probe) and E18 (B-try1 failed V9) are in error_analysis only.
  - E45 (date moved) is in Limits (l.306-307), so "a lock enforced the order" is slightly generous.
- Three recomputations: only "(V41, V47, V52)" remains, with no hint that V41 does not check pairing or that V52 shares definitions. Still stated in error_analysis V41 and V52.
- Ratio 1.41: gone. TR3 (error_analysis) still gives 1.4 (0.121/0.086). Table l.169-170 has both lengths. The 1.45 (median per dataset, l.124-125) remains. No conflict. reflection.md gives 1.44, which is the widening of C-all's own intervals before vs after (L1); that is a different comparison, though a grader may notice.
- Paper as context: "means over 7,700 datasets against our 231" is cut from §2 (the spec decision 13 wording). Now only "Over 7,700 datasets" remains and "against our 231" is gone, while the A1 sentence uses the paper as a yardstick (see 1(f)).

Net: the cuts remove nothing that is false. They weaken the visible defence of isolation and the independence of the recomputations. All of it is still stated in error_analysis.md.

**7. Internal consistency**

- B's RMSE has two intervals (see 1(c)).
- Three names for Codex's role (see 3).
- "A (mean of the three runs)" RMSE is 0.0184 and the pooled value 0.0184 both print as 0.018. OK.
- Stray space before the full stop at l.137: "per dataset first ."
- The pointer "last paragraph" (l.12) leads to a paragraph headed "How this document was written" (l.310) and sits after the glossary, so it is easy to miss.
- All error_analysis ids resolve (see 3). "notes.md, C-all" and "notes.md, 24/11" resolve to sections "Exploratory arm C-all" and l.537.
- `arms/B/results/report.md` and the A1 and C-all equivalents do not exist in this working tree. arms/ holds only README.md. They exist in ~/acic-arms/*/results/report.md, so they are presumably in the built repo. This is pre-existing. I did not check the built repo.
- Other paths exist: docs/design/design-spec.md, TASK.md, seeds.json, generate.R, score.py, results/headline.json, report/VERIFIED.md, baseline/agreed.csv, analysis_plan/analysis_plan.md.
- report/VERIFIED.md (hash and "2,115 words") was not updated for today's changes. It is stale. README l.272 mentions a reader for 5/12.

**8. Cross-document (README, error_analysis, reflection)**

- Numbers agree. The README table matches (coverage intervals, lengths, RMSEs). error_analysis TR2-TR4 agree: 9 of 12 refuted, 14 and 9 of 22, 1.4 times.
- Names: README and error_analysis use "second lab"; the analysis mixes three terms. Minor.
- README l.9 and l.11-13 repeat the overreach "No agent arm is separated from the reference BART". The analysis plan and reflection do not conflict.
- The confirmatory test is described the same way everywhere (does not separate; allows a small advantage or a larger disadvantage). reflection.md says the interval "allowed an advantage for either configuration", which is consistent.
- No contradiction found.

**9. Word count**

`python3 tools/wc_sections.py report/analysis.md`:
- Before the first section: 194
- §1: 387
- §2: 776
- §3: 1036
- §4: 493
- Total without table rows: 2886

HEAD was 2499. `wc -w` including tables: 4737, against 3943 in HEAD. Tool output order was 194/387/776/1036/493; note that the sum of the printed section totals is 2886.

Redundant or shortenable added text, with approximate savings:
- l.211 repeats l.192 "A1 kept BART's interval as it is": about 13 words.
- §4 closing sentence "The runs differed in their intervals ... which run of A covered too little" (l.277-278), already in In short and §3: about 28.
- §4 "The null is informative: ... on other datasets of this kind" (l.272-273) repeats l.157-158: about 20 (if the 0.017/0.024 bounds stay once).
- Validation row 1, column 2 new caveat, duplicates column 3: about 21.
- l.259-260 "the verdicts follow the sealed rules, and how many predictions held is not what the analysis is about": about 18.
- Figure caption: "The intervals are computed one arm at a time: the comparison between arms is the paired one in the text" (l.181-182) duplicates l.205-207: about 20. "Drawn by figure_arms.py; no new computation, and the RMSE intervals (E48) appear here for the first time" (l.182-183): E48 is cited twice: about 8-10.
- P4 paragraph l.223-225 and the P4 table row both state "all three above 1": about 10.
- "A's mean owes much to A2 ..." duplicates the P8 row: about 8.

Total: about 140 words.

**10. First screen, as a grader**

1. "Harness", "R-BART/BART" and "second model reviewing" in the In short are not explained. The glossary defines BART/AIPW but not "harness". A two-minute reader cannot tell what B is.
2. "The test does not show it" can be read as "no effect". The In short omits that the interval is wide (B anywhere from about 0.017 to 0.024, vs A 0.018). "Not proof they are equal" is there only for R-BART.
3. "No agent arm is separated from R-BART" overstates (see 1(d)). "Squared error" vs "RMSE" is used without explaining the link.
4. The glossary mixes terms the reader needs now (RMSE, coverage, paired) with terms they will not meet until §2 (planted data, cell, control session, BART/AIPW). Meanwhile "harness", "second lab", "SATT" and "PEHE" are missing. "The truth" carries the unrelated date of 26/11. "Ludovico" appears before he is introduced.
5. The key line points to `error_analysis.md` and `notes.md` without saying what they are. The reader needs the README for that.
6. "Last paragraph" as a forward pointer is cryptic. The paragraph is titled "How this document was written".

**Not checked**
- The built submission repository.
- The 17/71 statement counts in VERIFIED.md.
- design-spec decisions 4-8 line by line.
- Whether the 77 development / measurement counts and the 4,802 rows, 58 covariates (§2) are right. These sentences were unchanged and not in scope.
- The binomial test for the forecast sentence uses my own assumption of independence.
`````
