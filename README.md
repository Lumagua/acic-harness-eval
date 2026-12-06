# acic-harness-eval

Individual AI Project, course 20595, 2026. Ludovico Monacelli. Dates are day/month of 2026.

**What this is.** An experiment on whether a harness around an AI agent makes the causal estimate it builds more accurate than the agent alone, and whether a second lab's models, reviewing and re-implementing its work, add to that. The underlying question is how far one can trust a causal estimate that an AI agent built. The
same agent (Claude Opus 5.5) estimates the average effect of a treatment on the treated in 231 simulated datasets
whose true effect is known to the evaluator and hidden from the agent (`TASK.md`). It works in three ways, called
*arms*: alone (**A**), inside a harness with a person answering and approving (**B**), and as B with models of a
second lab, Codex, that re-implement the computation and review the method (**C**). B against A is the one confirmatory comparison; C against B is exploratory, with its own sealed prediction (P3). The *acic* of the repository's
name is the Atlantic Causal Inference Conference, whose 2016 competition used data of this kind ("The design", below).

**The result.** The confirmatory test does not separate the harness from the agent alone; the prediction that the
harness would clearly win (P1) is refuted (`results/comparisons.csv`, `results/predictions_verdicts.csv`). In C the second lab changed none of the answers: C's equal B's, up to rounding, because the findings that would have changed the estimator were among those Ludovico rejected (P3 is confirmed only in that sense). C-all, which accepted every finding with no human decision, was not more accurate on the point value and has longer intervals, covering 98.3%. On squared error, none of A (its three runs pooled), B, C and C-all is separated from the reference BART, a standard estimator run by script with no agent; that is not proof that they are equal. The arms differ in their intervals: those of one run of A, A1, held the true effect in 79.7% of the datasets, those of the other agent arms in 95.7% or more (`results/arm_summary.csv`). The numbers are under "The headline result".

What makes the test checkable: the predictions were sealed before the arms they concern (P1–P8 before the first run, P9–P12 before C-all) and the rules that decide them before any score, though after the arms' answers (V16); the headline number was recomputed by three routes after the scores (V41, V47, V52), each agreeing with the scorer, and V47's tests make it fail when an answer meets the wrong truth; it can be recomputed from a clone with three commands ("Reproduce the headline number").

For the underlying question, what to ask of an agent before trusting its estimate: the five checks of `report/analysis.md`, section 4 ("A validation protocol, shown as one case"), and the Reflection (`report/reflection.md`).

## Where to find each part

