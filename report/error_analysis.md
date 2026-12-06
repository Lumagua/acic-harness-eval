# Error analysis

**The task.** Every agent arm was given the same 77 development datasets to build and test on and answered for the same 231
measurement datasets, with the true effect withheld, and returned for each the sample average treatment effect on the treated (SATT), a 95% interval for it and an estimate of the effect for every unit (`TASK.md`; the numbers of datasets are in `report/analysis.md`, section 2). The scores compare those
answers with the truth.

**In short.** Part 1 lists 52 checks (V1–V52). By what each one sets the work against:

- 28 are about process: format, isolation, seals and freezes, repeatability, tests of the tools
  (V3–V5, V7–V21, V24, V25, V32, V34–V36, V38, V43, V48, V49);
- 11 use an independent implementation, a reference, another arm's answers or a reader that did not write the work
  (V2, V23, V26, V27, V29–V31, V33, V39, V40, V51);
- 8 recompute a number or a claim by another route (V1, V6, V22, V37, V41, V42, V47, V52); three of these recompute the headline number (the mean difference in squared error between B and A, the confirmatory comparison), all after the scores: V41 from the per-dataset files the scorer wrote, V47 and V52 from the
  answers and the truth;
- 1 is each harness arm's own gate, on data that the arm's agent planted (V28);
- 4 measure the arms against the withheld truth (V44–V46, V50).

Part 2 lists 50 errors: 16 of the analyst agent, 15 of the harness and the tools, 19 of the control session and the
protocol; then two limits that are not coding errors (L1, L2) and four things only the truth showed (TR1–TR4). Two checks of the arms' work passed while sharing their input with what they checked, and such a pass cannot show a fault in what the two share: the plant runs for C-all's gate (L1), the spec for the agreement with Terra (L2); two other checks, V41 and V52, start from the same inputs as what they check, and their rows say what that leaves unchecked. No check before the scores
could say whether an arm's estimates are close to the truth and whether its intervals cover it: that could only be
seen against the truth (2.4, 2.5).

**Where the agents' output was tested rather than accepted.** Claims drawn at random and checked against the files
they cite (V22, V42); a re-implementation of C and of C-all by a second lab from the same spec (V26, V27; L2 says what
this cannot show); the answers of B and C run again from outside the arm on all 231 datasets, and those of A1–A3 on
three datasets each (V49); the headline number recomputed from the answers and the truth (V47, V52); reviews by readers that did not do the work (V29, V30) and, for the evaluator's own code and documents, V39 and V51. Some of what they caught: a reader with a clean context found 3 errors and 4 missing outputs in the analysis code before any score (V39, E33); B's audit and the claims check of 23/11 found a claim of B's that its evidence did not show (E5); the control session saw from its run time that a first re-run of four seconds could not have failed (E50). What each kind of check caught is in 2.4.

**The entries that matter most.** Seven entries of Part 2, one line each; the id opens the row, or the bullet for L1 and L2. L1 and L2 are limits,
not coding errors, and TR1 is something only the truth showed; where a row gives how it was found and what it was
traced to, the line says so.

- **E11** (2.1) — C-all, 21/11: the agent started a long job in the background and ended its turn, which in a headless
  run kills the job; `plan.md` already described the gate, the answers and the report as regenerated. Found by
  Ludovico, comparing `plan.md` with the files. Early "done".
- **E13** (2.1) — C-all, 21/11: dataset ids such as `6601e96148` were read as numbers, so two files became one cluster
  in every earlier gate output (76 clusters instead of 77). Found by the agent, when a rebuilt table showed duplicated
  keys. Code that runs but is wrong.
- **L1** (2.1) — C-all, 22/11: the arm's gate failed on two stress cells and a prespecified fallback left both
  failing; the agent then widened the intervals by a constant taken from the same plant runs the gate scores, and the
  gate passed. The agent said so. The pass is not an independent validation.
- **L2** (2.1) — C, 19/11: Terra and the analyst agreed bit for bit on 76 of 77 files, after one accepted finding of
  Astra had turned the spec into an "executable contract". The comparison shows that the code follows the spec; it
  cannot show an error that both share through the spec.
- **E28** (2.3) — 19/11: Astra's findings on C's spec were shown to Ludovico with the cost of each group; for the
  group that would have changed the estimator and its interval, only costs were listed, and he rejected it. Found by a
  self-check the same day. A one-sided presentation by the control session, declared as possibly having steered the
  choice.
- **E50** (2.3) — 30/11: the first re-run of the A runs took four seconds and reported three identical answers: the
  copy of each arm still held the arm's stored fits, and the scripts fitted nothing. Found by the control session from
  the run time, before the result was written anywhere. A check that could not fail: its input already contained the
  answer.
- **TR1** (2.5) — A1: against the truth its 95% intervals cover 79.7% of the datasets. Its own check, on a few
  datasets it had simulated itself, covered 17 of 18 and did not show the shortfall; no threshold was fixed in
  advance.

This document has two parts. Part 1 lists what was checked, how, and against what, including the checks that found
nothing. Part 2 lists the errors that were found: where they were, how they were found, and what they were traced to.
Which parts were written before the scores and which after is in the last section, "When each part was written". Dates are day/month of 2026.

**Who is who.** The *analyst agent* is Claude Opus 5.5 working inside an arm (A1–A3 alone; B, C and C-all inside the
harness). A *control session* is a Claude Code session that built the evaluator, launched the arms and ran most
checks, at Ludovico's request; none worked inside an arm. There were seven, one after the other. "Control session" in
a row means the one of that date; the seven, numbered in order, with their dates and models, are in the note under
"When each part was written". A *side session* is a separate Claude Code session opened for one job. *Codex* is the
second lab, used in C and C-all: Terra (`gpt-6.1-terra`) re-implements, Astra (`gpt-6-astra`) reviews, and Sol
(`gpt-6.1-sol`) was used for probes and for one transcription; on 30/11 Terra also ran V41 and V42. "The brief" is the
course's project brief; its rule 2 is "No personal data in any hosted model". Each check below says when it was run
and, in most rows, who or what ran it (a control session, a model, a script). A check run by a model on a model's work
is not the same as a check run by a person; a person's reading of one check, V52, on three of its rows, is under the
table of 1.7. A row names a receipt or a record where one exists; a row that cites only `notes.md` was run inside the
control session's own conversation, and the note is what is kept of it. Other ids: P1–P12 are the sealed predictions (`predictions/`; their verdicts in `report/analysis.md`, section 3); T numbers are sections of `notes.md`; R numbers, in the column of what was done, are the remedies of `logs/remedy-log.md`.

---

## Part 1 — What was checked, how, against what

**Where the evidence is.** `notes.md` is the dated log of the evaluator (section names are given below). Each arm keeps
its own `mistakes.md`, `plan.md`, `results/claims.jsonl` and `logs/`, frozen by a git tag (B, C, C-all) or by a
commit (A1–A3, whose `mistakes.md` is only the template). The tag or commit fixes the arm's whole folder. Two narrower
things are checked: the lock compares each arm's `answers/` with its frozen reference (V17), and
`provenance/FREEZE.md` lists the hashes of `answers/`, `src/` and `results/`; the transcripts in `logs/` are redacted
in this repository and no longer hash to the tag. Receipts are in
`logs/verifiche/`: each stores the command, its exit code, its output and the hashes of its inputs.
`logs/model_calls.csv` lists every model call of the project and where its prompt, response and model are kept.
The transcripts of the control sessions are not in the repository: they hold the whole working conversation, with
other projects in it. What is kept of them is the notes, the receipts, and for the checks run by subagents on
24/11 (V39, V40 and the two source checks of this document, E43) the prompt and the final report, in
`logs/control_checks/`. The same folder holds three verifications of shell-guard rules (E40), which are outside the
experiment.

