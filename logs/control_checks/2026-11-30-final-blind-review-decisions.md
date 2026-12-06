# Final blind review: the gaps and what is decided for each

The two reviews are in `2026-11-30-final-blind-review.md`, unchanged. This file sorts their rows and records the
decision on each (spec, decision 15 and done criterion 7; amendment, N12 and D12): **a gap flagged by both reviewers
is corrected; a gap flagged by one is decided by Ludovico, and the decision is written here.**

- **Who sorted the rows:** the control session (Claude Fable 5.2), which wrote three of the four documents. It is not
  a blind reader. The sorting is a judgement and can be checked against the two reviews.
- **The rule used.** "Both": the two reviews name the same gap in the same passage or result, even when they ask for
  different things to close it. "One": only one review names it. When the two reviews fault the same passage for
  different reasons, each reason is a row of "one", with the other review's row named next to it.
- **Ids.** Astra's rows are `V1`–`V7`, `A1`–`A9`, `R1`–`R4` and `X1`–`X5` (its list "Across the documents", in
  order). Fable's are `V-1`–`V-10`, `A-1`–`A-10`, `R-1`–`R-9` and `X-1`–`X-13`.
- **Checked on the sources.** Before anything was changed, three readers with a clean context (Claude Sonnet 5.5)
  checked 55 of the 58 rows against the text and the sources, and for S1 to S3 located the passages only
  (`…-check-review-gaps-verification.md`, `-analysis.md`, `-reflection.md`): none of the 55 is unfounded; 12 are true
  only in part (B4, B6, B7, B11, S7, S8, S21, S22, S30,
  S31, S36, S43).
- **Ludovico's decision, 30/11, in chat:** "redo a detailed check, then apply what is recommended". It covers the
  rows of section 2 whose proposal is to correct, and for B9 the intervals. S1, S2 and S3 are his own to answer and
  are still open; the facts written for S5 wait for his confirmation.
- **State on the evening of 30/11:** the column "Decision" says what was done. Open: B5 (the fresh clone), part of
  B3, S1 to S3, the confirmation of S5, the approvals of S19, and Ludovico's reading of the revised Reflection.
- **3/12:** S1 to S3 closed (rows below). The Reflection is now Ludovico's own page, so his reading of Codex's revision
  no longer applies.
- **3–4/12:** S5 confirmed by Ludovico on 3/12 (the three things the README says the instructor allowed in class); the
  two reports, corrected on 3/12 after four read-only readers, approved by him on 4/12 (S19). B5 was run again on 3/12
  on a second trial build; the run on the final build is recorded in the evaluator's own history, after this file.

## 1. Flagged by both: to be corrected