| Part | Rubric axis (syllabus, Appendix B) | Open |
|---|---|---|
| **Analysis**: the question, the design, the results and their limits | Analysis, 50% | [`report/analysis.md`](report/analysis.md) |
| **Error analysis**: what was checked, how, against what; the errors found and their causes | Verification, 20% | [`report/error_analysis.md`](report/error_analysis.md) |
| **Reflection**, in one page: what went wrong, why, and what it implies for relying on the agent | Reflection, 30% | [`report/reflection.md`](report/reflection.md) |
| **Code of the agents** | — | each arm's `src/` under [`arms/`](arms/) (`arms/A1`, `arms/A2`, `arms/A3`, `arms/B`, `arms/C`, `arms/C-all`; C and C-all: also the second lab's `codex/`); the harness that B, C and C-all ran in is [`harness/`](harness/) |
| Which report file was checked against its sources, and what was not | Verification | [`report/VERIFIED.md`](report/VERIFIED.md) |
| Everything else | — | ["Map of the repository"](#map-of-the-repository), below |

## How this relates to the course's brief

The brief gives each student a dataset and a free agent, OpenCode, to use over four working sessions. Its comparison of
a workflow with an agent alone is, here, B against A. Two of the brief's other ideas have a counterpart here. Three fresh sessions answering the same question (idea 8) are A1, A2 and A3. A second session auditing the analysis while the student decides which criticisms hold (idea 9) is, in part, Codex's review in C: of the spec and the method, not line by line; of its 12 findings on the spec Ludovico accepted four and rejected eight. The brief's end output of 16/11 asks for the headline number recomputed without the agent: here it was recomputed three times after the scores, by a script Codex wrote (V41), by a script that starts from the answers and the truth (V47), and in a spreadsheet (V52). This project differs from the brief in three things. Ludovico
reports that the instructor allowed each of them in class; there is no written confirmation from the instructor.

| The brief | This project | What this repository records of the permission |
|---|---|---|
| a dataset given to the student | data generated locally: a dataset chosen by the student | the design spec records it as Ludovico reported it on 12/11 (`docs/design/design-spec.md`, "New facts") |
| OpenCode as the agent | Claude Code as the agent | nothing written for this project; the syllabus names Claude Code, with ChatGPT Edu and Codex, among the course's tools, and lists Codex and Claude Code for the two sessions on coding agents (16/11, 19/11); it does not say which agent this project may use |
| — | Codex as a second lab | the design spec says that Codex is allowed, without saying who said so (same place: `docs/design/design-spec.md`, "New facts"); the syllabus names Codex in the same places |

## The design

- **A**: alone, from one prompt (three independent runs, A1–A3);
- **B**: inside a harness of interview, written spec, build with a check fixed in advance, and audit, with a person
  answering and approving;
- **C**: as B, plus models of a second lab (Codex) that re-implement the computation and review the method.

A fourth, exploratory arm, **C-all**, is C with every finding of the second lab accepted and no human decision
inside: when its check failed, a standing rule took the agent's recommended fix. Three reference arms (**R**) are computed by script with no agent: R-BART (BART with the propensity score as a covariate), R-BART-plain (BART without it) and R-OLS (linear regression); the table below shows R-BART, on which P5 is decided.

The predictions were sealed before the arms they concern: P1–P8, Ludovico's own, before the first run; P9–P12,
forecasts of the control session that he adopted, before C-all was made and when A, B and C already existed. The analysis plan, with the rules that decide each prediction, was sealed before any score but after the agent arms' answers existed (`report/error_analysis.md`, V16), and every arm was frozen before any score existed. One departure from the
sealed plan: the scores of all arms were opened together on 26/11, three days before the plan's 29/11
(`report/error_analysis.md`, E45). `report/analysis.md`, sections 1 and 2, gives the design in full.

The data are of the kind used in the 2016 Atlantic Causal Inference Conference competition (Dorie et al. 2019),
generated locally.

**Words used here.** Ids: P1–P12 are the predictions (`predictions/`); V… is a check and E… an error, both rows of
`report/error_analysis.md`. A *second lab* is a family of models other than the agent's: here Codex. An *arm* is one
way of producing the answers, kept in its own isolated folder. The *evaluator* is the code and data no arm can read:
the truth, the seed plan, the scorer. *Sealed* means committed with its sha256 before the event it must precede;
*frozen* means fixed by a git tag or commit, with the hash of each folder listed in `provenance/FREEZE.md`. A *receipt*
is the stored record of one run of a check: the command, its exit code, its output and the hashes of its inputs. The
*control session* is defined under "Who did what".

**How the work ran.** The steps in order; the times of the seals and freezes are in `provenance/FREEZE.md`.

| When | What |
|---|---|
| 16/11 | the design spec approved; P1–P8 and the two models' forecasts sealed; A1, A2, A3 run and frozen |
| 17/11 | the first attempt at B (`B-try1`): Ludovico answers the interview and approves the spec; the harness's build and audit steps never run, and it is archived unscored (E17) |
| 17–18/11 | B built again from that spec, with its check (failed once, passed after a fix) and its audit; frozen on 18/11 |
| 19/11 | C built from B's frozen spec with Codex's reviews and re-implementation, and frozen; then P9–P12 sealed |
| 19–22/11 | C-all (exploratory) built and frozen |
| 24/11 | the analysis plan sealed; the reference arms run and frozen |
| 25/11 | the amendment to the design spec approved |
| 26/11 | the scores of all arms opened together, three days before the plan's date (E45) |
| 30/11 | the blind review of the four documents by two models (V51); the headline number recomputed (V41, V47) |
| 1/12 | the headline number recomputed once more, in a spreadsheet (V52) |
| 3–5/12 | the Reflection written by Ludovico; the documents revised; the final build |

## The headline result

**The confirmatory test does not separate the harness from the agent alone; the prediction that the harness would
clearly win (P1) is refuted.** The one confirmatory comparison is B against A, paired by dataset: B's squared error
minus the mean squared error of A's three runs is 0.000105 on average, with a 95% interval from −0.0000637 to 0.000245
(`results/comparisons.csv`). The interval contains zero and the point estimate is on A's side; it allows a small
advantage of B as well as a larger disadvantage, so it is not evidence of no benefit. B is one frozen run, made in a
fixed order by a person who was learning: the interval describes other datasets for these pipelines, not another run
of the harness.

How to read the table: RMSE is the square root of the mean squared error of the arm's estimates over the 231 datasets,
so lower is better. Coverage is the share of the 231 datasets whose 95% interval contains the true effect, so the
target is 95%. Errors and lengths are in units of the outcome's standard deviation (`results/arm_summary.csv`).

| Arm | RMSE | Coverage of the 95% interval (95% interval for the coverage in brackets) | Mean interval length |
|---|---|---|---|
| A1 | 0.017 | 79.7% (74.0 to 84.8) | 0.029 |
| A2 | 0.019 | 96.5% (93.9 to 98.7) | 0.070 |
| A3 | 0.019 | 95.7% (93.1 to 97.8) | 0.070 |
| B (harness) | 0.021 | 95.7% (92.2 to 98.3) | 0.086 |
| C (harness and second lab) | 0.021 | 95.7% (92.2 to 98.3) | 0.086 |
| C-all (exploratory) | 0.024 | 98.3% (96.5 to 99.6) | 0.121 |
| R-BART (reference, no agent) | 0.019 | 87.4% (82.3 to 92.2) | 0.036 |

The intervals of the coverage were added after the scores and are not in the sealed plan
(`results/posthoc_intervals.csv`; `report/error_analysis.md`, E48).

- Neither A (its three runs pooled), B, C nor C-all is separated from the reference BART on squared error (not proof that they are equal); they differ in their intervals.
- B and C are worse on individual effects (exploratory): PEHE 0.437 against 0.329 for A, the paired interval of the difference 0.096 to 0.120 (`results/comparisons.csv`).
- C's answers equal B's, up to rounding.
- C-all (exploratory: every finding of the second lab accepted, no human decision) was not more accurate.
- Nine of the twelve predictions were refuted, P1 among them; three were confirmed: that C would add nothing over B, that C-all's check would fail at
  least once, and that C-all would answer every dataset (`results/predictions_verdicts.csv`).

`report/analysis.md`, section 3, gives the results in full, and `results/report_tables.md` every table.

## Reproduce the headline number

The repository holds each arm's frozen answers, the true effect of every dataset (`truth/datasets.csv`) and the
per-dataset scores (`scores/`). From a clone, with Python 3 and the packages `numpy` and
`pandas`:

```
python3 score.py compare B A1 A2 A3 --out scores
python3 recompute_headline.py
python3 recompute_from_answers.py
```

On 3/12 the three commands were run in a fresh clone of a trial build of this repository: each exits with 0 and the
clone is unchanged afterwards, the scorer rewriting `scores/` with the same bytes (`tools/reproduce_in_clone.py`,
receipt `reproduce-clone-trial` in `logs/verifiche/`); the last run before this build was on 5/12, on the build that preceded it (receipt `reproduce-clone` of 5/12, 22:29). What to look for: in the JSON that the first command prints, `mean_diff_sq_error` (0.000105…) is the headline number and `ci95` its interval; in the second, every line ends in `OK`; the third ends with "Every number agrees with what score.py stored, within 1e-09."

The first command recomputes the confirmatory comparison from the per-dataset scores with the project's scorer. The
second is a short script written by Codex (`gpt-6.1-terra`) after the scores were opened. It
recomputes the same number and the RMSEs from the per-dataset estimates and true effects; it does not check that each
estimate was paired with the right truth (`report/error_analysis.md`, V41). The third, written by a control session on
30/11, does: it starts from each arm's answer file and from the truth table, joins them by dataset id, and recomputes
the headline number, its interval and every arm's RMSE and coverage without using the scorer or its per-dataset files
(V47). `python3 test_recompute_from_answers.py` shows that it fails when an answer meets the wrong truth.

The recomputation in a spreadsheet (V52) is rerun with `python3 checks_spreadsheet/compare.py`,
which also needs the package `openpyxl`.

The tests of the evaluator's code: ten of the twelve `test_*.py` are scripts, run with `python3 <file>`, which exit with 0 when every check passes and print what they checked; `test_codex_step.py` and `test_make_arm.py` are pytest modules, run with `python3 -m pytest -q test_codex_step.py test_make_arm.py` (12 tests). `pytest` on the whole folder stops with errors, because the scripts exit when imported.

What a clone does not hold: the datasets and the per-unit truth, which the error on individual effects needs.
`generate.R` rebuilds both from `seeds.json` with the R package `aciccomp2016` 0.1.0 **under R 4.2.3**: with R 4.4.0
the same seeds give different data (`report/error_analysis.md`, E49). `provenance/agent_data_sha256.csv` and
`provenance/truth_units_sha256.csv` list the hash every regenerated file must have, and
`python3 provenance/check_regeneration.py <folder>` compares a regeneration with them. On 30/11 a regeneration was
identical to the files the project used (V48). Scoring the individual effects again from a regenerated truth has not
been tried.

## Map of the repository

Six groups. Paths are relative to the top of the repository, except in the table of an arm's contents, where they are
relative to the arm's folder.

### 1. The documents

| Path | What it holds |
|---|---|
| `report/` | the three documents above and `report/VERIFIED.md` |
| `docs/design/` | the design spec approved on 16/11 and its amendment of 25/11, in English translation |
| `docs/reflection_facts.md` | the numbers and dates prepared for the Reflection, each with its source |
| `notes.md` | the dated log of the evaluator: what was done, what was decided and why |
| `repo_structure.md` | the plan of 24/11 for this repository, written before it was built; where the amendment of 25/11 differs, the amendment holds |

### 2. What was fixed before the runs and before the scores

| Path | What it holds |
|---|---|
| `predictions/` | the predictions of Ludovico and of two models, with their hashes. Sealed before the arms they concern: P1–P8 before the first run, P9–P12 before C-all |
| `analysis_plan/` | the analysis plan sealed before any score: the rule that decides each prediction |
| `TASK.md` | the task sheet every arm received |
| `seeds.json`, `generate.R` | the seed plan and the generator of the data |
| `prompts/` | every prompt the arms were launched with, and the fixed prompts of the Codex steps |

### 3. The agents: the arms and the harness

The code of the agents is in each arm's `src/`.

| Path | What it holds |
|---|---|
| `arms/README.md` | an index of the arms: which prompts launched which arm, and where each arm's code, answers and logs are |
| `arms/A1`, `arms/A2`, `arms/A3` | the agent alone, three runs |
| `arms/B`, `arms/C`, `arms/C-all` | the harness arms |
| `arms/B-try1` | the first attempt at B, archived and never scored |
| `arms/probe` | logs of the probes that tested the isolation of the arms |
| `arms/R-BART`, `arms/R-BART-plain`, `arms/R-OLS` | the reference arms: answers computed by script, with no agent |
| `run_R.R`, `r_freeze/` | the script of the reference arms and the record of their freeze |
| `harness/` | the harness itself: the skills as the arms ran them, the project template, the receipt tool; `harness/README.md` says where each file comes from |
| `make_arm.py`, `run_arm.py`, `codex_step.py`, `setup_arm_C.py` | the tools that create an isolated arm, launch a run, and call Codex from outside the arm |
| `arm_template/`, `arm_C_amendments/` | the files every arm starts from, and the two amendments C's spec starts with |

Inside each of the six agent arms:

| Path in the arm | What it holds |
|---|---|
| `src/` | the arm's code |
| `answers/` | its answers |
| `results/` | its report and claims log |
| `plan.md`, `mistakes.md` | its plan and its list of mistakes |
| `logs/` | its transcripts, with identifiers replaced; in B, C and C-all also the receipts and the log of Ludovico's interventions |
| `docs/`, `tests/` (B, C, C-all only) | the arm's spec and its audit report; its tests |
| `codex/`, `logs/codex/` (C, C-all only) | the second lab's re-implementation and its logs |

`src/`, `answers/` and `results/` are the parts whose hashes `provenance/FREEZE.md` lists; the freeze itself, a tag or a
commit, fixes the whole folder.

### 4. Scoring and analysis

| Path | What it holds |
|---|---|
| `score.py`, `prereg_check.py` | the scorer and the lock that keeps it closed until the seals are intact, every arm is frozen and the date set for the opening is reached |
| `analysis.py`, `p7_search.py`, `analysis_inputs/` | the analysis code, written and tested before any score |
| `t13_open_scores.sh` | the one script that opens the scores, run on 26/11 |
| `rehearse_t13.py` | the rehearsal of that script on the real answers against a made-up truth, run before the scores were opened |
| `report_tables.py`, `fixture_scores.py` | the script that lays out the report's tables from `results/` (it computes nothing), and the made-up scores it was tested on before any score existed |
| `figure_arms.py`, `results/figure_arms.png` | the figure of `report/analysis.md`: RMSE and coverage of the arms with their intervals, drawn from `results/posthoc_intervals.csv` (it needs `matplotlib` and computes nothing new) |
| `truth/datasets.csv`, `scores/`, `results/` | the true effect per dataset, the scores per arm and per dataset, the tables of the analysis plan (`results/report_tables.md` lays them out) |
| `baseline/` | the figures of the paper used as context, transcribed twice and compared |
| `costs/` | tokens, cost and Ludovico's interventions per arm, recomputed from the transcripts |
| `test_*.py` | the tests of the evaluator's code |

### 5. Checks and recomputations

| Path | What it holds |
|---|---|
| `recompute_headline.py`, `recompute_from_answers.py` | the two recomputations of the headline number (V41, V47); the second has tests (`test_recompute_from_answers.py`) |
| `posthoc_intervals.py` | the intervals of coverage and RMSE added after the scores (V50), with tests (`test_posthoc_intervals.py`) |
| `checks_spreadsheet/` | the headline number recomputed with spreadsheet formulas (V52): the workbook, the script that builds it and the comparison with `scores/` |
| `checks_v42/` | the four claims of the arms drawn at random for the check V42, and the worksheet, filled in by Codex |
| `checks_d15/`, `checks_d15.py` | checks of B's and C's answers, and the script behind them |
| `calibration/`, `calibrate_tolerance.py` | the seed-only spread used to set the threshold of the Codex comparison, and the script behind it |
| `check_R_answers.py`, `export_knobs.R`, `model_calls_index.py` | smaller scripts: the check of the reference answers, the table of generator parameters (`results/knobs.csv`), the index of model calls |

### 6. Records and provenance

| Path | What it holds |
|---|---|
| `logs/README.md` | what each part of `logs/` is and how to read a record |
| `logs/verifiche/` | receipts of the evaluator's checks (the receipt tool writes its field names in Italian, see `harness/README.md`) |
| `logs/control_checks/` | prompts and reports of the checks run by subagents and of the blind reviews |
| `prompts/final_review.md` | the prompt of the final blind review of 30/11; the review itself is in `logs/control_checks/` |
| `logs/model_calls.csv` | the index of every model call |
| `logs/probes/` | the logs of the isolation probes |
| `logs/reruns/` | the scripts and logs of the re-runs and of the regeneration of 30/11 |
| `logs/guard_proposals/` | two proposed shell-guard rules and one fix at the root (R10–R12), outside the experiment |
| `logs/` (top level) | the remedy log |
| `provenance/` | how this repository was built and how to check the freezes: `provenance/FREEZE.md`, `provenance/build_repo.py`, the hashes |
| `provenance/original_history/` | the commit logs of the original repositories, with their times, and the export of GitHub's activity record of the private repository |
| `provenance/check_regeneration.py`, `provenance/truth_units_sha256.csv` | for a regeneration of the data |
| `tools/` | small helpers of the control session: the word count per section, the scripts that make the records of the checks, and the script that adds a dated section to `notes.md` |

## Who did what

**What Ludovico decided.** Claude Code sessions and the agents did the building, the runs and most of the writing
(table below). The decisions in this list are Ludovico's; each line names the file that records it.

- **The predictions.** On 16/11 he chose P1–P8, answering multiple-choice questions with neutral options and no
  recommendation; they were sealed before the first run (`predictions/ludovico.md`). P9–P12 are forecasts of a
  control session that he adopted unchanged (`predictions/ludovico_Call.md`).
- **The design.** He answered the interview behind the design spec and confirmed its summary; on 25/11 he answered a
  second interview and approved the amendment (`docs/design/`).
- **Arm B.** On 17/11, in the session of the first attempt (B-try1), he answered the harness's interview and approved the spec from which B was built (`notes.md`; `report/analysis.md`, section 2); on two of its questions he asked a control session about the options and received a recommendation (`report/error_analysis.md`, E29). When the arm's check failed he chose
  the first of the two fixes the agent proposed, the one it recommended, and after the audit he had one of its 13
  findings applied (`arms/B/logs/interventions.md`).
- **Arm C.** Of the 12 findings of Codex's review of the spec he accepted four and rejected eight, among them the
  three that would have changed the estimator and its interval, which had been shown to him with their costs only: a one-sided presentation that may have steered the choice (`arms/C/logs/interventions.md`; `report/error_analysis.md`, E28).
- **The opening of the scores.** He decided to open them on 26/11 (`report/error_analysis.md`, E45).
- **After the blind review of 30/11.** For the gaps that the review's rows proposed to correct he decided in one
  sentence, not row by row: redo a detailed check, then apply what is recommended; for the coverage he chose the
  intervals. The rows about his own part he answered separately
  (`logs/control_checks/2026-11-30-final-blind-review-decisions.md`).
- **The Reflection.** He wrote `report/reflection.md` himself, on 3/12, and revised it on 5/12 (`report/VERIFIED.md`).
- **The two reports.** On 4/12 he approved `report/analysis.md` and `report/error_analysis.md` on the list of what had
  changed; the changes decided after that are listed in `report/VERIFIED.md`.

Every intervention of his during the build and audit of arms B and C is logged with its minutes (C's are an estimate) in the arm's `logs/interventions.md` and counted in `costs/interventions.csv`; A and C-all have none counted (C-all's log holds only set-up rows: his amendments and the standing rule), and the interview and spec approval of 17/11 are not in that log.

| File | Written by | Checked against its sources by |
|---|---|---|
| `report/analysis.md` | control sessions in Claude Code (their models are given below): the fourth; the fifth for the changes of 30/11 and 1/12; the sixth for the sentence on V52; the seventh for the changes of 3/12; for those of 5/12 see the paragraph below | a reader with a clean context that did not write it (Claude Sonnet 5.5): sections 1 and 2 on 25/11, sections 3 and 4 on 26/11; the changes since 30/11 are listed in `report/VERIFIED.md` with what was checked; records in `logs/control_checks/` |
| `report/error_analysis.md` | the third to the seventh control sessions; for the changes of 5/12 see the paragraph below | the same kind of reader, twice on 24/11; the text added since is listed in `report/VERIFIED.md` with what was checked; records in `logs/control_checks/` |
| `report/reflection.md` | Ludovico, on 3/12, revised by him on 5/12 | its section in `report/VERIFIED.md` says what was compared with the sources and what was left as he wrote it |
| `README.md` | the fourth to the seventh control sessions; for the changes of 5/12 see the paragraph below | the same kind of reader: the draft on 25/11, the parts added with the results on 26/11; the changes since 30/11 as listed in `report/VERIFIED.md` |
| `recompute_headline.py` | Codex (`gpt-6.1-terra`), on 30/11, after the scores were opened | its output is compared with `score.py` within 1e-9 (receipt `recompute`) |
| `recompute_from_answers.py`, `posthoc_intervals.py` | the fifth control session (Claude Fable 5.2), on 30/11, after the final blind review | their tests (receipts `recompute-from-answers-tests`, `posthoc-intervals-tests`); no independent reader of the code |

A *control session* is a Claude Code session that worked on the evaluator at Ludovico's request: building it,
launching the arms, running most checks, writing these documents. There were seven, one after the other: the first two
ran on Claude Opus 5.5 (16–23/11), the third started on Opus 5.5 and moved to Claude Fable 5.2 on 24/11, the fourth
(24–30/11) and the fifth (30/11–1/12) ran on Fable 5.2, the sixth (1–3/12) on Opus 5.5, the seventh (3–5/12) on Fable
5.2, and on Opus 5.5 for its last turns, on 5/12 and 6/12 (the last changes to the documents and the final build). `report/error_analysis.md` says for each check when it was run. The changes of 5/12 to these documents were
drafted on 4–5/12 in five side sessions (Claude Fable 5.2, one of them with some turns on Claude Opus 5.5), each
reviewing one part with Ludovico, who decided what to change; subagents of the seventh session (Claude Sonnet 5.5)
checked the lists against the sources and applied them, except for the Reflection, whose text is Ludovico's and was
copied into the page by the seventh session. That evening a sixth side session (Claude Fable 5.2) read the build with a clean context, with ten read-only readers (six on Claude Sonnet 5.5, four on Claude Haiku 5.5), and gave Ludovico a list of ten proposals; the seventh session applied the ones he chose, after recomputing what they state, and a reader (Claude Sonnet 5.5) checked them against the sources. The same side session, then on Claude Opus 5.5, read the next build for what weighs on a reader, with five read-only readers, and Ludovico chose five of its seven proposals; they were applied and checked in the same way (`logs/model_calls.csv`).

## What is not in this repository

- **The original git histories.** This repository has a new history. The commits that sealed the predictions and the
  plan and froze the arms are listed in `provenance/FREEZE.md` with the hashes that let a reader check each frozen
  folder here. The original histories are kept in a private repository; their commit logs, with the times and
  without the author, and GitHub's record of when their branches were created are in `provenance/original_history/`.
- **The transcripts of the control sessions.** They hold the whole working conversation, with other projects in it.
  What is kept of them: `notes.md`, the receipts, and the prompts and reports of the checks in `logs/control_checks/`.
- **The paper's PDF** (Dorie et al. 2019) and the per-unit truth.
- **Personal identifiers.** The arms' transcripts are here with one e-mail address, one account id and one
  organisation id replaced; `provenance/redaction_log.csv` gives the counts per file.
- **Working files in Italian**: the project memory and the Italian originals of the design spec and of the remedy
  log, which are here in English translation. Also left out: the arms' intermediate files (`data/derived`), the answers
  of the archived `B-try1`, the generated datasets (see "Reproduce the headline number"), and the working folder
  `checks_ludovico/` that `notes.md` names (a guide and a worksheet left empty; the input copies it held are in
  `checks_spreadsheet/`).
- **Three passages of `notes.md`**, in its sections of 30/11 and 1/12: left out of this copy at Ludovico's request on
  5/12, each marked where it was. They are in the original history, which is kept in a private repository.
- **The surname of the course's instructor**: replaced by his role on 5/12, at Ludovico's request, in two design documents, three records of `logs/control_checks/` and the README of the harness template; each file says so.

## State of this version

Final version, 5/12/2026. On 30/11 two models read the four documents blind, and the documents were changed where they
found gaps (`report/error_analysis.md`, V51). What was checked in each document since then, and what was not, is in
`report/VERIFIED.md`.