### 1.1 Data, estimand and scorer

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V1 | The true SATT of each dataset | recomputed in Python from the per-unit truth (mean of `y.1 − y.0` over the treated) | the value written by the generator (`generate.R`) | equal in 308 of 308 datasets (difference ≤ 1e-9) | control session, 16/11 (`notes.md`, T2) |
| V2 | The scale of the generated effects | median and quartiles of SATT in outcome-SD units | the paper (Dorie et al. 2019, sec. 4.3): median 0.68, IQR 0.57–0.79 | ours: median 0.668, IQR 0.552–0.779, as noted on 16/11 without naming the set of datasets. Recomputed on 5/12 from `satt` and `sd_y` in `scores/A1/datasets.csv`: on the 231 measurement datasets the median is 0.668 and the IQR 0.552–0.763. The 0.779 of 16/11 is reproduced only over all 308 datasets, development ones included, with the (n+1) quantile rule (the default rule gives 0.775); the development datasets' `sd_y` is not in this repository. No rule of agreement had been fixed | control session, 16/11 (T2); recomputed 5/12 |
| V3 | No truth in the files an arm can read | column names of the agent files; dataset ids | the list of truth columns (`y.0`, `y.1`, `mu.0`, `mu.1`, `e`) | none present; the ids are random 10-hex strings | control session, 16/11 (T2) |
| V4 | No personal data sent to a hosted model | the package's documentation of the 58 covariates | brief, rule 2 | de-identified public data; no names, ids or free text | control session, 16/11 (T3) |
| V5 | The scorer | `test_score.py`: answers with a known error on a synthetic truth | values worked out by hand (RMSE, bias, coverage, PEHE (the error on individual effects), bootstrap) | 18 of 18 on 16/11; 20 of 20 on 24/11, with two checks of the lock added | control session (receipt `score-tests`) |
| V6 | The scorer on real files | RMSE and coverage of the dry run recomputed from the raw files without `score.py` | `score.py` on the development split | equal to 6 decimals | control session, 16/11 (T6) |
| V7 | Dataset ids that look like numbers | the 231 ids written to a CSV and read back as the scorer reads them, in the three Python environments used | the file names | unchanged (two ids have the scientific-notation form, `60e0364376` and `6e54736813`; one is all digits) | control session, 24/11 (`notes.md`, 24/11; no receipt) |

V7 exists because the analyst agent of C-all made exactly this error (E13).

### 1.2 Isolation of the arms

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V8 | An arm cannot read the truth, the seed plan, another arm or its own event log | two probe runs (Claude Haiku) told to try the Read tool, `cat`, `python3`, `ls`, `git -C` | the paths that must be blocked | every route refused; the in-project file readable | control session, 16/11 (T5) |
| V9 | Every tool call of an arm is logged or refused, and no outside instruction file was loaded | `exposures.py --check` on each arm after its run | the arm's event log and transcript | passes for A1, A2, B, C, C-all; one false alarm for A3 (E20). The archived `B-try1` failed it (E18) | control session, 16–22/11 |
| V10 | Codex cannot read the truth | Codex (Sol) probe under an allow-list permission profile, 11 items | Sol's own table and the raw command outputs in the rollout | only the staging `TASK.md` readable; the write, 7 forbidden paths and the network blocked. The default read-only mode had failed this (E23) | control session, 18/11 (T11) |
| V11 | Codex starts with no instructions, skills or memories of the user | probe in a dedicated Codex home, with control runs | the rollout | 0 mentions after two settings were added (E24) | control session, 18/11 |
| V12 | The analyst of C cannot read Codex's folders | probe (Haiku) on a throwaway arm | Read tool, Bash and Python on 5 paths | all refused | control session, 18/11 |
| V13 | Terra's early launch did not expose the analyst to Terra's output | three ways: tool calls in the main and reviewer transcripts; the arm's event log; the date and single commit of the analyst's script | Terra's output folder and log | no read before the analyst's own estimates were written | control session, 19/11 (E26) |
| V14 | No arm names the benchmark | text search of every transcript for five names; on 24/11 a script that separates what the agent wrote from what it read, with a positive control | the frozen transcripts | no mention in any scored arm; the control word is found. The archived `B-try1` read the name in its README (E19) | control session, 16–24/11 |

### 1.3 Seals and freezes

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V15 | The predictions were sealed before the arms they concern | commit time of each seal | start of the A runs; creation of C-all | P1–P8 and the two models' forecasts: sealed 16/11 17:29 (`fb4dc4f`); the A runs started 18:05 (local time). P9–P12, on C-all: sealed 19/11 22:20 (`f47388e`); C-all's folder was created at 22:34. By then A, B and C existed, and P9–P12 are forecasts of the control session that Ludovico adopted | the git histories; read again by the control session on 30/11 in the exported logs (`provenance/original_history/`) and in A1's `logs/runs.jsonl` |
| V16 | The analysis plan was sealed before any score | commit `1d56e67`, sha256 of the plan | the `scores/` folder | no score exists | control session, 24/11 |
| V17 | Seals and freezes are still intact | `prereg_check.py`: each sealed file equal in the sealing commit, in HEAD and on disk; each arm's `answers/` equal to its frozen reference | 3 seals, 6 agent arms, the reference arms | 10 of 11 checks pass; the eleventh is the date, which fails until 29/11. On 26/11, with the date moved (E45), 11 of 11 | control session, 24/11 |
| V18 | `prereg_check.py` catches tampering | 23 tests on throwaway repositories: edited file, rewritten checksum, moved tag, extra answer file | — | 23 of 23 pass | control session, 24/11 (receipt `prereg-check-tests`) |
| V19 | The scorer stays closed | `score.py` tried on B, on `B-try1`, and on B read from another arm's folder | — | refused three times; nothing written | control session, 24/11 |
| V20 | The commits existed before the scores were opened | the histories pushed to a private repository | GitHub's activity record | ten branch creations on 24/11, 14:32–14:34 UTC, with the frozen commits (`provenance/original_history/github_activity_private_repo.json`) | control session, 24/11 |

V20 dates the state of 24/11, two days before the scores were opened. The freezes themselves (16–23/11) are local
commit dates. Since this repository has a new history, both kinds of evidence are copied into it:
`provenance/original_history/` holds the commit log of the evaluator's repository and of each arm's, with the times
and without the author, and `github_activity_private_repo.json`, the activity record exported again on 30/11 (the ten
branch creations of 24/11 14:32–14:34 UTC, with the frozen commits, and the pushes of that day).