| id | Astra | Fable | The gap | What closes it | Decision |
|---|---|---|---|---|---|
| B1 | V1 | V-2 | No check independent of `score.py` shows that each estimate is paired with the right truth: V41 (`recompute_headline.py`) starts from `scores/<arm>/datasets.csv`, which `score.py` wrote | a recomputation that starts from each arm's `answers/` and `truth/datasets.csv`, joins by dataset id and counts missing and duplicate ids | corrected on 30/11: V47 (`recompute_from_answers.py`, with a test that makes it fail) |
| B2 | V2 | V-8 | The check on planted data (V28; analysis, section 2, "B stopped at its own check") is not described enough to judge what it tests: target quantity, how the outcomes are planted, cells, draws, pooled runs, relation to the measurement settings | a compact description of the plant experiment and its terms | corrected: error analysis, "What the gate of V28 is"; analysis, section 2 |
| B3 | V3 | A-7, V-2 | The error on individual effects, the one result whose interval excludes zero, cannot be recomputed from the repository, and no row says what checked it on the real data | the route to the per-unit truth stated and tried (`generate.R` from `seeds.json`), and the row that checked PEHE named | corrected in part: the regeneration was tried and is identical under R 4.2.3 (V48, E49), the README states the route and a list of hashes of the per-unit truth is added. Still open, and said in V47 and V48: no check of the individual-effect error on the real data other than the scorer's own tests, and no re-scoring from a regenerated truth |
| B4 | V5 | V-4 | The repeatability of B's and C's answers is not shown by the files cited (V25, E5) | a re-run of each frozen measurement script on a sample of datasets, compared with the frozen answers | corrected: V49 (B and C run again on all datasets, identical); V25 and E5 now name the receipt that shows B's second run |
| B5 | V6 | V-7 | The README's commands to reproduce the headline number are not tried in a fresh clone | the run in a fresh clone under a receipt (already in the plan of the final block) | open: it belongs to the build of the repository; the README still says the commands are not tried in a fresh clone. **Done on 3/12:** the three commands run in a fresh clone of a trial build, each with exit 0 and the clone unchanged (`tools/reproduce_in_clone.py`, receipt `reproduce-clone-trial`); the README says so. To be run again on the final build before the push |
| B6 | V7 | V-5 | What shows that seals came before runs and scores (original commit times, GitHub's activity record of the private repository) is not in what is handed in | the original commit logs with their times, and the activity record, in `provenance/`, cited by V15 and V20 | corrected: `provenance/original_history/` (commit logs with times; GitHub's activity record exported on 30/11); V15, V20 |
| B7 | A1, R4, X3 | A-3, R-7 | The headline says more than the failed test of superiority: "had no edge in accuracy" and "did not beat" are read as absence of a benefit while the interval allows both signs; the README and the Reflection give it without the one-run scope | wording kept to what the rule of P1 and its interval show; the scope (one frozen run of B, fixed order) next to the headline in each file that states it. The Reflection is Codex's text: a change there goes through Codex or is made and signed by Ludovico | corrected in the analysis (section 3, protocol table) and in the README; in the Reflection by Codex's revision, which Ludovico has not yet read |
| B8 | A2 | A-10 | P9 (C-all against C) is read in the analysis without the paired interval, which includes zero (it is only in TR3); the spread of A's three runs is not an uncertainty interval | the paired interval and its metric carried into section 3 of the analysis | corrected: analysis, section 3 |
| B9 | A3 | A-6 | Coverage is interpreted with no uncertainty ("reached nominal coverage", "over-covered"); A's 90.6% is the mean of three runs and describes none | either intervals for coverage by setting (an analysis added after the scores: a declared deviation from the sealed plan), or the wording reduced to the observed values. Which of the two: Ludovico | Ludovico, 30/11 ("apply what is recommended"): the intervals. V50, E48; table in the analysis, section 3; README |
| B10 | A4 | X-6 | Plant bias is in SD of y(0), measured bias in SD of the observed outcome: "the measured bias exceeded the plant bias" compares two scales | the two on one scale, or the comparison removed | corrected: the comparison is removed and both units are named (V45, 2.5) |
| B11 | A5 | A-1 | The documents do not say whether the generator satisfies the identifying assumptions (assignment depending only on the covariates given), nor that every dataset has the same covariate rows and that development and measurement data share the design | a limit in the analysis, from the paper and the generator | corrected: analysis, section 2 and limits |
| B12 | A7 | A-4 | P9–P12 are counted in "three of twelve" without their text and rules; P11 has no number behind it; what the three are is not said where the count is given | the four propositions with their rules, the evidence for P11, the composition of the three | corrected: analysis, sections 1 and 3; README; TR4 |
| B13 | A9 | A-10 | "None of the seven paired comparisons" does not say which seven | the list | corrected: analysis, section 3 |
| B14 | X1 | X-12, A-8 | What was sealed when is said in three ways: the README calls all twelve "sealed predictions"; V15 says "sealed before any arm ran" without restriction; the analysis says P9–P12 are later forecasts of the control session | one statement of what was sealed and when, the same in the three files | corrected: README, V15, analysis section 1 |

## 2. Flagged by one: Ludovico decides

"Mark" is the reviewer's own answer to "would it change the mark?". "Proposed" is the control session's proposal, not
a decision.

### 2.1 His own part in the work

