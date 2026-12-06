# The decided list applied to the analysis by a subagent, with the figure (5/12)

- **When:** 2026-12-05 16:54 to 2026-12-05 16:56 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 7 Bash, 5 Read.
- **What this subagent did:** it applied to the file the list of changes Ludovico had decided on 4/12 in a review
  session, with the fixes of the checker that had read the list before (`logs/control_checks/2026-12-05-check-decided-list-*.md`).
  It edited that one file and committed nothing.
- **Checked afterwards:** by a reader with a clean context; its record and `report/VERIFIED.md` say what was found.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `a57c8a3e954d5aa2…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You edit `/Users/monacelli/Documents/acic-eval/report/analysis.md` and create exactly two new files in `/Users/monacelli/Documents/acic-eval`: `figure_arms.py` and `results/figure_arms.png` (the script's output). Do not modify, create or delete any other file in that repository, do not commit, do not run builds. Throwaway scripts go under `/private/tmp/claude-501/s/592274572521/scratchpad/apply-analysis/`. Report in English.

Context. `report/analysis.md` is a course project's analysis (English; 50% of the mark). The student approved a list of changes; a checker then verified the list against the result files and gave fixes. Apply the list WITH the fixes I name below, exactly, and nothing else.

Inputs (read both in full before editing):
1. The decided list, in Italian: `/Users/monacelli/Library/Application Support/Claude/side-session-notes/local_bb62344a-b48f-4d8f-91ca-4560b4122c90/proposte-analysis.md` — binding part: section 7 "Deciso da Ludovico"; 7.4 "Elenco finale" wins where the others differ (limit 2,800 words; the fourteen changes of the table in 7.2; the four sentences C3, C6, C8 first part and the half sentence in A4; the six cuts T1, T2, T3, T4, T7, T9; NOT T5, T6, T8, T10, B1, B2, B3 nor the other items it names). The English texts are in sections 2 and 3 of the file.
2. The checker's report: `/Users/monacelli/Documents/acic-eval/logs/control_checks/2026-12-05-check-decided-list-analysis.md`, section "Report". A literal copy with the list applied (before the fixes) is at `/private/tmp/claude-501/s/592274572521/scratchpad/chk-analysis/applied.md`: use it as a reference for placements, not as the result.

My decisions on the checker's points (they override the list where they differ). Numbers are the checker's item numbers:
- 1 ("In short"): apply both fixes ("B against A, the one confirmatory comparison, does not separate them"; "No agent arm is separated from R-BART on squared error, which is not proof that they are equal.").
- 2: as the checker says (the note on how the document was written goes after the Limits list, under the short bold heading).
- 3: use the checker's sentence.
- 4 ("What this answers"): (a) "every agent arm"; (b) the checker's ready text on B's cost with the 4.51 USD of B-try1; (c) "plausibly because the agent's first choice, BART, was already a strong method (not tested here)". Do NOT add the optional extra sentence "The pipelines are not separated … which is not equivalence."
- 5 (figure caption): the checker's corrected caption.
- 6 (predictions table and the sentence on where the tables come from): keep in the table the bounds of the sealed rules the checker lists (P6 "more than 0%, less than 5%", P10 "by more than 2 points", P7 "of A, B or C"); use the checker's sentence for the sources of the tables.
- 7: as in the list, with "the conditional average effect on the treated, CATT". Keep the term "second lab" wherever the current document already uses it; do not introduce "second model" in place of it.
- 8: number the five protocol rows 1–5 in the first column.
- 9: as in the list.
- 10: the checker's sentence ("both fell short of 80%, Fable clearly (9 of 22), Astra by an amount that 22 forecasts cannot separate from chance").
- 11: title "No agent arm is separated from the reference BART on squared error."
- 12, 13: as in the list.
- 14: "all three pooled intervals include 1"; full stop before "The sealed rule"; "the second lab's re-implementation of C agreed bit for bit on 76 of 77 files".
- C3, C6: as in the list. C8 first part: the checker's corrected sentences. A4 half sentence: as the student decided it ("the verdicts follow the sealed rules, and how many predictions held is not what the analysis is about").
- Cuts: T1 (parenthesis placed after "Context from the paper."), T2 exactly as in the list (do not add the checker's extra clause), T3 with "(probes: V8–V12)" added, T4, T7, T9 as in the list.
- The figure: write `figure_arms.py` in the repository root as section A3 of the list specifies and as the checker's point 6 describes: it reads only `results/posthoc_intervals.csv`, draws RMSE and coverage with their 95% intervals for A1, A2, A3, B and C (identical, one row), C-all and R-BART, computes nothing new, and writes `results/figure_arms.png`. Standard `matplotlib` (Agg backend), fixed size and dpi, no title text beyond axis labels, no personal data in the PNG metadata, English only, a short docstring saying what it reads and that it computes nothing. Run it once and look at the image yourself (Read tool) to check that labels do not overlap and that the reference line at 95% is visible. Reference it from `report/analysis.md` as `![RMSE and coverage of each arm](../results/figure_arms.png)` where the list puts the figure.

Hard rules:
- Do NOT cut or shorten anything to fit a word count. After editing, count the words the way the test does (every line of `report/analysis.md` that does not start with `|`, split on whitespace; `python3 tools/wc_sections.py report/analysis.md` gives the total) and report the number. The limit is 2,800; if you are over, report by how much and stop.
- Every number stays as it is in its source; do not round differently from the current document.
- No row is removed from a table except where the list rewrites the predictions table; ids of checks and errors (V…, E…, L…, TR…) are cited as they are.
- Never write that Ludovico ran a check.
- Match anchors ignoring line breaks; if an anchor is not found exactly once, leave that change out and report it. Wrap prose at about 118 characters; table rows on one line.

When done, report:
(a) the word count, and the count of the sections (`python3 tools/wc_sections.py report/analysis.md`);
(b) the list of headings before and after;
(c) the full final text of: "In short", "What this answers", the figure caption, the predictions table, the protocol table, and every sentence you added or changed, each under its item;
(d) every change you left out and why, every placement you had to choose;
(e) the figure: what you saw when you read the PNG, its size in bytes;
(f) `git -C /Users/monacelli/Documents/acic-eval status --short`.
`````

