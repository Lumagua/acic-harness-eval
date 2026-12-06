# The decided list applied to the README by a subagent (5/12)

- **When:** 2026-12-05 16:52 to 2026-12-05 16:53 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 4 Bash, 3 Read, 1 Write.
- **What this subagent did:** it applied to the file the list of changes Ludovico had decided on 4/12 in a review
  session, with the fixes of the checker that had read the list before (`logs/control_checks/2026-12-05-check-decided-list-*.md`).
  It edited that one file and committed nothing.
- **Checked afterwards:** by a reader with a clean context; its record and `report/VERIFIED.md` say what was found.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `cd6efd6a9a5d42aa…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You edit ONE file: `/Users/monacelli/Documents/acic-eval/README.md`. Do not modify, create or delete any other file in that repository, do not commit, do not run builds. Throwaway scripts go under `/private/tmp/claude-501/s/592274572521/scratchpad/apply-readme/`. Report in English.

Context. The file is the README of a course project's repository (English). The student approved a list of changes; a checker then verified the list against the sources and gave fixes. Apply the list WITH the checker's fixes, exactly, and nothing else.

Inputs (read both in full before editing):
1. The decided list, in Italian: `/Users/monacelli/Library/Application Support/Claude/side-session-notes/local_bb62344a-b48f-4d8f-91ca-4560b4122c90/proposte-readme.md` — binding part: section "Deciso da Ludovico" (D1–D6: proposals 1 to 8 are applied; block C, the taste items, is not) and the section "Per la sessione delle correzioni". The English texts are in blocks A (proposals 1–4) and B (5–8), as modified by D1–D6.
2. The checker's report: `/Users/monacelli/Documents/acic-eval/logs/control_checks/2026-12-05-check-decided-list-readme.md`, section "Report".

My decisions on the checker's points (they override the list where they differ):
- Proposal 1: apply fixes 1a (the two blocks defining A, B, C, C-all and R stay verbatim, as the first paragraphs of the design section, before "The predictions were sealed…"), 1b ("Who did what" in the cross-reference of "Words used here"), 1c (both places: "No agent arm is separated from the reference BART … which is not proof that they are equal", with the checker's wording) and 1d (cite both result files).
- Proposal 2: the eight entries of "What Ludovico decided", with the checker's corrected wording for "Arm B", "After the blind review of 30/11", "The two reports" and the final sentence on the interventions; the Reflection entry and the table row as D1 gives them. Do NOT add an entry on a reading of V52. Nothing may say or imply that Ludovico ran a check, and nothing stronger than "He wrote `report/reflection.md` himself" (no "alone", no "without an agent").
- Proposal 3: as decided, with "(same place: `docs/design/design-spec.md`, "New facts")" in row 3.
- Proposal 4 (the map in six groups): with fixes 4a (the sentence on relative paths; full paths `report/VERIFIED.md`, `provenance/FREEZE.md`, `provenance/build_repo.py`), 4b (`prompts/final_review.md` in group 6 with the checker's row) and 4c for two rows only: `arms/README.md` in group 3 and `logs/README.md` in group 6, with the checker's texts (those two files are being added by another change). Do NOT add a row for a figure script (I add it later). Apply the optional 4e note. DELETE the row for `prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md` with no replacement, and remove from the `prompts/` row any mention of Reflection prompts: those two files leave the tree (checker's point 5).
- Proposal 5: with the checker's header "Coverage of the 95% interval (95% interval for the coverage in brackets)" and with the old sentence "Errors and lengths are in units of the outcome's standard deviation, over 231 datasets (…)" deleted where "How to read the table" now says the same.
- Proposals 6 and 7: as decided.
- Proposal 8: move only the sentence(s) "On 3/12 the three commands … receipt `reproduce-clone-trial` in `logs/verifiche/`)." under the commands; the sentence on V52's `compare.py` and `openpyxl` stays after the explanatory paragraph.
- The header line currently says "**Final version, 3/12/2026.**"; wherever the decided text keeps a statement of the version (for instance "State of this version"), write "5/12/2026".
- "What is not in this repository" stays as it is, including its clause on the working folder `checks_ludovico/`. The count of control sessions stays seven with the same dates and models.

Hard rules:
- Every path named in the current README must still be named somewhere after the change, except the two Reflection prompt files (removed on purpose). Check by script: extract the backticked paths before and after and report what was lost, added or re-prefixed.
- Exactly one H1. Tables must have equal column counts per row and no unescaped `|` inside cells.
- Plain sentences in the README's style. Keep line wrapping at about 118 characters for prose; table rows on one line.
- If an anchor ("text of today") is not found exactly once, do not guess: leave that change out and report it.

When done, report:
(a) the list of headings before and after;
(b) the path comparison above;
(c) the first 40 lines of the new file, verbatim;
(d) the full text of the new section "Who did what";
(e) every change you left out and why, and anything in the list you found unclear and how you resolved it;
(f) `git -C /Users/monacelli/Documents/acic-eval status --short`.
`````

