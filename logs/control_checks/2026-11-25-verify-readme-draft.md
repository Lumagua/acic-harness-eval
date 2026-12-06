# Source check of the README draft and of row V43 of the error analysis

- **When:** 2026-11-25 19:45 to 19:50 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `4c55500b`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 45 Bash, 1 Read.
- **Used for:** the draft of `README.md` written on 25/11 before any score, and two changes of that day in
  `report/error_analysis.md` (row V43, the last sentence of E34). README: 58 statements or table rows, 49 supported,
  8 stronger than their source, 1 wrong; it also listed sentences in the past tense about the opening of the scores,
  terms a first reader would not know, and paths missing from the map. V43: supported, with two points; E34: supported.
  All were corrected. **The corrections were not checked again:** the README is rewritten at task T15 (30/11) and its
  final text is checked then.
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `ea8bd1d13b2e4517…`). Prompt and report are copied unchanged by a script.

## Prompt

`````text
You are an independent source checker. You did not write the documents under check. Work read-only: do not create, edit or delete any file, and run no git command that changes anything. Write your report in English.

**Hard limits (the experiment's scores are not open yet):**
- NEVER open anything under `/Users/monacelli/Documents/acic-eval/truth/`. NEVER run `score.py`, `analysis.py`, `t13_open_scores.sh`, `rehearse_t13.py`, `report_tables.py`, `prereg_check.py`, `provenance/build_repo.py` or any test file: you only READ files and compare text.
- Do not use `PROJECT_MEMORY.md` as a source.

**What to check**

A. `/Users/monacelli/Documents/acic-eval/README.md` — the draft README of a future public repository. Check every factual statement in it, section by section, and every row of its two tables ("Map of the repository", "Who wrote what"). Statements marked *after 29/11*, *to do*, or dated in the future (1/12, 29/11, 3/12) describe plans: for those, check only that the plan matches the amendment (below), and do not count them as facts.

B. In `/Users/monacelli/Documents/acic-eval/report/error_analysis.md`: row **V43** of the table in section 1.5, and the **last sentence of row E34** (section 2.3). Nothing else of that file.

**Where the sources are**
- The README describes the layout of the public repository, which is built from several local places. A trial build of that tree is at `/private/tmp/claude-501/-Users-monacelli-Documents-acic-eval/4c55500b-b735-4e27-987a-a2fa5669bae4/scratchpad/trial-build` (call it TREE). For each row of the map, look in TREE at the path named and say whether it holds what the row says. Caveats: TREE was built a few hours before the README was written, so `README.md`, `docs/reflection_facts.md`, `rehearse_t13.py`, `report_tables.py`, `fixture_scores.py`, `prompts/final_review.md` are not in TREE: look for those in `/Users/monacelli/Documents/acic-eval/` instead. `truth/datasets.csv`, `scores/`, most of `results/`, `report/reflection.md` and `recompute_headline.py` do not exist yet anywhere: skip them.
- The design: `/Users/monacelli/Documents/acic-eval/docs/design/design-spec.md` and `/Users/monacelli/Documents/acic-eval/docs/design/design-spec-amendment-2026-11-25.md` (decisions N1–N17: who writes which document is N6–N8; what stays out of the repository is N13–N14).
- Dated log: `/Users/monacelli/Documents/acic-eval/notes.md` (about 1,200 lines; find a section by its `## ` heading and read the section, not just a keyword hit).
- Which model ran what: `/Users/monacelli/Documents/acic-eval/logs/model_calls.csv` and `/Users/monacelli/Documents/acic-eval/model_calls_index.py` (the dict `CONTROL_SESSIONS` near line 94 gives the model of each control session).
- Checks of the report files: `/Users/monacelli/Documents/acic-eval/report/VERIFIED.md` and `/Users/monacelli/Documents/acic-eval/logs/control_checks/`.
- Freezes and redaction in the built tree: TREE`/provenance/FREEZE.md`, TREE`/provenance/redaction_log.csv`, TREE`/provenance/build_report.json`, and the script `/Users/monacelli/Documents/acic-eval/provenance/build_repo.py` (what it leaves out: `EXCLUDE_EVAL`; what it copies).
- For part B: the script `/Users/monacelli/Documents/acic-eval/rehearse_t13.py` (read its docstring and code), its receipts in `/Users/monacelli/Documents/acic-eval/logs/verifiche/` (the two folders whose name contains `t13-rehearsal`: read `log.txt` and `ricevuta.json`; field names are in Italian: `codice d'uscita` = exit code), the section of `notes.md` headed "25/11, 19:30 — rehearsal of the script of 29/11", and `/Users/monacelli/Documents/acic-eval/t13_open_scores.sh`. Note that the second receipt has 19 checks and the first 18.
- Shell traps: the shell is zsh. Use `/bin/ls <folder>` (never a bare `ls`), `/usr/bin/find` instead of `find`; write `"${var}:path"` with braces; do not read an exit code after a pipe.