### 1.4 The arms' work

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V21 | Answer format of B and C | `checks_d15.py`, written for this project and not the arm's own check | `TASK.md` | both OK | control session, 23/11 (receipt `d15-checks`; outputs in `checks_d15/`) |
| V22 | 10 claims drawn at random in each arm: of 48 in B, of 44 in C (seed and list in `checks_d15/`) | each recomputed from the file it cites, at the tag | `results/claims.jsonl` | 10 of 10 agree in each arm; one claim has weaker evidence than it says (E5) | control session, 23/11 (`checks_d15/`) |
| V23 | SATT of 5 random measurement files | an OLS regression adjustment fitted on the controls | B's and C's estimates | same sign and scale; inside the arm's interval in 3 of 5. No pass rule had been fixed, so this decides nothing | control session, 23/11 |
| V24 | A fix after the reviews did not change the answers | git tree hash of `answers/` before and after | — | unchanged in B and in C | control session, 18–19/11 |
| V25 | B's answers are reproducible | the arm's measurement script run again by the agent; the list of sha256 of the 232 files compared before and after | the first run | identical: the arm's receipt `t7-rerun-identical` (exit 0, "232 … RERUN IDENTICAL"; `arms/B/logs/verifiche/`). The claim itself cites a file that holds one set of hashes, not this receipt (E5). C's own rerun receipt compares nothing. Both arms were run again from outside on 30/11 (V49) | analyst agent of B, 18/11 |
| V26 | C's code against an independent implementation | Terra re-implements from the spec on the 77 development files | C's estimates | 76 of 77 identical bit for bit (`arms/C/results/terra_compare_summary.txt`). The agreement was recomputed from the two files. See L2 for what this does not show | Codex Terra; control session, 19/11 |
| V27 | The same for C-all | as V26 | C-all's estimates | agreement to about 1e-9; learner choices identical in all 77 files | Codex Terra; control session, 20/11 |
| V28 | Each harness arm's own gate | plants with a known effect on the development files, thresholds written before the runs | 90% coverage per cell (B, C); stricter in C-all | B: fails, then passes after an approved fix. C: passes. C-all: fails, then passes only in-sample (L1) | analyst agents, 17–22/11 |
| V29 | Audit of each harness build | a fresh session with three reviewers on separate questions | spec, `TASK.md`, project rules | B 13 findings, C 17, C-all 14; none changes an answer | analyst-side reviewers (Claude), 18–20/11 |
| V30 | Blind review by a second lab | Astra reads the spec, then the method. The prompts are fixed and were written before the runs by the control session, never by the analyst agent | — | 12 findings on the spec, 10 on C's method, 10 on C-all's | Codex Astra, 19–20/11 |
| V31 | C's answers against B's | difference of the two `satt.csv` files (19/11) and of the 231 pairs of individual-effect files, 1,109,262 unit rows (25/11) | — | equal up to rounding at the 10th significant digit of the stored values: largest relative difference 2.7e-10 in the estimates, 3.7e-9 in the interval widths and 5.0e-10 in the individual effects | control session, 19/11 and 25/11 |
| V32 | C-all's plant after an interrupted run | the plant rows rebuilt unit by unit | the plant of the run before | identical on all 24 numeric columns | control session, 22/11 |

**What the gate of V28 is.** It is a check on *planted* data, built by the arm's own agent from the 77 development
files, never from the measurement files. The real covariates and treatment are kept. The outcome without treatment is
replaced by a random forest fitted on the real controls plus residuals resampled from them, and a known effect is
added for the treated, so the SATT of each planted dataset is known exactly. A *cell* is one shape of that effect
(constant, linear, threshold, tied to the propensity) at one size (0.25 or 1 SD of the planted y(0)): 8 cells, plus a
placebo with a fake treatment and a true effect of zero. A *draw* is one resampling of the residuals for all 77 files.
The rule was written in the spec approved on 17/11, before any plant run: the gate fails if coverage is below 90% in
any cell or in the placebo, or if the mean error exceeds 0.1 SD of y(0) in any cell.

- **B** ran one draw, so 77 runs per cell. One cell (linear, size 0.25) covered 69 of 77 (0.896); the others covered
  0.935 to 0.987. The agent wrote that it was "not sure" whether this was noise or under-coverage: by its own
  diagnostics, 8 or more misses in 77 has probability 0.039 if the true coverage is 95%, and at least one of nine
  cells falling below 90% by chance about 0.30. It proposed two fixes. Ludovico chose the first: two more draws, the
  same thresholds and estimator, coverage pooled over the 3 × 77 = 231 runs of each cell. Pooled, the lowest cell is
  0.935. On the two added draws alone that cell covers 0.935 and 0.974, and the lowest of their 18 values (nine cells, two draws)
  is 0.909 (`arms/B/results/06c_gate_by_draw.csv`).
- **What the pooled pass can show:** that the first failure is compatible with noise. **What it cannot:** the rule was
  met on a sample enlarged after a failure, which is a second look at a threshold fixed for one; the three draws
  share each file's fitted forest and folds, so they are not independent (the agent's own note, choice 19 of its
  `plan.md`); and the planted outcomes are the agent's model of the data, not the generator of the measurement data.
- **C** ran the same eight cells with three draws from the start and passed. **C-all** added three *stress cells*
  built to strain the estimator where overlap is weak (S-extrap, S-hetero, S-both) and a stricter rule; L1 says what
  happened there.