## Report

`````text
I applied the decided list with all the checker fixes to `/Users/monacelli/Documents/acic-eval/README.md` only. I did not commit or build. Nothing was left out. Throwaway files are in `/private/tmp/claude-501/s/592274572521/scratchpad/apply-readme/` (`README.old.md` is a copy of the old file, `chk.py` the checker).

**(a) Headings**

Before:
- H1: acic-harness-eval
- H2: What this is; Start here; The headline result; Reproduce the headline number; Map of the repository; Who wrote what; What is not in this repository

After (one H1; tables have equal column counts and no unescaped `|`):
- H1: acic-harness-eval
- H2: Where to find each part; How this relates to the course's brief; The design; The headline result; Reproduce the headline number; Map of the repository; Who did what; What is not in this repository; State of this version
- H3 under the map: 1. The documents; 2. What was fixed before the runs and before the scores; 3. The agents: the arms and the harness; 4. Scoring and analysis; 5. Checks and recomputations; 6. Records and provenance

**(b) Backticked paths, before and after (script)**
- **Lost as written, all re-prefixed or still named in full form:**
  - `A2`, `A3`, `B`, `C`, `C-all`, `R-BART-plain`, `R-OLS` are now `arms/…`.
  - `control_checks/`, `guard_proposals/`, `probes/`, `reruns/`, `verifiche/`, `model_calls.csv` are now `logs/…`.
  - `final_review.md` is now `prompts/final_review.md`.
  - `FREEZE.md` and `build_repo.py` are now `provenance/FREEZE.md` and `provenance/build_repo.py`. `FREEZE.md` is also named in full in the "Words used here" paragraph.
  - `check_regeneration.py`, `truth_units_sha256.csv` and `original_history/` are now `provenance/…`. All three were already named in full elsewhere.
  - `VERIFIED.md` is now `report/VERIFIED.md`.
- **Removed on purpose:** `reflection_codex.md` and `reflection_codex_revision.md`. They are not named anywhere in the new README.
- **Added:**
  - Map rows: `arms/README.md`, `logs/README.md`.
  - Sources in the "Who did what" list: `predictions/ludovico.md`, `predictions/ludovico_Call.md`, `costs/interventions.csv`, `arms/B/logs/interventions.md`, `arms/C/logs/interventions.md`, `logs/control_checks/2026-11-30-final-blind-review-decisions.md`, `logs/interventions.md`.
  - The `arms/` folder name.
  - Full-form names: `prompts/final_review.md`, `logs/model_calls.csv`, `logs/probes/`, `logs/reruns/`, `logs/guard_proposals/`.
- Nothing else is lost.

**(c) First 40 lines**

```
# acic-harness-eval

Individual AI Project, course 20595, 2026. Ludovico Monacelli. Dates are day/month of 2026.

**What this is.** An experiment on one question: how far can one trust a causal estimate that an AI agent built? The
same agent (Claude Opus 5.5) estimates the average effect of a treatment on the treated in 231 simulated datasets
whose true effect is known to the evaluator and hidden from the agent (`TASK.md`). It works in three ways, called
*arms*: alone (**A**), inside a harness with a person answering and approving (**B**), and as B with models of a
second lab, Codex, that re-implement the computation and review the method (**C**).

**The result.** The confirmatory test does not separate the harness from the agent alone; the prediction that the
harness would clearly win (P1) is refuted (`results/comparisons.csv`, `results/predictions_verdicts.csv`). No agent arm
is separated from the reference BART, a computation with no agent, in RMSE, which is not proof that they are equal;
the arms differ in their intervals (`results/arm_summary.csv`). The numbers are under "The headline result".

## Where to find each part

| Part | Open |
|---|---|
| **Analysis**: the question, the design, the results and their limits | `report/analysis.md` |
| **Error analysis**: what was checked, how, against what; the errors found and their causes | `report/error_analysis.md` |
| **Reflection**, in one page: what went wrong, why, and what it implies for relying on the agent | `report/reflection.md` |
| **Code of the agents** | each arm's `src/` under `arms/` (`arms/A1`, `arms/A2`, `arms/A3`, `arms/B`, `arms/C`, `arms/C-all`; C and C-all: also the second lab's `codex/`); the harness that B, C and C-all ran in is `harness/` |
| Which report file was checked against its sources, and what was not | `report/VERIFIED.md` |
| Everything else | "Map of the repository", below |

## How this relates to the course's brief

The brief gives each student a dataset and a free agent, OpenCode, to use over four working sessions. Its comparison of
a workflow with an agent alone is, here, B against A. This project differs from the brief in three things. Ludovico
reports that the instructor allowed each of them in class; there is no written confirmation from the instructor.