**Verdicts, one per statement or table row:**
- `OK` — the source supports it (say which source you opened).
- `STRONGER` — it says more than the source supports (give the source's wording).
- `WRONG` — the source says something else (give file and line or heading).
- `NO SOURCE` — you found no file that supports it; say where you looked.

**Pay particular attention to:**
1. Tense and status: the README is a draft written before the scores are opened. Does any sentence state as done something that has not happened yet (for example "every arm was frozen before the scores were opened", "added when the scores were opened", "the one script that opened the scores")? List each such sentence; these are acceptable only if the README's opening note covers them — say whether it does, clearly enough for a reader.
2. The row of the map for each `arms/...` path: do the sub-folders named there exist in TREE for the arms listed (for example, do A1–A3 have `plan.md`, `mistakes.md`, a claims log in `results/`)?
3. The "Who wrote what" table: model names and "twice on 24/11" against `model_calls.csv`, `VERIFIED.md` and the records in `logs/control_checks/`; which control session wrote the error analysis and on which model it ran.
4. "What is not in this repository": is each listed thing really absent from TREE, and is "one e-mail address and two account identifiers" what the build report says?
5. Anything a first-time reader of the README would need and cannot find there (a missing pointer, an undefined term such as "control session", "arm", "receipt").

**Format of your final message (it is the whole deliverable; write no file):**
- first line: counts for part A and for part B (checked, OK, STRONGER, WRONG, NO SOURCE);
- one table for part A and one for part B: the statement or row (first words), verdict, and for every non-OK item the evidence and a proposed corrected wording;
- the answers to the five points above;
- a last section "Not checked", listing what you could not open or did not verify, and why.
Be exact; do not soften a verdict, and do not mark an item OK without having opened its source.
`````

## Report

`````text
**Counts.** Part A: 58 statements/rows checked: 49 OK, 8 STRONGER, 1 WRONG, 0 NO SOURCE. Part B: 2 checked (V43, last sentence of E34): 1 OK, 1 STRONGER (minor), 0 WRONG, 0 NO SOURCE.

Method: I read all files below and ran nothing. TREE = `/private/tmp/claude-501/-Users-monacelli-Documents-acic-eval/4c55500b-b735-4e27-987a-a2fa5669bae4/scratchpad/trial-build`. WD = `/Users/monacelli/Documents/acic-eval`. I never opened `truth/`. I also read the Claude Code transcript of session 9ef180f3 under `~/.claude/projects` (only the model name per message and the Write calls on `error_analysis.md`), to settle who wrote the error analysis.

## Part A: README.md

| # | Statement / row | Verdict | Source opened; evidence for non-OK, and proposed wording |
|---|---|---|---|
| 1 | Title, "course 20595, 2026, Ludovico Monacelli" | OK | design-spec l.32 ("individual project of 20595") |
| 2 | Opening note: draft 25/11, scores opened together 29/11, commands untried | OK | amendment T13, T18 (trial clone 3/12); VERIFIED.md |
| 3 | The question (how far to trust a causal estimate built by an agent) | OK | amendment N2 |
| 4 | Same agent (Opus 5.5), SATT, 231 datasets, truth hidden, `TASK.md` | OK | design-spec decision 8; `arms/*/runs.jsonl` (`claude-opus-5-5`); TASK.md is byte-identical (sha256 `6ea2b23e…`) in TREE root and all 8 arms |
| 5 | A: alone, one prompt, three runs | OK | design 8; notes T9; `prompts/arm_A.md` |
| 6 | B: interview, spec, build with a check fixed in advance, audit, person answering | OK | design 8; `analysis.md` l.78 and l.85 ("B's spec fixed a check…") |
| 7 | C: B plus Codex that re-implements and reviews the method | OK | design 8 (Terra redoes the calculations, Astra reviews the method) |
| 8 | "Predictions were sealed before the first run" | STRONGER | True for P1–P8: commit `fb4dc4f` at 17:29+01:00, A runs at 18:05 local (error_analysis V15; notes T9). But `predictions/ludovico_Call.md` (P9–P12) was sealed on 19/11 (`f47388e`, FREEZE.md), after A, B and C had run. Proposed: "Predictions P1–P8 were sealed before the first run, P9–P12 before C-all was made". |
| 9 | Analysis plan sealed before any score | OK | FREEZE.md (`1d56e67`, 24/11 14:49); no `scores/` exists |
| 10 | "every arm was frozen before the scores were opened" | OK, but tense | Freezes are in FREEZE.md (16–24/11) and the scores are unopened, but the sentence reports an event of 29/11 as past. See point 1. |
| 11 | `analysis.md` sections 1–2 give the design in full | OK | headings: "1. Question and theory", "2. Data and design" |
| 12–15 | "Start here" rows: analysis.md, error_analysis.md, reflection.md (written 1/12), VERIFIED.md | OK | files exist; reflection date is T16 and N5/N6 |
| 16 | Headline result, empty until the scores are opened | OK | N2, N10 and the plan (all plans) |
| 17 | "Repository holds frozen answers, `truth/datasets.csv` (added when the scores were opened), `scores/`" | OK, but tense | build_repo.py step 9 copies them only if `scores/OPENED.json` exists. "added when … were opened" is past tense for a future event. |
| 18 | Python 3, numpy, pandas; the command `score.py compare B A1 A2 A3 --out scores` | OK | score.py argparse (`compare`, `--out`) and `sq_loss` read `scores/<arm>/datasets.csv`; imports numpy and pandas; plan l.69 gives the same command with the default `--reps 10000 --seed 20261116` |
| 19 | First command recomputes the comparison from the per-dataset scores | OK | score.py `cmd_compare` |
| 20 | Second command: script written by Ludovico without an agent, same number and RMSEs from estimates and true effects (V41) | OK (plan) | amendment N10, D2; V41 row. The file does not exist yet. N10 says it starts from `estimate`, `satt`, `sd_y`, not from `error`. |
| 21 | A clone cannot recompute individual-effect error; datasets not stored | OK | FREEZE.md "Agent data, truth and scores"; build_repo.py zip note |
| 22 | `generate.R` rebuilds from `seeds.json` with `aciccomp2016`; `agent_data_sha256.csv` lists the hashes | OK | generate.R header and `library(aciccomp2016)`; TREE csv has 308 rows with `sha256_gz,sha256_csv` |
| 23 | Map: `report/` | OK | TREE `report/` holds analysis.md, error_analysis.md, VERIFIED.md |
| 24 | Map: `docs/design/` | OK | TREE has both files, "English translation" in the headers |
| 25 | Map: `docs/reflection_facts.md` | OK | WD file, header "numbers and dates … each with the file it comes from" |
| 26 | Map: `predictions/` "sealed before the first run, with their hashes" | STRONGER | `SHA256SUMS`, astra.md, fable.md, ludovico.md exist. `ludovico_Call.md` is sealed on 19/11 (see #8). Proposed: "…sealed before the arms they concern (P1–P8 before the first run, P9–P12 before C-all)". |
| 27 | Map: `analysis_plan/` | OK | plan sections 3–4 give the decision rules |
| 28 | Map: `TASK.md` | OK | see #4 |
| 29 | Map: `prompts/` | OK | every `prompt-*.md` in the logs of A1–A3, B, B-try1, C and C-all matches a file in `prompts/` by sha256; the only non-matches are the probe's prompts. `final_review.md` is in WD, not in TREE. |
| 30 | Map: `arms/A1,A2,A3,B,C,C-all` ("src/, answers/, results/ (report and claims log), plan.md, mistakes.md, logs/ (transcripts and receipts)") | STRONGER | Checked in TREE: all six have `src/`, `answers/`, `plan.md`, `mistakes.md`, `results/report.md` and `results/claims.jsonl`. But `logs/` of A1–A3 holds only `claude/` and `runs.jsonl`; receipts (`logs/verifiche/`) exist only in B, C and C-all. "As frozen" holds only for `answers/`, `src/` and `results/` (FREEZE.md: `data/derived` dropped, transcripts redacted so no longer hash to the tag). Proposed: "…`logs/` (transcripts; receipts in B, C and C-all)", and "the frozen parts are `answers/`, `src/`, `results/`". |
| 31 | Map: `arms/B-try1` | OK | FREEZE.md; TREE has no `answers/` |
| 32 | Map: `arms/probe` | OK | TREE holds `logs/` only; FREEZE.md "logs only" |
| 33 | Map: `arms/R-BART`, `R-BART-plain`, `R-OLS` ("`run_R.R`, `r_freeze/`") | OK | each has `answers/`, `run_log.csv`, `session_info.txt`. `run_R.R` and `r_freeze/` are at the TREE root, not inside `arms/R-*`; the wording is ambiguous. |
| 34 | Map: `harness/` | OK | TREE `harness/{my-analysis, skills (5), reference/ricevuta.py + wf-modes.md, README.md}` |
| 35 | Map: `seeds.json`, `generate.R` | OK | exist |
| 36 | Map: `make_arm.py`, `run_arm.py`, `codex_step.py`, `setup_arm_C.py` | OK | docstrings: create arm / run one headless session / run a Codex step from outside the arm / give arm C its spec |
| 37 | Map: `score.py`, `prereg_check.py` "the lock that kept it closed until the seals were intact, every arm frozen and the date reached" | STRONGER | prereg_check docstring and V17 (10 of 11 checks pass; the date fails until 29/11). The lock has not yet seen the date reached. Proposed: "the lock that keeps the scorer closed until…". |
| 38 | Map: `analysis.py`, `p7_search.py`, `t13_open_scores.sh`, `analysis_inputs/` "…the one script that opened the scores" | STRONGER | The script has never run on the truth (amendment edge case; rehearsal only). Proposed: "the one script that opens the scores, run on 29/11". |
| 39 | Map: `rehearse_t13.py` | OK | docstring; receipts `t13-rehearsal` |
| 40 | Map: `report_tables.py`, `fixture_scores.py` | OK | docstrings ("It computes nothing", "Made-up scores … Reads … nothing under truth/") |
| 41 | Map: `truth/datasets.csv`, `scores/`, `results/` marked *after 29/11* | OK | not in TREE (TREE has only `results/knobs.csv`) |
| 42 | Map: `baseline/` | OK | `codex_sol.csv`, `claude_subagent.csv`, `compare.py`, `agreed.csv`; notes T7 |
| 43 | Map: `costs/` | OK | `costs/README.md` (tokens, cost, interventions) |
| 44 | Map: `checks_d15/`, `calibration/` | OK | `checks_d15/README.md`; notes l.228–240 (the calibration sets TOLERANCE for the Terra comparison) |
| 45 | Map: `logs/` | OK | TREE has `verifiche/`, `model_calls.csv`, `control_checks/`, `remedy-log.md` (English translation); also `probes/` and `guard_proposals/`, unmentioned |
| 46 | Map: `notes.md` | OK | exists |
| 47 | Map: `provenance/` | OK | FREEZE.md, build_repo.py, hashes present |
| 48 | Map: `test_*.py` | OK | exist (WD: 10 files; TREE: 7) |
| 49 | Who wrote what: `analysis.md`, control session (Fable 5.2), checked by Sonnet 5.5, record in `control_checks/` | STRONGER | Authorship OK (CONTROL_SESSIONS: 4c55500b = `claude-fable-5-2`; model_calls.csv l.71). Reader OK (`2026-11-25-verify-analysis-draft.md`: `claude-sonnet-5-5`). But VERIFIED.md says the check covers sections 1–2 of the draft only; sections 3–4 are stubs and 6 last changes are unchecked. Proposed: "a reader … checked sections 1–2 of the draft on 25/11; the final text is checked on 30/11". |
| 50 | `error_analysis.md`: control session; "same kind of reader, twice on 24/11" | STRONGER (minor) | Authorship OK: first draft written in session 9ef180f3 by `claude-fable-5-2` (transcript Write at 17:06Z, model `claude-fable-5-2`), corrected and extended in 4c55500b (also Fable 5.2). The two readers are `claude-sonnet-5-5`, two records dated 24/11. VERIFIED.md says text added on 25/11 is not checked (V31 wording, V43, last sentence of E34) and 5 last changes of 24/11 are not either. Proposed: add "; rows added on 25/11 not yet checked". |
| 51 | V41 and V42 (29/11 and 1/12); Ludovico reads and approves (1/12) | OK | N9, T14, T16; error_analysis 1.6 |
| 52 | `reflection.md`: Ludovico alone; the control session lists differences, does not rewrite | OK | N6, N7 |
| 53 | `README.md`: control session; check to do | OK | N8, T15; VERIFIED row "Not checked by a reader" |
| 54 | `recompute_headline.py`: Ludovico alone, 29/11 | OK | N10, D2, T14 |
| 55 | Paragraph: "The control session is the Claude Code session that built the evaluator, launched the arms and ran most checks … never worked inside an arm" | STRONGER | The text is copied from error_analysis l.10–12. There were four control sessions (CONTROL_SESSIONS): e836e272 (arms A, B) and 0b010367 (C, C-all) ran on `claude-opus-5-5`; 9ef180f3 on Opus then Fable 5.2; 4c55500b on Fable 5.2. The table says "Fable 5.2" for all. Proposed: "The control sessions are the Claude Code sessions that built the evaluator and ran the checks (four sessions, Opus 5.5 until 24/11, Fable 5.2 from then; the documents above were written by Fable 5.2 ones)". "Never inside an arm" is only the error analysis's own claim; I did not test it. |
| 56 | Not in repo: original git histories, kept in a private repository | OK | FREEZE.md; V20; TREE `.git` has only the 5 new commits and there is no nested `.git` |
| 57 | Not in repo: control-session transcripts | OK | TREE has no `.jsonl` outside `arms/*/logs`, `arms/C*/codex` outputs, `checks_d15`, `logs/probes` (a Haiku probe) |
| 58 | Not in repo: paper PDF, per-unit truth | OK | TREE has no `*.pdf`, `paper/` or `truth/`; EXCLUDE_EVAL contains "paper" |
| 59 | Not in repo: "one e-mail address and two account identifiers replaced" | WRONG (minor) | `build_report.json`: `distinct_emails: 1, distinct_ids: 2`, with `account_ids: 350` and `organization_ids: 377` (redact_transcripts.py handles `accountUuid` and `organizationUuid`). So the two are one account id and one organisation id. Proposed: "with one e-mail address, one account id and one organisation id replaced". |

(Rows are numbered up to 59 because #12–15 count four; the total is 58 statements.)

## Part B: `report/error_analysis.md`

| Item | Verdict | Evidence / proposed wording |
|---|---|---|
| V43 (section 1.5, l.99) | STRONGER (minor) | Supported, from `rehearse_t13.py` and both receipts `20261125-193150…` (18 of 18) and `20261125-200509…` (19 of 19; `codice_uscita` 0, `esito` superato; its `rehearse_t13.py` sha256 `4bc0c10c…` equals the current file): same `t13_open_scores.sh` (byte check), made-up truth from the agent's files (z, y) and random effects, wrapper redirects every output, nothing in `truth/` is read (the docstring; `analysis.py` never reads it; the notes say none of the numbers was looked at), nine arms (the `ARMS` list), "231 valid answers and 231 valid individual-effect files" in each arm. Two points: (a) "every planned table is written" is stronger than the check. The check is that the 14 files of the list hard-coded in `rehearse_t13.py` exist (plan section 9 says only that `analysis.py` writes "every table of this plan"), plus 17 tables laid out by `report_tables.py`. (b) "Not covered" omits that the wrapper makes `prereg_check.py` pass when the date is its only failure, so the lock opening on the date is not exercised (notes 25/11 19:30 say so). The row also does not say which of the two receipts (same id) it means. Proposed: "the 14 result files of `analysis.py` and the 17 report tables are written … Not covered: the real truth files, and the lock opening on the date (its wrapper lets the date failure pass; V18 covers the lock)". |
| E34, last sentence: "Past its first step the script cannot run on the real arms against the truth before 29/11; on 25/11 it was rehearsed on the real answers against a made-up truth (V43)" | OK | Amendment edge-case table ("after the first step it has never run on the real arms"); prereg_check date failure (V17); notes 25/11 19:30; `t13_open_scores.sh` reads the real answers (`$HOME/acic-arms/<arm>/answers`, `answers/R-*`). |

## The five points

**1. Tense and status.** Sentences that state as done something that has not happened:
- l.20–21 "every arm was frozen before the scores were opened" (the freezes are real; the opening is not);
- l.39 "truth/datasets.csv, added when the scores were opened" (this sits under a heading marked "to be completed");
- map, `score.py`/`prereg_check.py`: "kept it closed until … the date reached";
- map, `t13_open_scores.sh`: "the one script that opened the scores".

Related, not about scores: "Who wrote what" says checked "by a reader" for `analysis.md` and the error analysis in the present tense, but only the draft is checked (VERIFIED.md).

The opening note says the scores are opened on 29/11 and that parts needing them are marked *after 29/11*. It does not cover these sentences: they are not marked and are in the past tense. It is not clear enough for a reader. Proposed addition to the note: "Sentences below that speak of opening the scores in the past tense describe the plan of 29/11 and are rewritten then."

**2. `arms/...` rows.** The sub-folders exist in TREE for A1, A2, A3, B, C, C-all (see #30). The caveats are the A-arm `logs/` (no receipts) and the word "as frozen". `arms/B-try1`, `arms/probe` and `arms/R-*` match their rows. The `run_R.R` and `r_freeze/` named in the R row are at the TREE root.

**3. "Who wrote what".** See #49–#55. Models: Fable 5.2 wrote `analysis.md` (4c55500b) and the README (4c55500b). The error analysis was first written in 9ef180f3 on Fable 5.2 (the transcript shows the Write by `claude-fable-5-2`; CONTROL_SESSIONS lists that session as "Opus 5.5, then Fable 5.2", switch at 13:27Z, before the 17:06Z Write) and was extended and corrected in 4c55500b (Fable 5.2). The readers are Sonnet 5.5 (`model_calls.csv` l.55, l.59, l.64). "Twice on 24/11": the two records `2026-11-24-verify-error-analysis.md` (9ef180f3) and `2026-11-24-recheck-error-analysis.md` (4c55500b, two turns), both OK. Problem: "the control session" is presented as one Fable 5.2 session; the sessions that built the evaluator and ran the arms were Opus 5.5.

**4. "What is not in this repository".** Against TREE: no paper PDF, no `truth/`, no `PROJECT_MEMORY.md`, no `docs/specs`, no control-session transcripts, no nested `.git`. The new history has 5 commits ("Trial Build …"). The identifier claim is imprecise (#59). Missing from the list, though absent: the Italian working memory and the Italian originals of the spec and remedy log (EXCLUDE_EVAL; FREEZE.md mentions them), `data/derived` of the arms, B-try1's answers, and the 308 agent data files (stated elsewhere in the README).

**5. What a first-time reader cannot find.**
- Undefined terms: "arm" (A/B/C are described, "arm" itself is not), "C-all" (appears only in the map; it is the exploratory arm with every Codex finding accepted, notes l.397), "frozen", "sealed", "receipt", "evaluator", "headline number" (two readings, A1 of the amendment), P1–P12, R arms/BART, and "control session" (used in the table at l.92 and defined only at l.98).
- Dates are dd/mm without a year in the body.
- The map omits paths that are in TREE: `arm_template/`, `arm_C_amendments/`, `check_R_answers.py`, `export_knobs.R`, `calibrate_tolerance.py`, `checks_d15.py`, `model_calls_index.py`, `results/knobs.csv`, `repo_structure.md`, `logs/probes/`, `logs/guard_proposals/` (shell-guard rules, outside the experiment; `error_analysis.md` says so), `arms/B/{docs,tests,codex}`.
- `repo_structure.md` (not in EXCLUDE_EVAL) says "the submission repository has not been built", which contradicts the repository itself. It needs a row or an exclusion.
- No pointer to the Italian field names of the receipts (`harness/README.md` has it).
- No pointer to the zips or to the licence.

## Not checked

- `recompute_headline.py`, `truth/datasets.csv`, `scores/`, `report/reflection.md`: they do not exist. The README's description of them is checked against the amendment only.
- Not run, per the rules: any script or test. I did not verify the "59 paths" of VERIFIED.md or `test_report_verified.py`.
- "Control session never worked inside an arm" is not tested; I only note it is copied from the error analysis.
- Not tested: whether `analysis.py` writes exactly the files listed in `rehearse_t13.py` beyond a grep of its output names; the 17 tables of `report_tables.py`; whether the 14 files cover every table of the plan.
- The redaction counts and the distinct split (1 account id + 1 organisation id) are inferred from `build_report.json` and the script, not from the transcripts.
- I did not read the transcripts of sessions e836e272, 0b010367 or 4c55500b to confirm who wrote each file: authorship of `analysis.md` and the README rests on `model_calls.csv`, CONTROL_SESSIONS and notes.
- I did not compare the TREE copies of the arms with the frozen tags (FREEZE.md "equal" is taken from the build).
- Not opened: `logs/control_checks/2026-11-25-verify-reflection-facts.md` and the "43 checks" of the fact sheet.

`````