## Report

`````text
STATUS: the list is applied, but the count is OVER the limit: 2,886 words against 2,800 (86 over). I cut nothing and stopped there, as instructed. The figure is done.

Anchors: every anchor matched exactly once (ignoring line breaks). I used a throwaway script, `/private/tmp/claude-501/s/592274572521/scratchpad/apply-analysis/apply.py`. I rewrapped the changed paragraphs at about 118 characters. Tables stay on one line per row.

## (a) Word count
`python3 tools/wc_sections.py report/analysis.md` gives 2886 total without table rows:
- Before the first section: 194
- Section 1: 387
- Section 2: 776
- Section 3: 1036
- Section 4: 493

For reference, the original was 2,499. The checker's literal copy was 2,792, and its fixes were estimated at about +25, which would be about 2,817. I am 69 words above that estimate, mainly for these reasons:
- The longer figure caption, 84 words including "(E48)" repeated.
- The longer "What this answers", 148 words.
- The longer sentence on where the tables come from.
- The longer forecasts sentence.
- The longer C8 sentence, 44 words.
- The 4 + 6 words of alt text and the 5-word heading.

Where I could trade words, if you decide to:
- The "(E48)" repeated in the caption, about 1 word.
- The R-BART/C-all half of the C8 sentence.
- The A4 half sentence.
- The A2.1 sentence.
- The glossary is a table, so it does not count.

I did not choose any of these.

## (b) Headings
Before and after are the same five. Line numbers shift:
- `# Analysis`
- `## 1. Question and theory`
- `## 2. Data and design`
- `## 3. Results`
- `## 4. Limits and a validation protocol`

The bold labels change as follows:
- Added: "**How this document was written.**", on its own line at the end, with the original note as the paragraph below it.
- Added: "**Figure 1.**"
- Renamed: "**All agent arms are close…**" is now "**No agent arm is separated from the reference BART on squared error.**"
- Order in section 4: What this answers, then A validation protocol, then Limits, then How this document was written.