| The brief | This project | What this repository records of the permission |
|---|---|---|
| a dataset given to the student | data generated locally: a dataset chosen by the student | the design spec records it as Ludovico reported it on 12/11 (`docs/design/design-spec.md`, "New facts") |
| OpenCode as the agent | Claude Code as the agent | nothing |
| — | Codex as a second lab | the design spec says that Codex is allowed, without saying who said so (same place: `docs/design/design-spec.md`, "New facts") |

## The design

```

**(d) New section "Who did what"** (the table below the list has the six rows of the old table plus the new Reflection row after the `report/error_analysis.md` row; the old paragraph on control sessions follows it unchanged):

```
## Who did what

**What Ludovico decided.** Claude Code sessions and the agents did the building, the runs and most of the writing
(table below). The decisions in this list are Ludovico's; each line names the file that records it.

- **The predictions.** On 16/11 he chose P1–P8, answering multiple-choice questions with neutral options and no
  recommendation; they were sealed before the first run (`predictions/ludovico.md`). P9–P12 are forecasts of a
  control session that he adopted unchanged (`predictions/ludovico_Call.md`).
- **The design.** He answered the interview behind the design spec and confirmed its summary; on 25/11 he answered a
  second interview and approved the amendment (`docs/design/`).
- **Arm B.** On 17/11, in the session of the first attempt (B-try1), he answered the harness's interview and approved
  the spec from which B was built (`notes.md`; `report/analysis.md`, section 2). When the arm's check failed he chose
  the first of the two fixes the agent proposed, the one it recommended, and after the audit he had one of its 13
  findings applied (`arms/B/logs/interventions.md`).
- **Arm C.** Of the 12 findings of Codex's review of the spec he accepted four and rejected eight, among them the
  three that would have changed the estimator and its interval, which had been shown to him with their costs only
  (`arms/C/logs/interventions.md`; `report/error_analysis.md`, E28).
- **The opening of the scores.** He decided to open them on 26/11 (`report/error_analysis.md`, E45).
- **After the blind review of 30/11.** For the gaps that the review's rows proposed to correct he decided in one
  sentence, not row by row: redo a detailed check, then apply what is recommended; for the coverage he chose the
  intervals. The rows about his own part he answered separately
  (`logs/control_checks/2026-11-30-final-blind-review-decisions.md`).
- **The Reflection.** He wrote `report/reflection.md` himself, on 3/12 (`report/VERIFIED.md`).
- **The two reports.** On 4/12 he approved `report/analysis.md` and `report/error_analysis.md` on the list of what had
  changed; the changes decided after that are listed in `report/VERIFIED.md`.

Every intervention of his during the build and audit of arms B and C (A and C-all had none) is logged with its minutes
in the arm's `logs/interventions.md` and counted in `costs/interventions.csv`; the interview and spec approval of 17/11
are not in that log.
```

The new table row is: `| report/reflection.md | Ludovico, on 3/12 | its row in report/VERIFIED.md says what was compared with the sources and what was left as he wrote it |`.

**(e) Left out, and what was unclear**

Nothing was left out. These are the choices I made where the list was silent:
- **Section "The design" (my heading).** The list names no heading for the design section, so I used `## The design`.
  - The A/B/C bullets and the C-all paragraph are verbatim at its start, as fix 1a asks.
  - The E45 sentence comes right after "frozen before any score existed."
  - The data sentence follows as its own paragraph.
  - "Words used here" (with the two new sentences and the cross-reference "Who did what") closes the section.
- **Code of the agents row (4e).** I appended the optional note "(C and C-all: also the second lab's `codex/`)" to the "Code of the agents" row of "Where to find each part".
- **Reproduce.** The moved sentence sits right under the commands. The V52 sentence now stands as its own paragraph after the explanatory paragraph, with its wording unchanged.
- **Brief table, row 3.** It reads "(same place: `docs/design/design-spec.md`, "New facts")", as you decided.
- **`prompts/final_review.md`** is in group 6, with the checker's row. The `prompts/` row stays in group 2 without any mention of Reflection prompts.
- **Not added:** a row for a figure script, an entry on a reading of V52, and the checker's optional rewording of the `check_R_answers.py` description.
- **Control sessions and "What is not in this repository"** are unchanged: seven sessions, same dates and models.
- **"State of this version"** reads "Final version, 5/12/2026." and keeps the V51 sentence and the pointer to `report/VERIFIED.md`.
- **Line width.** Prose lines run up to 120 characters, so about 118 as asked; table rows are single lines.
- **README is now in `report/VERIFIED.md` terms:** I did not touch `report/VERIFIED.md`. Its README row (new sha256) must be updated by another step.

**(f) `git status --short`**
```
 M README.md
 M report/error_analysis.md
 M report/reflection.md
?? logs/control_checks/2026-12-05-check-decided-list-error-analysis.md
?? logs/control_checks/2026-12-05-check-decided-list-readme.md
?? logs/control_checks/2026-12-05-check-reflection-three-sentences.md
```
`report/error_analysis.md` shows as modified now. It was not in the snapshot at the start, so another session changed it; I did not touch it.
`````