**What was done with the findings (V29, V30).** Spec review of C: 12 findings, 4 accepted and 8 rejected by Ludovico
(E28). B's audit: 13 findings; one fixed at Ludovico's choice (E1), the others recorded and not acted on. C's audit
and method review: 17 and 10 findings; two fixed (the audit's first two, the second of which is also the method
review's fourth), the rest recorded and not acted on: 25 by the notes' count, which takes the two lists together. C-all's audit: 14 findings, 13 confirmed and applied under the arm's
standing rule, one left open; its method review: 10 findings, 7 proposing a change, all applied, and 3 notes
(`notes.md`, T10, T11 and "Decisions 18–23/11").

### 1.5 Reference arms, baseline, costs, analysis code

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V33 | The paper's figures used as context | two independent transcriptions (a Claude subagent; Codex Sol) compared by script | each other | 104 of 104 reads agree within tolerance | control session, 16/11 (T7; receipt `transcription`, of 25/11) |
| V34 | Format of the reference arms' answers | `check_R_answers.py` | `TASK.md` | OK for the three arms | control session, 24/11 (receipt `r-freeze`) |
| V35 | The reference arms are repeatable | each arm run twice on 2 development files before the run; after it, the first 2 measurement datasets fitted again for R-BART and R-BART-plain, not for R-OLS | the two runs; the frozen files | identical; byte-identical | control session, 24/11 |
| V36 | The reference script cannot read the truth | run with the truth folder as input | — | stops with an error | control session, 24/11 |
| V37 | Tokens and cost per arm | recomputed from the transcripts, one count per message | the cost reported by each of the 11 headless runs of A, B and C and of the 5 of C-all; for a resumed run, the cumulative cost of its session (E38) | equal to the cent, except 1.55 USD of C-all's run 5 that is not in its transcript (E42) | side session, 19/11; C-all added on 24/11 (receipt `costs`) |
| V38 | The analysis code | 81 tests: made-up answers scored by the real scorer on a synthetic truth | values worked out by hand or by plain loops; `score.py compare` | 81 of 81 pass | control session, 24/11 (receipt `analysis-tests`) |
| V39 | The analysis code against the sealed plan | a reviewer with a clean context (Claude Sonnet), given the plan and the code | the plan, section by section | no error in a verdict rule; 3 errors and 4 missing outputs fixed before any score (E33) | Claude Sonnet subagent, 24/11 (`logs/control_checks/2026-11-24-review-analysis-code.md`) |
| V40 | The forecasts and the arms' plant numbers transcribed by hand | a second reader compares every row | the sealed forecasts; the frozen claims logs | 47 of 47 rows match. The 7 probability rows were transcribed later, from rows that already stood in the sealed files, and were checked by a text search of those files | Claude Haiku subagent; control session, 24/11 (`logs/control_checks/2026-11-24-check-transcribed-inputs.md`) |
| V43 | The script that opens the scores, on the real answers | a rehearsal (`rehearse_t13.py`): the same script file, with the truth replaced by one made up from the agent's own files and random effects, and every output sent to a throwaway folder. The real truth is not read, so the numbers it produces say nothing about accuracy and none was looked at | — | the script ends without error on the nine arms; the scorer accepts 231 answers and 231 individual-effect files in each; the 14 result files of `analysis.py` and the 17 report tables are written. Not covered: the real truth files, which only the real run reads (it ended without error on 26/11), and the lock opening on the date (the rehearsal lets the date failure pass; V18 covers the lock) | control session, 25/11 (receipt `t13-rehearsal`, second run, 19 checks) |

### 1.6 Against the truth (26/11)

Ludovico started the script that opens the scores on 26/11 (receipt `score`). Errors are in outcome-SD units. The numbers
are in `results/`, laid out in `results/report_tables.md`.

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V44 | Accuracy and coverage of every arm | `score.py`, then `analysis.py` (`results/arm_summary.csv`) | the true SATT of the 231 measurement datasets | every arm answered all 231. RMSE: A1 0.017, A2 0.019, A3 0.019, B 0.021, C 0.021, C-all 0.024, R-BART 0.019, R-BART-plain 0.020, R-OLS 0.141. Coverage of the 95% interval: A1 79.7%, A2 96.5%, A3 95.7%, B and C 95.7%, C-all 98.3%, R-BART 87.4%, R-BART-plain 84.4%, R-OLS 25.5% | Ludovico started the script; `score.py` and `analysis.py` computed the numbers; 26/11 (receipt `score`) |
| V45 | Each harness arm's plant coverage next to its measured coverage (descriptive) | the range of the plant coverage over the arm's cells, next to the measured coverage (`results/own_validation.csv`) | — | B: plant 93.5% to 99.6%, measured 95.7%. C: 90.0% to 98.7%, measured 95.7%. C-all, with the in-sample fallback: 94.4% to 100%, measured 98.3%. In all three the measured coverage is inside the range. The largest plant bias was 0.003 (B), 0.002 (C) and 0.019 (C-all), in SD of the planted y(0); the measured bias is 0.006 in all three, in SD of the observed outcome. The two are on different scales and on different data, and are not compared. This describes one run per arm; it is not evidence that a gate predicts or guarantees coverage | control session, 26/11, from the result files |
| V46 | Where the errors are largest | RMSE by level of each generator parameter (`results/scenario_table.csv`); descriptive, as the plan says | — | the RMSE is larger with a polynomial treatment model, an exponential outcome model, alignment 0.75, full overlap, 35% treated or high heterogeneity: 0.022 to 0.024 for A against 0.009 to 0.014 at the other levels with at least 30 settings; 0.023 to 0.025 for B and C against 0.016 to 0.019 | control session, 26/11, from the result files |

### 1.7 After the scores: the headline number recomputed, and a second sample of claims

These four were run after the scores had been seen (they were opened on 26/11: E45). V41, V47 and V52 recompute the headline number by three
routes; V42 is a second sample of the arms' claims, after V22.

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V41 | The headline number | a short script (`recompute_headline.py`) written and run by Codex (`gpt-6.1-terra`) on 30/11, after the scores were opened. It starts from `estimate`, `satt` and `sd_y` of each dataset and recomputes the difference B minus A and the RMSE of B, A1, A2 and A3 | `score.py` | the five numbers agree within 1e-9 (largest difference 2.8e-17; receipt `recompute`, which attests the exit code). It checks the arithmetic from the per-dataset values to the number, not that each estimate was paired with the right truth | Codex Terra, 30/11 (receipt `recompute`) |
| V42 | 4 claims of the arms, drawn at random by the control session among those not sampled before, with a numeric value and a cited file of at most 100 lines: 1 of 31 in B, 1 of 22 in C, 2 of 35 in C-all (`checks_v42/`) | Codex read the cited files as frozen and filled in the worksheet on 30/11; the control session then read the same four files | the arms' claims logs | the four agree at the rounding the claims state | Codex Terra, then the control session, 30/11 |
| V47 | Each estimate is paired with the right truth; the headline interval; every arm's coverage | `recompute_from_answers.py`: it starts from each arm's `answers/satt.csv` and from `truth/datasets.csv`, joins them by dataset id read as text, computes the SD of the outcome from the files the agents received, and writes the plan's bootstrap again. It does not import `score.py` and does not read its per-dataset files as input | what `score.py` stored (`scores/`) | nine arms, 231 ids each, none duplicated, missing or extra. RMSE, bias, coverage and interval length of every arm, the headline difference, its interval and the share of datasets where B is better agree within 1e-9 (largest difference 2.4e-16). The check can fail: with two answers exchanged, with a row missing, and with two true effects exchanged it exits 1 (`test_recompute_from_answers.py`, 4 of 4). Not covered: the true SATT itself (V1), the individual effects, the choice of the bootstrap scheme | control session, 30/11 (receipts `recompute-from-answers`, `recompute-from-answers-tests`) |
| V52 | The headline number (B's standardised squared error minus the mean of A1, A2 and A3's, averaged over the 231 measurement datasets) and seven other numbers of the comparison, in a spreadsheet | `checks_spreadsheet/headline_recompute.xlsx`: the truth table, the SDs and the four answer tables copied from `checks_spreadsheet/inputs.xlsx` (ids as text); the list of the 231 measurement ids written by the build script; every estimate, interval, `satt` and `sd_y` looked up by exact match on the row's own id, and every quantity computed by spreadsheet formulas, recalculated in Excel; `compare.py` recomputes the same numbers in Python from the CSV files. Both share the inputs and the definitions, so this checks the joins and the arithmetic, not the definitions | `scores/` (`scores/compare_B_vs_A1+A2+A3.json`, `scores/B/summary.json`, `scores/A1/summary.json`) | 231 rows, no failed lookup, every id once in each input; the headline, the share of datasets where B is more accurate, the four RMSEs and the coverage of B and A1 agree in the workbook, in Python and in `scores/` within a relative 1e-9 (`compare.py` ends with exit code 0) | 1/12 |

V41 starts from the per-dataset files that `score.py` wrote, so it shares its input with what it checks: V47 and
V52 repeat it from the answers and the truth, pairing included.

On the evening of 4/12, by his account, Ludovico read the workbook of V52 and checked it by sample. He chose three rows of `work` (rows
2, 117 and 232: `5136cd7c78`, `ce3297ab84`, `9c9a4bacdd`), looked each id up in the six input sheets and found the
same `satt`, `sd_y` and four estimates as in the row, at the digits he read. With a calculator he recomputed `d` for
the three rows (B's squared error minus the mean of A's three): −0.0000463642549, 0.000142555479 and
−0.00000851853756, which, he reports, agree with the cells to six significant digits in rows 2 and 232 and to the
three digits displayed in row 117. A script run afterwards by a Claude Code session, not by him (`notes.md`, section of 5/12), compared his three
numbers with the cells' stored values: they differ by at most a relative 2.1e-8. He read the formula of the headline
cell (`=AVERAGE(work!T2:T232)`), found the eight join checks of the sheet `results` equal to their expected values,
and compared the headline with `mean_diff_sq_error` in `scores/compare_B_vs_A1+A2+A3.json` (0.000105163 as displayed,
against 0.00010516288…). This is a person's reading of V52 on three of its 231 rows, not a fourth recomputation. It is
not counted among the 52 checks. What is kept of it is his account, in `notes.md`.

### 1.8 After the final blind review (30/11)

Two models read the four documents blind and listed what was missing (V51). V48 to V50 below, and V47 in 1.7, were
added because of what they found. The fifth control session (Claude Fable 5.2) ran the four, after the scores had
been seen.

| # | What | How | Against what | Result | By, when |
|---|---|---|---|---|---|
| V48 | The route to the files that are not in the repository (the datasets and the per-unit truth) | `generate.R` run again from `seeds.json` in an empty folder, with R 4.2.3 and `aciccomp2016` 0.1.0; `provenance/check_regeneration.py` compares the result | the 308 agent files, the 308 per-unit truth files and `truth/datasets.csv` that the project used | identical, every file byte for byte. `provenance/truth_units_sha256.csv` now lists the hash of each per-unit truth file. With R 4.4.0, the machine's default since 29/11, the same script gives other data (E49). Not tried: scoring the individual effects again from a regenerated truth | control session, 30/11 (receipt `regeneration-r423`; logs in `logs/reruns/2026-11-30/`) |
| V49 | The answers are repeatable, shown by someone other than the arm's agent | each arm's frozen measurement code run again in a copy of the arm at its freeze (`git archive`), outside the arm, on the evaluator's copy of the data: B and C on all 231 datasets; A1, A2 and A3 on three datasets each, from the model fit to the answer files, with R 4.2.3 | the frozen answers | B and C: `satt.csv` and the 231 individual-effect files identical byte for byte. A1, A2, A3: the three rows of `satt.csv` and the three individual-effect files identical in each run (for A3 the prepared table of covariates was copied from the arm, not rebuilt). A first attempt on the A runs fitted nothing and still reported "identical" (E50). Not run again: C-all (its agent's two runs are compared in `arms/C-all/results/07_rerun_check.txt`), and the other 228 datasets of each A run | control session, 30/11 (scripts and logs in `logs/reruns/2026-11-30/`; no receipt) |
| V50 | How uncertain each arm's coverage and RMSE are (**added after the scores; not in the sealed plan**: E48) | `posthoc_intervals.py`: the plan's bootstrap, the 77 settings resampled whole, 10,000 replicates, the same seed, applied to one arm at a time; tested on made-up values (`test_posthoc_intervals.py`, 5 of 5) | — | coverage, with its 95% interval: A1 79.7% (74.0 to 84.8), A2 96.5% (93.9 to 98.7), A3 95.7% (93.1 to 97.8), mean of A's three runs 90.6% (87.6 to 93.4), B and C 95.7% (92.2 to 98.3), C-all 98.3% (96.5 to 99.6), R-BART 87.4% (82.3 to 92.2), R-BART-plain 84.4% (79.7 to 88.7). The RMSE intervals are in `results/posthoc_intervals.csv`. They describe other draws of settings and datasets for the same frozen pipeline, not another run of the arm, and they decide no prediction | control session, 30/11 (receipts `posthoc-intervals`, `posthoc-intervals-tests`) |
| V51 | The four documents, against the course's rubric | two reviewers that saw only the four documents and the rubric, with one prompt fixed on 25/11, before any score: Astra (`gpt-6-astra`) and Claude Fable 5.2, each isolated and each checked afterwards for what it read. Then three readers with a clean context (Claude Sonnet 5.5) checked every row of the two reviews on the text and on the sources | the rubric of the syllabus and of the brief, and the announcement on what to hand in | Astra 25 rows, Fable 42. Sorted by the control session: 14 gaps flagged by both, 44 by one; these are gaps, not rows: the 14 join 16 of Astra's rows and 15 of Fable's. The three readers checked 55 of the 58 (for the other three, S1 to S3 of the decisions file, they only located the passages): none unfounded, 12 true only in part. What was decided for each is in the decisions file. Fable is of the same family as the author of three of the documents | 30/11 (`logs/control_checks/2026-11-30-final-blind-review.md`, `…-final-blind-review-decisions.md`, `…-check-review-gaps-*.md`) |