## (c) Final texts

**In short** (item 1, with both fixes)
> **In short.** *Question:* does a harness around an AI agent make the causal estimate it builds more accurate? *Test:* 231 simulated datasets with a known true effect; the agent alone (A, three runs), in the harness (B), with a second model reviewing (C, C-all), and a script with no agent as the reference (R-BART). *Result:* the test does not show it. B against A, the one confirmatory comparison, does not separate them (RMSE 0.021 against 0.018; the paired interval includes zero): the prediction that B would clearly win is refuted. No agent arm is separated from R-BART on squared error, which is not proof that they are equal. The arms differ in their intervals: those of one run of A held the true effect in 79.7% of the datasets, against 95.7% or more for the other agent arms, and no check run before the scores showed which run. *Use:* section 4 lists five checks to ask of an agent.

Under it I added the pointer line "When each section was written, and what was added after the scores: last paragraph." Then the key line: "E, V and L numbers point to rows of `error_analysis.md` (errors, checks, limits); T numbers to sections of `notes.md`." Then the 10-row "Words used here" table, verbatim from the list, with the header "| Word | Meaning here |".

**Item 2.** The note (E45, V51, E48) is moved word for word to the end, after the Limits list. It sits under "**How this document was written.**", which is on its own line.

**Item 3**, after "(`results/comparisons.csv`).", with the checker's sentence:
> The measurement can therefore tell linear regression, a poor method here, from the good ones; among the good ones, with 231 datasets, it does not separate them.

**Item 4. What this answers**, with fixes (a), (b) and (c) and without the optional extra sentence:
> **What this answers.** The harness was predicted to win clearly, and the test, fixed before any score, does not show it. The null is informative: the same measurement separates every agent arm from linear regression, and the interval puts B's RMSE between about 0.017 and 0.024 against A's 0.018 on other datasets of this kind. It is not a finding that the harness is useless: B is not separated from A, plausibly because the agent's first choice, BART, was already a strong method (not tested here). In this one case B cost 10.04 USD, about 2.5 to 5.6 times a run of A, and the interview behind its spec (B-try1) cost 4.51 USD more, plus a person's time (see Cost). The runs differed in their intervals and, in an exploratory comparison, on individual effects; no check run before the scores showed which run of A covered too little.

My glue wording is "B is not separated from A,". It replaces the original "here the agent's first choice…" so that the "plausibly because" clause has a subject. Say if you want different glue.