| id | By | Mark | The gap | What closes it | Proposed | Decision |
|---|---|---|---|---|---|---|
| S1 | Fable V-1 | yes | Every check was run by a model; the criterion that asked for his own recomputation was removed after the scores | one recomputation of the headline by him, from the answers and `truth/datasets.csv`, dated | his choice; the same recomputation would also close B1 | not decided: his choice. B1 was closed by a model (V47), and the documents say that no check is his own. **Closed on 1/12, Ludovico:** no recomputation is presented as his own. The documents no longer say who ran each check (the course contact's written reply of 1/12 allows it; `notes.md`, 1/12); the headline number was recomputed once more in a spreadsheet (V52), recorded the same way |
| S2 | Fable R-1 | yes | The Reflection is a first-person page written by a model and approved unchanged: a marker cannot tell which lesson is his | text by him, or his own additions marked as his | his choice | not decided: his choice. **Closed on 3/12:** the page was written again by Ludovico, in a separate session that asked him questions block by block and applied only the cuts and corrections (grammar, words removed for the limit) he approved one by one; its numbers were compared with the sources there and again by a reader here (`notes.md`, 3/12). The page Codex wrote stays in the history |
| S3 | Astra R3 | probably | The Reflection does not say why he delegated his checks, nor which judgement his own check would add (related: Fable R-1, R-8) | his reason and the judgement he wants to keep, on the page | his choice: only he knows the reason | not decided: only he knows the reason. The revision of the Reflection was told not to invent it. **Closed on 3/12, not addressed on the page:** since 1/12 the documents do not say who ran the checks, so Ludovico's page does not discuss delegating them. It gives his own reason for one decision instead (rejecting the findings that would have changed C's estimator) |
| S4 | Fable R-8 | probably | The Reflection's thesis is not applied to the submission's own verification (V41, V42, models checking models) | the consequence for the headline number, on the page | correct, with S2 and S3 | Ludovico, 30/11: correct. Done by Codex in the revision of the Reflection |
| S5 | Fable A-2 | yes | No file says how the project relates to the brief (a dataset given by the course, OpenCode, four sessions), or whether the change was agreed. Astra lists the same point under "Could not judge" | a statement in the README | correct; the wording must say what the source is (what the instructor allowed in class, as Ludovico reports it) | Ludovico, 30/11: correct. README, "How this relates to the course's brief": it says that the source is what Ludovico reports and that nothing is written. **The facts in it wait for his confirmation.** Confirmed by him on 3/12: all three |

### 2.2 The Reflection's content

| id | By | Mark | The gap | What closes it | Proposed | Decision |
|---|---|---|---|---|---|---|
| S6 | Fable R-2 | yes | "Next time" lists procedures; it does not say what the results imply for relying on the agent alone (A matched the harness at a fraction of the cost; one of three runs under-covered with no signal) | that statement, tied to the two results | correct | Ludovico, 30/11: correct. Done by Codex in the revision |
| S7 | Astra R2 | probably | The remedy "ask the second lab to review assumptions" already existed (the blind method review); the page does not say what would change (related: Fable R-2) | the failure of review or of decision that the remedy addresses | correct, with S6 | Ludovico, 30/11: correct. Done by Codex in the revision (what changes is how findings are put and decided) |
| S8 | Astra R1 | yes | The thesis merges two things: tuning on the data that then validates, and an independent implementation of a shared specification, which is a valid check of the code and cannot see an error in the specification | the distinction, on the page | correct | Ludovico, 30/11: correct. Done by Codex in the revision (the thesis now tells the two kinds apart) |
| S9 | Fable R-3 | probably | The main result is stated with no account of why | the why, or a sentence saying the design cannot give one | correct with the second form | Ludovico, 30/11: correct, second form. Done by Codex in the revision |
| S10 | Fable R-4 | probably | "What went wrong" is only the non-independent checks; A1's under-coverage, the agent's early "done", B's bias and individual effects, the harness skipping steps, the errors in the model-written reports are absent | the classes named, or a sentence on what is left out | one sentence: the page is one page | Ludovico, 30/11: one sentence. Done by Codex in the revision |
| S11 | Fable R-5 | probably | The page uses terms it does not define and does not say what was done, how and why, which the announcement asks for | a short description of the experiment on the page | correct, within one page | Ludovico, 30/11: correct. Done by Codex in the revision, within 500 words |
| S12 | Fable R-7 | probably | "Each measured coverage fell within the range of its own plant results" and "three of the twelve" drop the caveats the reports carry (the part on "refuted" is B7) | the caveats on the page, or the two statements removed | correct | Ludovico, 30/11: correct. The two statements are removed in the revision |
| S13 | Fable R-9 | no | "followed its recommendation on a question about checking bias and coverage" has no source in the other three documents (E29 does not say what the questions were) | E29 completed, or the source named | check the source first | source checked: `notes.md`, T10, and the fact sheet carry it for one of the two questions; E29 completed |
| S14 | Astra X4 | – | The Reflection's three numbers have one collective source note | the anchors (L1, L2, TR4) next to the numbers | correct | Ludovico, 30/11: correct. Row ids in brackets in the revision |
| S15 | Fable X-13 | – | The Reflection does not mention that the scores were opened early (E45) | one clause, or left out | leave: the three other files declare it | Ludovico, 30/11: left as it is |

### 2.3 Verification: rows and records