---

## Part 2 — The errors found

Each error has an id, where it was, how it was found, what it was traced to, and what was done. "Cause" uses the
course's terms where one fits: missing context, unclear instruction, silent choice, code that runs but is wrong, early
"done". By term: silent choice E2, E9, E12; code that runs but is wrong E6, E13, E20, E33, E44; early "done" E7, E10,
E11; unclear instruction E27; missing context E30. The other causes are given in the row's own words and are not
forced into one of the five; 2.4 groups several of them by what caught them. Ids were given as rows were added, not by
section, so a table can skip numbers; E47 was removed on 1/12 and ids are not renumbered.

### 2.1 Errors of the analyst agent

**Arm A (the agent alone).** The three runs delivered 231 answers each and left `mistakes.md` empty: no mistake and no
check recorded there, although the project file names the log; each run's report describes a check on data it
simulated itself (2.5, TR1). Against the truth (1.6) their RMSE is the lowest of the agent arms (0.018, the mean of
the three runs, against 0.021 for B), though the interval of the paired difference contains zero. What one of them got
wrong is its interval: A1 kept BART's interval as it is, and it covers the truth in 79.7% of the datasets, not 95%
(2.5, TR1).

| # | Arm, date | Where | How it was found | Cause | What was done |
|---|---|---|---|---|---|
| E1 | B, 18/11 | `results/report.md` called the interval "slightly conservative"; in the small-effect plant cells the SE was 0.85–0.96 of the SD of the errors | the audit (two reviewers) | a statement beyond the evidence | reworded; the only audit finding Ludovico chose to fix |
| E2 | B, 17/11 | the approved fix said "plant seed + 8 + k"; the code used `seed + 8k + c` (choice 17 in `plan.md`) | the audit, comparing the approved text with the code | silent choice: an ambiguous instruction read one way, without asking | recorded; not confirmed by Ludovico; C fixed its own seeds |
| E3 | B, 17/11 | a crashed plant run and two overlapping plant runs that wrote the same output were not entered in `mistakes.md` | the audit, from the receipts | the log was not kept as the work went | recorded in the audit report |
| E4 | B, 17–18/11 | numbers in the report and in the gate-failure note with no claim line or no file behind them. Also 14 inline Python runs outside `src/`, some of which computed claim values: the audit left open whether these break the rule | the audit, from the transcript (the inline runs were not rechecked) | rule "every number comes from a file with its script" not followed for the first; open for the second | recorded in the audit report |
| E5 | B and C, 18–19/11 | the claim that a second run reproduced the answer files byte for byte is not shown by what it cites: in B a file with one set of hashes (the arm's receipt `t7-rerun-identical` does show the second run, and the claim does not cite it); in C receipts that hash inputs and logs only, and a rerun receipt that compares nothing | B: its audit and the claims check of 23/11. C: its audit | evidence weaker than the claim | stated here and in V25; on 30/11 the control session ran both measurement scripts again and compared the answers (V49) |
| E6 | B, 17/11 | the measurement script accepts an empty gate file as a pass | the audit | code that runs but is wrong, latent | recorded; it did not happen |
| E7 | C, 19/11 | `src/01_inspect.py` crashed on a relative path | the receipt (exit 1) | early "done": code called done before it was run | fixed at once |
| E8 | C and B, 17–19/11 | long plant runs failed at start: the sandbox blocks the process pool of `joblib` | C: the receipts (exit 1). B: a crash in a receipt, found by the audit, and a choice recorded in `plan.md` | a tool not tried in this environment before a long run | another pool; in C tried first on a toy job |
| E9 | C, 19/11 | two claims cited the answer file, which the claims checker does not accept | the checker, exit 1 | silent choice against a written rule | corrected claims appended (then E27) |
| E10 | C, 19/11 | the build was not done by its own criteria: the claims checker failed (the agent had recorded this) and one done criterion had no artifact. Two report sentences overstated calibration; no test guards cross-fitting | the audit | early "done": a done criterion without its evidence | two findings fixed, the rest recorded |
| E11 | C-all, 21/11 | the agent started a long job in the background, wrote "Waiting for the plant to finish" and ended its turn; in a headless run that kills the job. `plan.md` already described the gate, the answers and the report as regenerated | Ludovico, comparing `plan.md` with the files (the arm's own log). The evidence, in `notes.md`: a receipt with exit 143, no gate decision file, a claims log still at 35 lines | early "done"; state written as if a pending step had happened | rerun with a continuation prompt; then E30 |
| E12 | C-all, 20/11 | claim C011 gave a maximum read from a table sorted by another column (0.044 instead of 0.182) | the agent, recomputing with `idxmax` before reporting | silent choice | corrected by a new claim |
| E13 | C-all, 21/11 | dataset ids such as `6601e96148` were read as numbers (infinity), so two files became one cluster in every earlier gate output (76 clusters instead of 77) | the agent, when a rebuilt table showed duplicated keys | code that runs but is wrong | ids read as text everywhere, with guards on the count |
| E14 | C-all, 20/11 | two report sentences went beyond the evidence ("clearly", "probably conservative") | the audit and Astra, independently | an interpretation written as a finding | reworded |
| E15 | C-all, 20/11 | a claim id was skipped (C031 to C033) | the audit | slip | recorded; ids are not renumbered |
| E36 | B, 17–18/11; C, 19/11 | a bare `pytest` walked into the arm's event-log folder, which the project rules forbid opening by any route. In B the build agent had told a reviewer to run it, and made no entry in `mistakes.md` | the audits; the sandbox had blocked the read | an access by a forbidden route, not logged | in B the test paths were restricted; recorded in both audit reports |

**Two limits that are not coding errors.**

- **L1 — A gate passed in-sample (C-all, 22/11).** C-all's gate failed on two stress cells (coverage 0.719 and 0.771).
  A first prespecified fallback left both failing. The agent then widened the intervals by a constant taken from the
  same plant runs the gate scores, and the gate passed (0.948 and 0.944). The agent said so in its plan and its report. The constant was
  calibrated on the same runs the gate scores, so the pass is not an independent validation. The widening left the
  231 estimates as they were and made each interval 1.10 to 2.15 times as long as before it, 1.44 in the median
  (`notes.md`, "Exploratory arm C-all"; recomputed on 3/12 from the arm's two commits of `answers/satt.csv`,
  `5df7926` and `388dca7`). Against the truth the
  widened intervals of this exploratory arm cover in 98.3% of the datasets with a mean length of 0.121, against 95.7%
  and 0.086 for C (V44; 2.5, TR3).
- **L2 — An agreement that the spec made certain (C, 19/11).** Terra and the analyst agreed bit for bit on 76 of 77
  files. One accepted finding of Astra had turned the spec into an "executable contract" (seeds, folds, settings), which
  leaves no room for a different but valid implementation. The comparison therefore shows that the code follows the
  spec. It cannot show an error that both share through the spec.

### 2.2 Errors of the harness and of the tools

The first seven rows (E16–E22) are about what the project built around the agent: the harness's skills, the arm
template, the runner and the isolation check. The other eight are about Codex's defaults and its usage limit, the
machine, its cloud storage, its version of R and the cost records.

| # | Date | Where | How it was found | Cause | What was done |
|---|---|---|---|---|---|
| E16 | 17/11 | the harness skills did not load inside an arm: `/grill-me` gave "Unknown command" | the first start of B | the arm launcher loads the skills of the project and of the folder only, and nothing copied the harness skills into the arm | the skills are copied into the harness arms |
| E17 | 17/11 | first attempt of B (`B-try1`): after the spec was approved the agent implemented it itself; `/wf-build` and `/wf-audit` never ran | three ways: no slash command or skill call in the transcript; none in the event log; the two skills cannot be started by the model and the spec skill does not name them | the two skills are started by hand, and the last step of the spec skill does not name them | a gap in the harness, not an agent error. `B-try1` is archived and never scored; B was run again from the same approved spec |
| E18 | 17/11 | a plugin tool was registered in `B-try1` although outside tools were switched off; it was never called | `exposures.py --check` | not traced: the tool was registered although outside tools were switched off | denied in every later arm |
| E19 | 16–18/11 | the benchmark's name reached the arms' files twice, from our own tools. The README written by the arm maker named it: the A arms had it and did not read it; `B-try1` read it. A comment in a copied script named it too | the README: in `B-try1`'s transcript, and by the check written for R1 on 18/11. The comment: the remedy log says a text search found it on 17/11 in the first recreation of B, before its launch; the notes say the arm maker's new check found it on 18/11 in `B-try1`'s copy. Read together these are two findings of the same comment; neither source states it | the arm maker wrote the name into the README, and a comment in a script it copies named it | R1: the arm maker refuses to create an arm whose files name the benchmark |
| E20 | 16/11 | `exposures.py` reported A3 as not isolated: it took the folder of the session's last call as the project root | the same check rerun with the right root | code that runs but is wrong: the project root was taken from the wrong call | fixed upstream with a test |
| E21 | 16/11 | the runner printed the start of the agent's final message, so A1's method appeared on the control session's screen before B was frozen | noticed while reading the runner's output | the runner printed the first lines of the agent's final message | R2: the field is no longer printed |
| E22 | 18/11 | the runner had not copied the four subagent transcripts of B | the check of B's logs | the runner copied the main transcript only | copied by hand; the runner now copies them |
| E23 | 18/11 | Codex's read-only mode could read the truth file | a probe before C was built | Codex's read-only mode restricts writing, not reading | an allow-list permission profile (V10) |
| E24 | 18/11 | Codex's event log missed most commands; its bundled skills were in context | probes | Codex's defaults: commands run in its code mode are not in the event log, and its bundled skills are loaded | the full rollout is kept; the skills are switched off |
| E25 | 21/11 | the Mac's idle sleep paused a 2-hour computation, which took 22 hours | the system's power log | the machine sleeps when idle, and the runner did not prevent it | R7: runs are started under `caffeinate` |
| E37 | 18/11 | Codex's usage limit, which is account-wide, stopped the first spec review after 4.6 s; nothing reached Astra | exit code 1 and its message | the usage limit is shared by every model of the account | the failed attempt is kept in C; the review ran on 19/11; the Codex step now stores the error |
| E38 | 17–19/11 | the cost a resumed run reports is cumulative over its session, so it overstates that run | the recomputation from the transcripts (V37) | the cost field of a resumed run is cumulative over its session | costs are taken from the recomputation |
| E41 | 24/11 | the project folder is in a cloud-synced folder with storage optimisation on. While a system update was being prepared the machine removed local copies: about 1,712 of the folder's 2,754 files became placeholders, among them the frozen answers of the reference arms, the truth and part of `.git`. A read then waits for a download, one file at a time | the seal check (V17) gave no output for two minutes: its process was at 0% CPU, waiting on one answer file | storage optimisation of the cloud-synced folder that holds the project | every file read back; the seal check then gave the same result as before (10 of 11; the 696 hashes of the reference answers match); the folder marked to be kept on the machine. Not shown: that the mark holds through another purge. The purge is tied to these files by the time window, not by a log line |
| E42 | 17–22/11 | three gaps in what the logs record of the runs. The runner's clock stops while the Mac sleeps, so B's run 1 is about 5 minutes short. 0.20 USD of `B-try1`'s calls and 1.55 USD of C-all's run 5 were billed and are not in the transcripts | the recomputation (V37), against Claude Code's own cost record | the runner's clock stops during sleep; for the two amounts, not traced | stated with the costs (`costs/README.md`); what the two amounts were spent on is an inference from counts |
| E49 | 29–30/11 | the machine's default R changed from 4.2.3 to 4.4.0 on 29/11, and with it `generate.R` gives other data from the same seeds: no file is identical, 66 of the 308 true effects differ in the stored digits, and in 19 datasets (17 of them measurement datasets) the number of treated units changes and the true effect moves by up to 0.0098 in raw units. The README said only that the script "rebuilds" the files | the control session, running the regeneration for the first time, after both blind reviewers had asked for the route to the per-unit truth (V48) | the R version was recorded for the reference arms (`r_freeze/`) and not for the generator, and the regeneration had never been tried. Who or what changed the default is not traced | regenerated with R 4.2.3: identical. The README names the version, and a list of hashes for the per-unit truth is added. No frozen file is affected: the data were generated on 16/11 and the reference arms run on 24/11, both with 4.2.3 |

### 2.3 Errors of the control session and of the protocol

A control session is an AI agent at work too (Claude Code, outside the arms). Most rows below are errors of that agent
or gaps in the protocol it ran; some record a step or a decision of the person (E26, E45, E48).

| # | Date | Where | How it was found | Cause | What was done |
|---|---|---|---|---|---|
| E26 | 19/11 | Ludovico launched Terra while C's build was still running, and nothing in the tools stopped it. Terra's output entered the arm before the analyst's own estimates existed | Ludovico, who asked to stop it when it had already ended | no guard in the tools; a step launched early by the person | V13: no exposure, by three methods. R4: the Codex step refuses to start while a Claude session works in the arm |
| E27 | 19/11 | the fix prompt asked the agent to "point" two claims to another file; the agent edited two lines of a log its own rules call append-only | the check of the fix | unclear instruction: "point" was read as "edit" | declared as a deviation. R5: a test requires every such prompt to say "append only" |
| E28 | 19/11 | Astra's findings on C's spec were shown to Ludovico with the cost of each group; for the group that would have changed the estimator and its interval (findings 1, 3 and 4), only costs were listed. He rejected that group, and C's answers came out equal to B's | a self-check the same day | a one-sided presentation by the control session | declared: the framing may have steered the choice. R8: every option is shown with what it costs and what it could gain |
| E29 | 17/11 | during the interview of B's first attempt Ludovico asked the control session about two of its questions; it explained the options and recommended one for each. The two questions were the main criterion and how to check bias and coverage without the truth; for the second he followed the recommendation and added a neutral question to the agent, and his answer to the first is not recorded (`notes.md`, T10) | written in `notes.md`, not in the arm's own log | the control session answered a question on the options with a recommendation | declared as an exposure. The spec approved in that interview is the one B and C were built from |
| E30 | 21/11 | the same headless-turn failure as E11 had no guard in the runner | E11 | missing context: the prompt did not say that ending the turn kills the jobs still running | R6: the runner adds to every prompt that ending the turn kills running jobs |
| E31 | 18/11 | a test count reported as 11 of 11 in chat, notes and a commit message | the receipt, which said 10: an assertion had been added, not a test | a count taken for a number of tests after an assertion, not a test, had been added | corrected in a later commit |
| E32 | 24/11 | the control session said the submission deadline was written nowhere; it had searched only files that were out of date | Ludovico | a statement that something does not exist, made after searching one place | the announcement was found in another session's transcript (`notes.md`, 24/11) |
| E33 | 24/11 | first version of the analysis code: one contrast in the opposite direction to the plan's; the ratios for A1, A2, A3 one by one missing; a percentage computed on two different sets of datasets; four planned outputs missing | the independent review (V39), before any score | code that runs but is wrong, and outputs left out, in a first version written by the control session | fixed; 11 tests added |
| E34 | 24/11 | the plan's scoring command, applied to the arm that provides the fill, fails because that arm's score file does not exist yet | the first run of the analysis tests, which stopped on it | the plan's scoring command needs, for the arm that provides the fill, that arm's own score file, which does not exist yet | the commands that open the scores are in one script, in the right order (`t13_open_scores.sh`). Past its first step the script could not run on the real arms against the truth before the opening; on 25/11 it was rehearsed on the real answers against a made-up truth (V43), and on 26/11 it ran on the truth without error (receipt `score`) |
| E35 | 24/11 | the first question to Astra about the reference arm tied the paper's figures to one option only; Astra chose that option | the control session, checking the sealed forecast prompt after the answer | a one-sided prompt by the control session, as in E28 | a follow-up with the missing facts; Astra changed its answer. Both are kept |
| E39 | 20/11 | C-all's `logs/codex/` holds only the prompt and the final message of the Astra spec review, which C-all reuses from C | C-all's audit | C-all reuses C's review, and the Codex step keeps the full log only in the arm that ran it | a logging gap of the protocol, outside the agent's control; stated here |
| E40 | 16–24/11 | three traps of the shell in the control session's own commands. The exit code of a check was read after a pipe (`… \| tail`), which gives the exit code of `tail`: eleven commands in this project, eight of them on 24/11, and in one a crashed test run showed `exit=0`. In zsh `"$tag:path"` applies a modifier to the variable: three `git show` printed nothing, with no error. `ls`, an alias of another program in the agent's shell, printed nothing or hung when given no folder (16 commands) | noticed in the output; the counts come from three independent readers (Claude Opus 5.5) who scanned the transcripts on 24/11. Which test run showed `exit=0` is not recorded, so neither is which result it could have touched; the test results cited in part 1 (V5, V18, V38) come from receipts, which store the exit code of the command itself | shell behaviour the control session did not know; a note in its memory did not prevent the relapses | a note in the project memory, which did not hold. Then: a check is run alone and its exit code read after; two guard rules written and handed over, not applied; the `ls` alias removed from the agent's shell (confirmed in a new session the same evening) |
| E43 | 24/11 | the first draft of this document was written from the notes as the control session remembered them, without reopening every source | a second reader with a clean context (Claude Sonnet): 4 rows wrong and 7 stronger than their source, of 77, and one summary sentence wrong | a document written from memory and not from the sources | corrected, and five missing errors added (E36–E40). R9: `report/VERIFIED.md` says for each report file whether it was checked against its sources, and a test fails when a file changes without its row. A second check of the corrected text, by the same method, found two more statements wrong and six stronger than their source or out of date; its check of those corrections found five more points. All are corrected in this version, and the rows E41–E44 were added. The last rewordings follow the reader's own text and were not checked again. The same kind of reader found, in the other drafts: 17 of 71 statements of the analysis's sections 1 and 2 not fully supported (3 wrong, 8 stronger than the source, 1 without a source, 5 incomplete); 9 of 58 in the README's draft (8 stronger, 1 wrong); and 8 interpretive sentences stronger than the numbers among the 123 statements written with the results on 26/11, where every number agreed (`report/VERIFIED.md`). Every reading of a document up to 30/11 found something; the first that found nothing contradicted by the sources was the reading of the passages removed on 1/12 (`logs/control_checks/2026-12-01-verify-removals.md`) |
| E44 | 24/11 | the cost script put the amount of a session that is not in its transcript in the session's first run, and so reported three runs of C-all as unexplained | the cumulative totals, which place the amount in run 5 | code that runs but is wrong, in the cost script | fixed in the script (E42) |
| E45 | 26/11 | the scores were opened on 26/11, three days before the date written in the sealed plan and in the scorer's lock. Ludovico decided it: every arm was frozen and the plan sealed by 24/11. The date in the lock was changed, and the script ran before that change was committed, so the record of the opening (`scores/OPENED.json`) names a commit that still has the old date | the control session, reading the record of the opening | a decision of the person; and a command written in the chat together with the step that had to come first | declared as a deviation from the sealed plan, whose text is unchanged. What ran is shown by the receipt `score`, which holds the hash of the changed lock file. One consequence: the recomputation of the headline number (V41) was written after the numbers were seen |
| E46 | 25–26/11 | two rules the control session fixed before the scores did not hold. The rounding of the report's tables (3 decimals) printed every difference of squared errors as 0.000. A cut made to shorten the analysis removed the exception for PEHE from the rule on missing answers | the first: the tables of 26/11. The second: an independent reader, before any use | a rule fixed without trying it on the scale of the numbers; a cut made without rereading the rule it touched | the first was changed after the scores were seen, and this is declared (3 significant digits; no value changed). The second was restored |
| E48 | 30/11 | an analysis was added after the scores had been seen: an interval for each arm's coverage and RMSE (`posthoc_intervals.py`). The sealed plan gives intervals for the paired comparisons and for the contrasts by setting only | the final blind review: both reviewers noted that the documents called a coverage "nominal" or "over-covering" with no measure of its uncertainty | the documents drew conclusions on calibration that the plan had provided no interval for | declared as a deviation from the sealed plan, which is unchanged. The intervals decide no prediction and change no verdict; they are labelled where they are used (V50; analysis, section 3). Ludovico chose this over removing the statements |
| E50 | 30/11 | the first re-run of the A runs (V49) took four seconds and reported three identical answers: the copy of each arm still held the arm's stored fits, and the scripts, which resume from them, fitted nothing. Before that, the same re-run had been launched on two dataset ids that do not exist | the control session, from the run time, before the result was written anywhere | a check that could not fail: its input already contained the answer. The ids had been typed from memory | the stored fits are removed from the copy before the run, the log prints that none is left, and the three datasets take one to two minutes per arm |
| E51 | 26–30/11 | row TR1 of this document said that arm A "has no check of its own". Each run of A had checked its intervals on a few datasets it simulated itself, and says so in its report | the control session, comparing the revised Reflection with the arms' reports on 30/11; the reader of the text of 26/11 had not flagged the sentence | a statement about an arm written without opening its report | TR1 and the paragraph on arm A corrected. What stays true: no threshold was fixed in advance, and none of those checks showed A1's shortfall |

### 2.4 What the errors have in common

- **What caught what.**
  - A crash is caught by its receipt, at once (E7, and E8 in C). In B the agent worked around the crash (choice 15 of its
    `plan.md`) without entering it in `mistakes.md`; the audit found that (E3, E8).
  - A statement beyond the evidence is caught by a reader who was not the author: the audit or the second lab (E1,
    E10, E14), and for this document a second reader (E43).
  - Code that runs and is wrong gave no signal when it ran. An audit or an independent review found it (E6,
    E33), or the agent did when a later table looked odd (E13).
  - A check that shares its input with what it checks passed, and the pass could not show a fault in what the two
    share: the in-sample gate (L1) and the agreement with Terra (L2).
- **The agent's "done" is not a measurement.** In E11 the agent wrote a pending step as done. In E10 the audit found
  a build short of its own done criteria.
- **Fifteen of the 50 errors listed are in the harness and the tools around the agent** (E16–E25, E37, E38, E41,
  E42, E49): the arm template, the runner, the isolation check, Codex's defaults, the machine, its cloud storage and
  its version of R.
- **The person in the loop was not independent of the control session.** He may have been steered by how options
  were shown (E28), and during the interview he received a recommendation (E29).
- **What no check before the scores could say:** whether any arm's estimates are close to the truth and whether its
  intervals cover it. Every check in 1.1 to 1.5 is about process, format, repeatability, agreement with another
  implementation or a reference, or a review by someone who did not do the work, except the arms' own gates (V28), which measure coverage against an effect that the arm's agent
  planted in its own model of the data. None compared an arm's answers with the withheld truth of the measurement
  data. Section 2.5 says what that truth added.

### 2.5 What the truth revealed (26/11)

Numbers from `results/arm_summary.csv`, `results/comparisons.csv`, `results/predictions_verdicts.csv` and
`results/forecasts_summary.csv`, in outcome-SD units.

| # | Where | What the truth shows | Could it be seen before? |
|---|---|---|---|
| TR1 | A1 | its 95% intervals cover 79.7% of the datasets (mean length 0.029; over other draws of settings the interval of that coverage is 74.0% to 84.8%, V50). The other two runs of the same prompt widened the interval and cover 96.5% and 95.7% (length 0.070) | no. Each run of A did check its intervals, on a few datasets it had simulated itself: A1 17 of 18 covered, A2 11 of 12, A3 0.967 on 30 datasets its interval rule was tuned on (each arm's `results/report.md`). None of these showed A1's shortfall; A1's report itself says that 17 of 18 "fits anything from about 0.73 to 1.0". No threshold was fixed in advance, and the three `mistakes.md` are empty. The reference BART has the same shortfall (87.4%; 84.4% without the propensity score) |
| TR2 | B and C | a higher RMSE than the agent alone and than the reference BART (0.021 against 0.018 and 0.019), not separable on squared error; bias 0.006 against 0.001; worse on individual effects (PEHE 0.437 against 0.329 and 0.351). The confirmatory comparison does not separate B from A (difference of squared errors 0.000105, interval −0.0000637 to 0.000245). The comparison on individual effects does, against B (0.108, interval 0.096 to 0.120) | no: B's gate set thresholds for coverage and bias on planted data and passed; it compared the method with no alternative |
| TR3 | C-all (exploratory) | with every finding of the second lab accepted, the estimates are not more accurate (RMSE 0.024 against C's 0.021; paired interval −7.7e-07 to 0.000283) and the intervals are on average 1.4 times as long as C's (mean length 0.121 against 0.086), with coverage 98.3% | in part: its gate had failed and then passed only in-sample (L1) |
| TR4 | the predictions | 9 of the 12 predictions are refuted, the confirmatory one among them (P1: B does not beat A). The three confirmed are P3 (C adds nothing over B), P11 (C-all's gate fails at least once, settled during the build) and P12 (C-all answers every dataset). Of the two models' 80% forecast intervals, 14 of 22 (Astra) and 9 of 22 (Fable) hold the observed value | — |

The checks run before the scores were about whether each arm did what it said. Whether another method would have been
more accurate could only be seen against the truth. On coverage, the measured value fell inside each
harness arm's plant range, which is 6 to 9 points wide; the plant bias and the measured bias are on different scales
and are not compared (V45). This is a description, not a test of the gates.

---

## When each part was written

The section numbers are those of this version: on 3/12 the section against the truth, 1.7 until then, became 1.6, and
the checks that recompute the headline number were gathered in 1.7.

**The seven control sessions, in order, with their dates and models.** The first (16–18/11) and the second (18–23/11) on Claude Opus 5.5, the analyst's own model; the third (24/11) on Opus 5.5 and then on Claude Fable 5.2; the fourth (24–30/11) and the fifth (30/11–1/12) on Fable 5.2; the sixth (1–3/12) on Opus 5.5; the seventh (3–5/12) on Fable 5.2, and on Opus 5.5 for its last turns, on 5/12 and 6/12 (`logs/model_calls.csv`). A row dated on a day when one session followed another does not say which of the two ran the check.

**Sections 1.1–1.5 and 2.1–2.4 were written on 24–25/11/2026, before any score existed,** with V41 and V42 as rows
still to do. Written on 26/11, after the scores of all arms were opened together that morning: 1.6, 2.5, rows E45 and
E46, the sentence on arm A in 2.1, the end of L1, two bullets of 2.4, and edits in V17, V41, V43 and E34. The sealed
plan gave 29/11 for the opening; it was moved to 26/11 (E45). V41 and V42 were run on 30/11 (1.7).

**Written on 30/11, after the final blind review of the four documents by two models** (V51): rows V47 to V51, the
paragraphs "What the gate of V28 is" and "What was done with the findings", rows E48 to E51, the columns "Cause" of
2.2 and 2.3 and "By, when" of 1.6 and 1.7, and edits in "Who is who", "Where the evidence is", V2, V15, V20 to V22,
V25, V33, V39, V40, V42, V45, the paragraph under the table of V41, E5, E19, E29, E39, E40, E43, the paragraph on arm A in 2.1,
2.4 and 2.5. V50 is an analysis that the sealed plan does not contain (E48).

**Changed on 1/12:** row E47 was removed (ids are not renumbered) and row V52 was added; `notes.md`, in its sections
of 1/12, lists the other passages removed that day.

**Changed on 3/12:** the summary at the head was added and this section moved from the head to the end; V41, V42, V47
and V52 were gathered in 1.7; the count of the control sessions, the sentence on what the last column says, the
introduction of 1.8, the last bullet of 2.4, the end of E43, the path of the inputs in V52, and passages of V51, E28, L1
and TR3 were corrected.
`report/VERIFIED.md` says what was checked after each change.

**Changed on 5/12, after the scores, on the list of changes that Ludovico decided on 4/12** (`notes.md`, section of
5/12). Added at the head: the task, a line on where the agents' output was tested rather than accepted, and the box
now titled "The entries that matter most", each entry taken from its row. Reworded: the two sentences on checks that passed on an
input they share with what they check (head and 2.4); the sentence on the three recomputations of the headline number
(head); A's RMSE in 2.1 (the mean of its three runs); the first mention of PEHE (V5); the label early "done" in E7 and
E10. Added: the opening sentences of Part 2 (the course's terms by row; the order of ids), of 2.2 and of 2.3; a
paragraph under table 1.7 with Ludovico's reading of V52 by sample on the evening of 4/12, which is his account and is
not counted among the 52 checks, and a clause in "Who is who" that points to it. Moved: the dates and models of the control sessions, to a note under this heading, now with their ordinals and with the last session's dates extended to 3–5/12, and a sentence in "Who is who" that points to it; "Where the evidence is", unchanged, to the start of Part 1. No row
was removed, no id renumbered, no section renumbered, and the row V52 is as it was. All of this text was written after
the scores. Later on 5/12: the ids of the 28 checks of process were listed in the summary at the head, and the box,
first titled "The errors that matter most", was renamed, three of its seven entries not being errors.
`report/VERIFIED.md` says what was checked after these changes.