**Item 5. Figure caption** (the checker's corrected one). The image line is `![RMSE and coverage of each arm](../results/figure_arms.png)`, placed after "Source: `results/arm_summary.csv`…":
> **Figure 1.** RMSE (left) and coverage of the 95% interval (right) of A1, A2, A3, B and C (identical, one row), C-all and R-BART, with their 95% intervals (`results/posthoc_intervals.csv`; added after the scores, E48). The intervals are computed one arm at a time: the comparison between arms is the paired one in the text. R-OLS (RMSE 0.141, coverage 25.5%) is off the scale; R-BART-plain is not shown. Drawn by `figure_arms.py`; no new computation, and the RMSE intervals (E48) appear here for the first time.

**Item 6. Sources sentence** (start of section 3):
> The arm table comes from `results/report_tables.md` (without some of its columns), the coverage-interval table from `results/posthoc_intervals.csv`, and the table of the predictions is reworded by hand from `results/predictions_verdicts.csv`. Errors, bias, interval length and PEHE are in outcome-SD units.

I did not use the checker's sentence verbatim. It said "The first two tables come from report_tables.md…", but the second table in section 3 is the coverage-interval one, so it contradicted itself. This version says the same thing correctly.

**Predictions table** (12 rows, header "Prediction | Verdict | What was observed", bounds kept):
```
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
```

**Item 7**
- The row "three independent headless runs of the same prompt, 16/11" is now "three independent runs of the same prompt with no person in the loop, 16/11".
- The Measures sentence now reads "the paper's other target (the conditional average effect on the treated, CATT)".
- "The second lab (exploratory)" is unchanged.
- Protocol row 4 keeps "the second lab's".

**Item 8**
- Protocol table, columns now in this order: "Check to ask for | Did it flag a problem before the truth? | What it showed here".
- The five rows are numbered "1. " to "5. " in the first column.

**Protocol table** (rows 1 to 5, cells shortened with "…" where unchanged text is long; the full text is in the file):
```
| Check to ask for | Did it flag a problem before the truth? | What it showed here |
| 1. Coverage on data with a planted, known effect, with the threshold fixed before the run | yes, it failed: once in B, twice in C-all. Whether those failures pointed to a real fault cannot be told from one run per arm (measured coverage 95.7% and 98.3%) | B's check failed once and was fixed… (`results/own_validation.csv`) |
| 2. A reference computed by script, with no agent, on the same data | no | R-BART: RMSE 0.019 against B's 0.021… |
| 3. More than one run of the same prompt | in part: the disagreement on the interval was visible without the truth; which run was right needed it | three runs of A agree on accuracy (RMSE 0.017 to 0.019) and not on the interval: one kept BART's (length 0.029), two widened it (0.070), and the coverage was 79.7%, 96.5%, 95.7% |
| 4. A check that does not share its input with what it checks | in part: the agent declared the in-sample pass; what it cost needed the truth | the exploratory arm C-all's check passed only with a constant taken from the check's own data, and the intervals then covered 98.3% (96.5% to 99.6%); the second lab's re-implementation of C agreed bit for bit on 76 of 77 files because the spec left it no room (`error_analysis.md`, L1, L2) |
| 5. A reader who did not write the document, for every number | yes | the first draft of sections 1 and 2 had 17 of 71 statements not fully supported… |
```

**Item 9.** Row 3 is as in the table above. It is the list's text, with the cells swapped to follow the new column order.

**Item 10** (end of the predictions source line):
> Three of the twelve are confirmed (P3, P11, P12); the verdicts follow the sealed rules, and how many predictions held is not what the analysis is about. Each model made 22 numeric forecasts with an 80% interval; 14 of Astra's and 9 of Fable's hold the observed value, where about 18 would be expected: both fell short of 80%, Fable clearly (9 of 22), Astra by an amount that 22 forecasts cannot separate from chance (`results/forecasts_check.csv`).

This also covers the A4 half sentence, worded as the student decided it.

**Item 11.** Title: "**No agent arm is separated from the reference BART on squared error.**"

**Item 12** (P5): "P5 is refuted on the point values: neither B nor C is below R-BART, and the paired interval includes zero."

**Item 13** (Limits bullet): "The differences in accuracy among the agent arms are small, and the paired comparisons that were run on 231 datasets in 77 settings do not separate them."

**Item 14** (P4, section 3):
> The sealed rule decides on the ratios themselves: all three had to be above 1 and two are below, so P4 is refuted. The intervals only describe the uncertainty, and all three pooled intervals include 1 (`results/p4_contrasts.csv`).

The full stop before "The sealed rule" replaces the original semicolon. Protocol row 4 has "the second lab's re-implementation of C agreed bit for bit on 76 of 77 files".

**C3.** Row 1 of the protocol, text above.

**C6:**
> A's mean owes much to A2 (0.284), the one run that built its unit effects from the observed outcome; that fits a target that includes the noise, but nothing here isolates it. A1 and A3 are level with the reference BART (0.351), and B is above each of the three runs. C-all's PEHE equals C's in the mean (0.437), not dataset by dataset.

**C8 first part** (new paragraph under the coverage table, with the checker's corrected sentences):
> A1 kept BART's interval as it is; its coverage, 79.7%, is just below the 0.81 to 0.88 the paper reports for its plain BART variants (`baseline/agreed.csv`). R-BART's coverage (87.4%) is also below 95%, with an interval that excludes 95%, and C-all's (98.3%) is above.

**Cuts**
- T1: the sentence "The paper's figures enter only as context…" is removed. After "**Context from the paper.**" I put "(Context only: the quantitative reference is R; design spec, decision 13.)".
- T2: "- The headline number was recomputed three times, all after the scores (V41, V47, V52)."
- T3: "**Isolation and order.** No arm could read the truth, the seed plan or the scorer (probes: V8–V12), and every scored arm was frozen before any score existed; a lock in the scorer enforced the order (`error_analysis.md`, V8–V12, V17–V19)."
- T4: "(RMSE 0.018398 and 0.018411)" removed.
- T7: "No answer was missing; the rule for a missing one is in the analysis plan, section 2."
- T9: "…covers 98.3% with longer intervals (0.121)."

## (d) Left out or chosen
- Nothing from the list was left out, apart from the sources sentence reworded (item 6, above).
- Placements I chose:
  - The pointer line, the key line and the glossary go right after "In short".
  - The figure and its caption go after the arm table's "Source:" line.
  - The C8 sentence goes as its own paragraph after the "Source: `results/posthoc_intervals.csv`…" paragraph.
  - The T1 parenthesis is placed straight after the bold label, as an opening parenthetical, not inside the bold.
  - The A2.1 sentence and the P5 sentence both go in the "No agent arm is separated…" paragraph, in that order.
  - The note is placed after Limits under a separate bold heading line.
  - The T3 text carries "V8–V12" twice, once in "(probes: V8–V12)" and once in the citation, because the list's own citation stays.
- The paragraph from the old "Limits" list that was rewrapped (all bullets) now has different line breaks. The words changed only in the C5 and T2 bullets.
- The file ended on a table row before. It now ends with a paragraph (the note), as the list requires.
- The "forecasts_check.csv" name is kept as in the current document. The list said `forecasts_summary.csv`.
- I did not touch `README.md`, `VERIFIED.md`, the tests or the amendment, and I did not commit or run builds.

## (e) Figure
- `/Users/monacelli/Documents/acic-eval/figure_arms.py` reads only `results/posthoc_intervals.csv`, uses the Agg backend, and writes `results/figure_arms.png`.
- Size and quality:
  - 9 x 3.6 inches at 150 dpi, 1350 x 540 pixels.
  - The PNG is 30,867 bytes.
  - The only metadata is Software=matplotlib.
- I viewed it with the Read tool. Two panels share the row labels A1, A2, A3, "B and C", C-all, R-BART.
  - Left panel, RMSE with its interval: the points sit at 0.0175 to 0.0236, and the intervals overlap.
  - Right panel, coverage with its interval, and a dashed red vertical line at 0.95 with a "95%" legend entry at lower left.
  - A1 (0.80) and R-BART (0.87) sit below the line.
  - A2, A3 and "B and C" straddle it.
  - C-all is above it.
  - No overlapping labels and no title; the axis labels are in English.
- The row label "B and C" is mine. The CSV row is "B", and C is identical, so I drew one row.

## (f) git status --short
```
 M README.md
 M notes.md
 M report/analysis.md
 M report/error_analysis.md
 M report/reflection.md
?? figure_arms.py
?? logs/control_checks/2026-12-05-apply-decided-list-error-analysis.md
?? logs/control_checks/2026-12-05-apply-decided-list-readme.md
?? logs/control_checks/2026-12-05-check-decided-list-analysis.md
?? logs/control_checks/2026-12-05-check-decided-list-error-analysis.md
?? logs/control_checks/2026-12-05-check-decided-list-readme.md
?? logs/control_checks/2026-12-05-check-decided-list-rest-of-repo.md
?? logs/control_checks/2026-12-05-check-reflection-three-sentences.md
?? results/figure_arms.png
```
`README.md`, `notes.md`, `report/error_analysis.md`, `report/reflection.md` and the `logs/control_checks/` files are not mine. They were already modified, or new, from other sessions; `notes.md` and two of the `apply-decided-list` logs were not in the session-start status. My changes are `report/analysis.md`, `figure_arms.py` and `results/figure_arms.png`.
`````