| id | By | Mark | The gap | What closes it | Proposed | Decision |
|---|---|---|---|---|---|---|
| S16 | Fable V-2 | yes | Beyond the pairing (B1): no independent check of the bootstrap interval quoted with the headline, nor of any coverage figure | the recomputation of B1 extended to the interval and to coverage | correct with B1 | Ludovico, 30/11: correct. V47 recomputes the interval and every coverage figure |
| S17 | Fable V-3 | probably | Most rows say "control session" and give neither the model that ran the check nor the stored artifact; many cite only `notes.md` | per check, the model and the receipt or record, or "none" | correct: the information exists | Ludovico, 30/11: correct. Done in part: "Who is who" gives the five sessions with dates and models and says what a row that cites only the notes means; receipts and records are named in V21, V22, V25, V33, V39 to V42. Not done row by row for the other checks |
| S18 | Fable V-4 | probably | No format check, claims check or re-run is listed for A1–A3 (the part on B and C is B4) | the re-run of B4 extended to A | correct with B4 | Ludovico, 30/11: correct. V49 runs each A run again on three datasets and V47 checks the ids of A's answers. Not done: a check of A's claims |
| S19 | Fable V-6 | probably | No round of source checking ended with zero findings; the text of 26/11 and 30/11 is not said to be checked; the approvals of the two reports are marked as pending | a last clean-context pass on the final text, its count stated, and the approvals recorded | correct: the pass is already in the plan; the approvals are Ludovico's | Ludovico, 30/11: correct. The pass on the text of 30/11 by two readers is recorded in `report/VERIFIED.md`. The approvals are his and are open. **Given on 4/12**, for the two reports as corrected on 3/12; the reading of the removals of 1/12 is the first that found nothing contradicted (E43) |
| S20 | Fable V-8 | probably | B's gate failed and passed after draws were added and pooled, recorded as a pass with no caveat (the description is B2) | what the pooled pass can and cannot show; the pass rate on the added draws alone | correct | Ludovico, 30/11: correct. Error analysis, "What the gate of V28 is"; analysis, section 2 |
| S21 | Fable V-9 | probably | Samples without denominators (V22, V42); no disposition for the 44 audit findings and the 20 of the method review; E4 not rechecked, E2 not confirmed | denominators, a count of dispositions, what E4 leaves open | correct what the files hold; say "not traced" for the rest | Ludovico, 30/11: correct. Denominators in V22 and V42; "What was done with the findings". E4 stays "not rechecked" and E2 "not confirmed" |
| S22 | Fable V-10 | no | Tables 1.6 and 1.7 have no "By, when"; V2 and V23 no criterion; "Sol", "side session", R3, D15, N9 not defined | the column, the criteria, the terms | correct | Ludovico, 30/11: correct. Columns added; terms in "Who is who"; N9 explained in 1.6. V23 already says that no pass rule was fixed; V2 now says so too |
| S23 | Astra V4 | probably | E40 (a crashed test run showing `exit=0`) does not say which reported results were affected and whether they were run again | a reconciliation of the affected checks | correct if the traces allow it; otherwise say so | the traces do not identify the test run: E40 now says so, and that the cited test results come from receipts |
| S24 | Fable R-6 | probably | Tables 2.2 and 2.3 (31 errors) have no cause, while the introduction promises one for each | a cause per row, or "not traced" | correct | Ludovico, 30/11: correct. Column "Cause" in 2.2 and 2.3; "not traced" where the sources do not give it |
| S25 | Astra X2 | – | Section 2.4 says every check of 1.1–1.6 concerns process, format, repeatability or agreement; V28 checks against planted effects | planted truth told apart from the withheld truth | correct | Ludovico, 30/11: correct. 2.4 |
| S26 | Astra X5 | – | What "frozen" covers is said differently in the error analysis and in the README's map | one scope | correct | Ludovico, 30/11: correct. "Where the evidence is"; README map |

### 2.4 Analysis

| id | By | Mark | The gap | What closes it | Proposed | Decision |
|---|---|---|---|---|---|---|
| S27 | Astra A6 | yes | PEHE is reported without its target (realised difference of potential outcomes, or conditional mean effect) and its aggregation (related: Fable A-7) | the definition and the formula | correct | Ludovico, 30/11: correct. Analysis, "Measures" |
| S28 | Fable A-7 | probably | How each arm produces unit effects is not said; C-all's PEHE and bias equal C's to three decimals with no explanation; A's 0.329 is driven by A2; the README gives this result without "exploratory" | each arm's method, the explanation, the three runs, the label | correct; the explanation of the equality must be checked on the arms' code first | Ludovico, 30/11: correct. Arms table and section 3; the label in the README. Checked on `scores/`: C-all's PEHE equals C's in the mean only |
| S29 | Astra A8 | probably | A's RMSE: mean of three RMSEs, or root of the squared error pooled over runs? | the formula for each summary of A | correct | Ludovico, 30/11: correct. Analysis, "Measures" |
| S30 | Fable A-5, X-10 | probably | B's interview and spec are those of `B-try1`, whose session read the benchmark's name (E19); the control session recommended options after seeing A1's method (E21). Neither is in the analysis's limits | the provenance of B's spec in sections 2 and 4, and a check of whether the spec or that transcript uses the name | correct | Ludovico, 30/11: correct. Arms table and limits; the approved spec does not contain the name (source check of 30/11) |
| S31 | Fable A-6 | probably | P2 is refuted at 90.6% against a bound of 90%; P4 is "refuted" while its pooled intervals, not shown, include 1 (the coverage part is B9) | the intervals of the P4 contrasts next to the verdict | correct: they are in `results/` | Ludovico, 30/11: correct. The P4 intervals are in the text; P2 is read with the interval of A's coverage |
| S32 | Fable A-8 | probably | The decision rules and the reference arm that decides P5 were fixed on 24/11, after every agent arm's answers existed and had been compared | the seal date per rule, and a limit on what was visible then | correct | Ludovico, 30/11: correct. Analysis, section 1 and limits |
| S33 | Fable A-9 | probably | The question of section 1 is never answered in so many words; the protocol table does not say which check flagged anything before the truth | a conclusion within the stated scope; "detected before the truth: yes or no" per row | correct | Ludovico, 30/11: correct. "What this answers"; third column of the protocol table |
| S34 | Fable A-10 | no | The C-all result is attributed to "accepting the review's findings" while C-all differs from C in three ways; the 22 forecast quantities and "one clause of section 2" are not identified | the three components named; the two lists | correct | Ludovico, 30/11: correct. The three components, the 22 forecasts and the clause are named |
| S35 | Fable A-3 | probably | Beyond B7: no smallest detectable difference is given for the confirmatory test | the interval expressed in RMSE terms | correct only if it can be read from the stored interval without a new analysis | done by arithmetic on the two ends of the stored interval, and said as such; no new bootstrap |

### 2.5 Between the files

| id | By | The gap | Proposed | Decision |
|---|---|---|---|---|
| S36 | Fable X-1 | Largest difference between C's and B's answers: 5.0e-10 in the analysis, 3.7e-9 for the interval widths in V31 | check the two sources, then one statement | checked: three different quantities. The analysis now names the one it gives |
| S37 | Fable X-2 | 1.6 says no check of part 1 was run by Ludovico by hand; 1.7, in part 1, opens with "Ludovico ran the script that opens the scores" | correct | Ludovico, 30/11: correct. 1.6 |
| S38 | Fable X-3 | The README is headed "Draft of 26/11/2026" and describes events of 30/11 | correct at the final version | in part: the header now says "Version of 30/11, not yet final"; the final header is written at the build |
| S39 | Fable X-4 | "The control session" is one session with no model in the error analysis; four sessions, two of them on Opus 5.5, in the README | correct (with S17) | Ludovico, 30/11: correct. "Who is who"; README (five sessions) |
| S40 | Fable X-5 | E5 and E39 end with "to be stated in the report"; the analysis states neither | correct | Ludovico, 30/11: correct. The two promises are removed; E5 is closed by V49 |
| S41 | Fable X-7 | "17 of 71 statements not fully supported" (analysis draft) has no row in the error analysis | correct | Ludovico, 30/11: correct. E43 |
| S42 | Fable X-8 | C-all's intervals against C's: "a median factor of 1.45" in section 2, "1.4 times" in section 3 and TR3, with different definitions | correct | Ludovico, 30/11: correct. 1.45 (median of the ratios) in section 2; 1.41 (ratio of the means) in section 3 |
| S43 | Fable X-9 | The forecasts are "sealed on 16/11" in the analysis; E35 and V40 imply later ones | correct (with B14) | Ludovico, 30/11: correct. No forecast was made after 16/11: V40 reworded; B14 |
| S44 | Fable X-11 | E19 gives two dates for the same finding | correct if the sources settle it; otherwise leave both and say so | the two sources read together give two findings of the same comment; E19 says so and says that neither source states it |

## 3. What the reviewers could not judge

Both say that five files do not show whether the code, the receipts and the numbers are as described, nor whether the
repository holds what the README maps. Fable adds that it could not tell what "the reflection points in the syllabus"
are beyond the rubric row, nor whether the Reflection fits one page once rendered. No decision is needed on these;
the build's own checks and the clone test cover the first.
