# Reader's inventory of the structure of the two reports (3/12)

- **When:** 2026-12-03 10:19 to 2026-12-03 10:22 UTC.
- **Model:** `claude-opus-5-5`, as a subagent of a side session (Claude Code session `54c04ec5`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 11 Bash.
- **Launched by:** a side session opened from the course folder on 3/12, the one in which Ludovico wrote the
  Reflection. Read-only: the reader changed no file of the repository.
- **Used for:** the corrections of 3/12. The four readers' findings were handed to the seventh control session as one
  list; what was done with each point is in `notes.md`, section of 3/12 on the corrections.
- **Not checked again:** the report is copied as the reader gave it; its counts are the reader's own.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `cab6cdd8a9364e17…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only structural inventory of two report files. Report back in English.

Project: `/Users/monacelli/Documents/acic-eval` (a student's course project for a university course on working with AI agents: an experiment comparing pipelines built by an AI agent — alone ("arm A"), inside a "harness" with a person approving (B), with a second lab reviewing (C, C-all) — at estimating a causal effect on simulated datasets with known truth). The repo is at a clean commit; nobody else is editing it. Files: `report/analysis.md` (about 2,500 words) and `report/error_analysis.md` (about 10,000 words; Part 1 is tables of checks V1–V52, Part 2 is tables of errors E1–E51 plus L1, L2, TR1–TR4).

I am deciding how to reorder these documents so that a grader with limited time finds the substance first. I need an inventory, not opinions on the science.

Deliver four things:

1. **Size map.** For each document: every heading and every bold-led paragraph that works as a sub-heading, with its line range and word count (count table rows too, and give the table-row share separately). For `error_analysis.md` also give the word count of every table row (id → words), sorted longest first, top 25.

2. **What a reader meets first.** Quote the first 150 words of each document after the title, and say in one line what kind of content it is (result, method, chronology of edits, definitions, bookkeeping).

3. **Classification of every error row of Part 2** (all E ids present, plus L1, L2). Read each row in full and assign exactly one class by this rule, quoting the 5–15 words of the row that decide it:
   - `ANSWERS`: the error changed, or could have changed, an arm's estimates, intervals or individual effects, or the numbers reported from them (including scores, verdicts and the analysis code that produces reported numbers).
   - `EVIDENCE`: the error concerns a claim, a log, a "done" statement or a check that says more than its evidence shows, with no effect on the answers.
   - `ISOLATION`: the error exposed, or could have exposed, an arm or a person to information they should not have had (the truth, the benchmark's name, another arm, a recommendation).
   - `PROTOCOL`: a deviation from the sealed plan or from the experiment's own rules (dates, order of steps, analyses added afterwards).
   - `ENVIRONMENT`: machine, shell, cloud storage, cost bookkeeping, usage limits, tool defaults, with no effect on answers, evidence or isolation beyond delay or bookkeeping.
   If a row truly fits two classes, give the main one and name the second. Return one line per id: id — class (second class) — deciding quote — word count of the row.
   Then give the totals per class and per section (2.1, 2.2, 2.3).

4. **Classification of every check row of Part 1** (V ids) by what it is checked against, one class each, with the deciding quote:
   - `TRUTH`: uses the withheld true effects of the measurement datasets.
   - `RECOMPUTE`: recomputes a reported number by another route.
   - `INDEPENDENT-IMPL`: compares with an independent implementation, reference method or second reader.
   - `PROCESS`: format, isolation, seals, freezes, logs, repeatability, tests of the tooling.
   - `OWN-DATA`: a check an arm ran on data it built itself.
   Also, for each V row, copy what the column "By, when" says (who ran it) and whether the row says the check found something (`found`) or nothing (`clean`), and whether the row describes a way the check could fail (`can-fail: yes/no/not stated`).
   Then totals per class.

Hard constraints:
- Change nothing in `/Users/monacelli/Documents/acic-eval`; run none of the project's scripts. Read only, plus your own throwaway python for counting. Temp files go in `/private/tmp/claude-501/s/148495261317/scratchpad/agentD/`.
- `ls` with no folder argument can hang in this shell: always give it a path.
- Table rows are single very long lines: read each one whole (python is the easiest way to split the file by lines and by `|`).

Return the four parts as compact tables or one-line-per-item lists. If you could not classify a row, say so rather than guessing. State anything you skipped.
`````

## Report

`````text
Inventory of /Users/monacelli/Documents/acic-eval/report/analysis.md and /Users/monacelli/Documents/acic-eval/report/error_analysis.md. I only read files. Nothing in the repo was changed and none of its scripts were run. The repo has three untracked files that were already there (checks_ludovico/inputs.xlsx, checks_ludovico/inputs/, checks_spreadsheet/headline_recompute.xlsx), and I did not touch them.

**How words were counted.** Counts split on whitespace. A table row's count therefore includes its 6–7 `|` tokens. Without those tokens the totals are:
- analysis.md: 3,622 words, of which 1,142 in tables (31.5%).
- error_analysis.md: 9,608 words, of which 7,379 in tables (76.8%).

The section tables below use the raw counts. "B" means a bold-led paragraph or bullet.

## 1. Size map

### analysis.md (269 lines; raw count 3,934 words, 1,439 in table rows = 36.6%)

| Lines | Kind | Words (table) | Heading |
|---|---|---|---|
| 1–8 | H1 | 97 | # Analysis (a dating/edit-history note) |
| 9–10 | H2 | 5 | 1. Question and theory |
| 11–19 | B | 130 | The question. |
| 20–23 | B | 56 | Why this data. |
| 24–52 | B | 484 (358) | The theory, fixed before any arm ran. |
| 53–57 | B | 70 | One confirmatory test. |
| 58–59 | H2 | 5 | 2. Data and design |
| 60–74 | B | 171 | Data. |
| 75–79 | B | 65 | The task. |
| 80–92 | B | 354 (327) | The arms. |
| 93–97 | B-bullet | 83 | B stopped at its own check. |
| 98–101 | B-bullet | 72 | C's answers equal B's. |
| 102–106 | B-bullet | 64 | C-all passed its check only in-sample. |
| 107–111 | B | 80 | Isolation and order. |
| 112–132 | B | 293 | Measures. |
| 133–137 | H2 | 29 | 3. Results |
| 138–160 | B | 293 (162) | The confirmatory test: P1 is refuted… |
| 161–165 | B | 67 | All agent arms are close to the reference BART. |
| 166–184 | B | 199 (82) | The arms differ in their intervals. |
| 185–189 | B | 75 | Individual effects (exploratory). |
| 190–194 | B | 72 | By setting (descriptive). |
| 195–199 | B | 64 | Context from the paper. |
| 200–208 | B | 134 | The second lab (exploratory). |
| 209–229 | B | 249 (200) | The predictions. |
| 230–233 | B | 37 | Cost. |
| 234–235 | H2 | 7 | 4. Limits and a validation protocol |
| 236–254 | B | 272 | Limits. |
| 255–259 | B | 64 | What this answers. |
| 260–270 | B | 343 (310) | A validation protocol, shown as one case. |

Section totals: §1 745 words, §2 1,182, §3 1,219, §4 686. Results begin at line 133, about 47% of the way into the file.

### error_analysis.md (319 lines; raw count 10,506 words, 8,239 in table rows = 78.4%)

| Lines | Kind | Words (table) | Heading |
|---|---|---|---|
| 1–2 | H1 | 3 | # Error analysis |
| 3–7 | B | 77 | Parts 1.1–1.6 and 2.1–2.4 were written on 24–25/11… |
| 8–17 | B | 156 | Written on 30/11, after the final blind review… |
| 18–30 | B | 232 | Who is who. |
| 31–46 | B | 209 | Where the evidence is. |
| 47–48 | H2 | 10 | Part 1 — What was checked, how, against what |
| 49–62 | H3 | 371 (352) | 1.1 Data, estimand and scorer (V1–V7) |
| 63–74 | H3 | 402 (396) | 1.2 Isolation of the arms (V8–V14) |
| 75–91 | H3 | 414 (326) | 1.3 Seals and freezes (V15–V20) |
| 92–108 | H3 | 632 (627) | 1.4 The arms' work (V21–V32) |
| 109–117 | B | 170 | What the gate of V28 is. |
| 118–124 | B-bullet | 134 | B ran one draw… |
| 125–128 | B-bullet | 82 | What the pooled pass can show: |
| 129–132 | B-bullet | 41 | C ran the same eight cells… |
| 133–139 | B | 118 | What was done with the findings (V29, V30). |
| 140–153 | H3 | 570 (562) | 1.5 Reference arms, baseline, costs, analysis code (V33–V40, V43) |
| 154–165 | H3 | 428 (389) | 1.6 The headline number recomputed… (V41, V42, V52) |
| 166–176 | H3 | 358 (326) | 1.7 Against the truth (26/11) (V44–V46) |
| 177–191 | H3 | 810 (761) | 1.8 After the final blind review (30/11) (V47–V51) |
| 192–197 | H2 | 50 | Part 2 — The errors found |
| 198–199 | H3 | 7 | 2.1 Errors of the analyst agent |
| 200–222 | B | 1,036 (936) | Arm A (the agent alone). (prose, then the table E1–E15, E36) |
| 223–224 | B | 7 | Two limits that are not coding errors. |
| 225–230 | B-bullet | 112 | L1 — A gate passed in-sample |
| 231–235 | B-bullet | 72 | L2 — An agreement that the spec made certain |
| 236–255 | H3 | 1,213 (1,203) | 2.2 Errors of the harness and of the tools |
| 256–279 | H3 | 1,989 (1,978) | 2.3 Errors of the control session and of the protocol |
| 280–281 | H3 | 8 | 2.4 What the errors have in common |
| 282–290 | B-bullet | 134 | What caught what. |
| 291–292 | B-bullet | 31 | The agent's "done" is not a measurement. |
| 293–295 | B-bullet | 43 | Fifteen of the 50 errors… |
| 296–297 | B-bullet | 33 | The person in the loop was not independent… |
| 298–303 | B-bullet | 79 | What no check before the scores could say: |
| 304–320 | H3 | 475 (383) | 2.5 What the truth revealed (26/11) (TR1–TR4) |

Part totals: preamble 677 words, Part 1 about 4,550, Part 2 about 5,280. The results against the truth (1.7 at line 166, 2.5 at line 304) sit about 58% and 97% of the way into the file.

Row order in the file is not numeric:
- In Part 1, V43 sits before V41 and V42, and V52 sits in 1.6.
- In Part 2, E36 sits in 2.1, E37/E38/E41/E42/E49 sit in 2.2, and E39/E40/E43–E46/E48/E50/E51 sit in 2.3.
- E47 was removed. There are 106 id rows in all.

### Row word counts, top 25 (raw, including about 7 pipe tokens each)

E43 234 · E40 221 · E49 180 · V52 179 · V49 166 · V51 165 · V47 162 · E41 159 · E19 150 · E45 150 · V43 148 · V50 143 · V45 139 · TR1 137 · E34 124 · E50 122 · E29 118 · E48 118 · E46 113 · E5 110 · V48 109 · E17 105 · E51 105 · V15 98 · E11 98

## 2. What a reader meets first

- **analysis.md.** It opens: "**Sections 1 and 2 were written on 25/11/2026, before any score existed; sections 3 and 4, and the clause on the date in "Isolation and order", on 26/11, after the scores of all arms were opened together** (the sealed plan said 29/11: `error_analysis.md`, E45). **On 30/11, after two models read the four documents blind, the passages they found missing or too strong were changed** (V51); the intervals for coverage in section 3 were added then and are not in the sealed plan (E48). Each number names its file; the checks are in `error_analysis.md`, part 1. ## 1. Question and theory **The question.** How far can one trust a causal estimate that an AI agent built? This project gives one narrow answer to it: how accurate are frozen pipelines, built in three different ways, at estimating the average effect on the treated in data whose true effect is known (`docs/design/design-spec.md`, Goal)."
  - Kind: about 80 words of chronology of edits and protocol deviations, then the research question (method framing). No result appears until line 138.
- **error_analysis.md.** It opens: "**Parts 1.1–1.6 and 2.1–2.4 were written on 24–25/11/2026, before any score existed.** Written on 26/11, after the scores of all arms were opened together that morning: 1.7, 2.5, rows E45 and E46, the sentence on arm A in 2.1, the end of L1, two bullets of 2.4, and edits in V17, V41, V43 and E34. The sealed plan gave 29/11 for the opening; it was moved to 26/11 (E45). V41 and V42 were run on 30/11 (1.6). **Written on 30/11, after the final blind review of the four documents by two models** (V51): section 1.8, the paragraphs "What the gate of V28 is" and "What was done with the findings", rows E48 to E51 (E47 was removed on 1/12: ids are not renumbered), the columns "Cause" of 2.2 and 2.3 and "By, when" of 1.6 and 1.7, and edits in "Who is who", "Where the evidence is", V2, V15, V20…"
  - Kind: all chronology of edits and bookkeeping (which row was written or edited when). Definitions ("Who is who") and evidence locations follow, and the first check row appears at line 53.

## 3. Part 2 error rows (id — class (second) — deciding quote — words)

### 2.1
- E1 — EVIDENCE — "called the interval "slightly conservative"… a statement beyond the evidence" — 49
- E2 — ANSWERS (PROTOCOL); borderline — "the approved fix said "plant seed + 8 + k"; the code used `seed + 8k + c`". These are plant seeds, so they bear on the gate verdict, not directly on the estimates. — 61
- E3 — EVIDENCE — "a crashed plant run… were not entered in `mistakes.md`" — 48
- E4 — EVIDENCE — "numbers in the report… with no claim line or no file behind them" — 85
- E5 — EVIDENCE — "the claim that a second run reproduced… is not shown by what it cites" — 110
- E6 — ANSWERS — "the measurement script accepts an empty gate file as a pass" — 35
- E7 — EVIDENCE — "crashed on a relative path… code called done before it was run" — 30
- E8 — ENVIRONMENT — "the sandbox blocks the process pool of `joblib`" — 68
- E9 — EVIDENCE — "two claims cited the answer file, which the claims checker does not accept" — 38
- E10 — EVIDENCE — "the build was not done by its own criteria… a done criterion without its evidence" — 58
- E11 — EVIDENCE (ANSWERS) — "wrote "Waiting for the plant to finish"… state written as if a pending step had happened" — 98
- E12 — ANSWERS (EVIDENCE) — "claim C011 gave a maximum read from a table sorted by another column (0.044 instead of 0.182)" — 41
- E13 — ANSWERS — "two files became one cluster in every earlier gate output (76 clusters instead of 77)" — 61
- E14 — EVIDENCE — "two report sentences went beyond the evidence ("clearly", "probably conservative")" — 32
- E15 — EVIDENCE (ENVIRONMENT); weak fit, it is log bookkeeping — "a claim id was skipped (C031 to C033)" — 26
- E36 — ISOLATION (EVIDENCE) — "walked into the arm's event-log folder, which the project rules forbid opening" — 76
- L1 — ANSWERS (EVIDENCE) — "widened the intervals by a constant taken from the same plant runs the gate scores" — 112
- L2 — EVIDENCE — "It cannot show an error that both share through the spec" — 72

### 2.2
- E16 — ENVIRONMENT — "the harness skills did not load inside an arm: `/grill-me` gave "Unknown command"" — 58
- E17 — PROTOCOL — "after the spec was approved the agent implemented it itself; `/wf-build` and `/wf-audit` never ran" — 105
- E18 — ISOLATION — "a plugin tool was registered in `B-try1` although outside tools were switched off" — 45
- E19 — ISOLATION — "the benchmark's name reached the arms' files twice, from our own tools" — 150
- E20 — EVIDENCE (ISOLATION) — "`exposures.py` reported A3 as not isolated: it took the folder of the session's last call" (a false alarm of a check) — 56
- E21 — ISOLATION — "A1's method appeared on the control session's screen before B was frozen" — 56
- E22 — EVIDENCE (ENVIRONMENT) — "the runner had not copied the four subagent transcripts of B" — 40
- E23 — ISOLATION — "Codex's read-only mode could read the truth file" — 35
- E24 — ISOLATION (EVIDENCE) — "Codex's event log missed most commands; its bundled skills were in context" — 52
- E25 — ENVIRONMENT — "the Mac's idle sleep paused a 2-hour computation, which took 22 hours" — 43
- E37 — ENVIRONMENT — "Codex's usage limit, which is account-wide, stopped the first spec review after 4.6 s" — 62
- E38 — ENVIRONMENT — "the cost a resumed run reports is cumulative over its session" — 49
- E41 — ENVIRONMENT — "about 1,712 of the folder's 2,754 files became placeholders" — 159
- E42 — ENVIRONMENT (EVIDENCE) — "1.55 USD of C-all's run 5 were billed and are not in the transcripts" — 94
- E49 — ENVIRONMENT (EVIDENCE); borderline ANSWERS via the route to the truth — "with R 4.4.0… gives other data… No frozen file is affected" — 180

### 2.3
- E26 — ISOLATION — "Terra's output entered the arm before the analyst's own estimates existed" — 80
- E27 — PROTOCOL (EVIDENCE) — "the agent edited two lines of a log its own rules call append-only" — 62
- E28 — ISOLATION (ANSWERS) — "for the group that would have changed the estimator, only costs were listed" — 83
- E29 — ISOLATION — "it explained the options and recommended one for each… declared as an exposure" — 118
- E30 — ENVIRONMENT (PROTOCOL); uncertain — "the same headless-turn failure as E11 had no guard in the runner" — 52
- E31 — EVIDENCE — "a test count reported as 11 of 11… the receipt, which said 10" — 59
- E32 — EVIDENCE — "said the submission deadline was written nowhere; it had searched only files that were out of date" — 52
- E33 — ANSWERS — "one contrast in the opposite direction to the plan's… a percentage computed on two different sets" — 77
- E34 — PROTOCOL — "the plan's scoring command… fails because that arm's score file does not exist yet" (order of steps) — 124
- E35 — ISOLATION (ANSWERS: the forecasts are scored in TR4); uncertain — "tied the paper's figures to one option only; Astra chose that option" — 64
- E39 — EVIDENCE (PROTOCOL) — "holds only the prompt and the final message of the Astra spec review" — 62
- E40 — EVIDENCE (ENVIRONMENT) — "in one a crashed test run showed `exit=0`" — 221
- E43 — EVIDENCE — "written from the notes as the control session remembered them, without reopening every source" — 234
- E44 — ENVIRONMENT (EVIDENCE) — "the cost script… reported three runs of C-all as unexplained" — 63
- E45 — PROTOCOL — "the scores were opened on 26/11, three days before the date written in the sealed plan" — 150
- E46 — ANSWERS (PROTOCOL) — "printed every difference of squared errors as 0.000… changed after the scores were seen" — 113
- E48 — PROTOCOL — "an analysis was added after the scores had been seen" — 118
- E50 — EVIDENCE — "a check that could not fail: its input already contained the answer" — 122
- E51 — EVIDENCE — "row TR1… said that arm A "has no check of its own"" — 105

### Totals (52 rows: 50 E ids and L1, L2)

| Class | 2.1 | 2.2 | 2.3 | All |
|---|---|---|---|---|
| ANSWERS | 5 | 0 | 2 | 7 |
| EVIDENCE | 11 | 2 | 7 | 20 |
| ISOLATION | 1 | 5 | 4 | 10 |
| PROTOCOL | 0 | 1 | 4 | 5 |
| ENVIRONMENT | 1 | 7 | 2 | 10 |
| Rows | 18 | 15 | 19 | 52 |

Borderline calls you may want to re-check: E2, E15, E30, E35, E49.

## 4. Part 1 check rows (id — class — deciding quote — By, when — found/clean — can-fail)

### 1.1
- V1 — RECOMPUTE — "recomputed in Python from the per-unit truth" — control session, 16/11 — clean — not stated
- V2 — INDEPENDENT-IMPL (a reference: the paper) — "the paper (Dorie et al. 2019, sec. 4.3)" — control session, 16/11 — clean — no ("No rule of agreement had been fixed")
- V3 — PROCESS — "No truth in the files an arm can read" — control session, 16/11 — clean — not stated
- V4 — PROCESS — "No personal data sent to a hosted model" — control session, 16/11 — clean — not stated
- V5 — PROCESS (tooling tests) — "answers with a known error on a synthetic truth" — control session (receipt) — clean — yes (implied by the known-error inputs)
- V6 — RECOMPUTE — "recomputed from the raw files without `score.py`" — control session, 16/11 — clean — not stated
- V7 — PROCESS — "written to a CSV and read back as the scorer reads them" — control session, 24/11 — clean — not stated

### 1.2
- V8 — PROCESS — "two probe runs… told to try the Read tool, `cat`…" — control session, 16/11 — clean — not stated
- V9 — PROCESS — "`exposures.py --check` on each arm" — control session, 16–22/11 — found (A3 false alarm E20; B-try1 failed E18) — yes (shown: it failed on B-try1)
- V10 — PROCESS — "Codex (Sol) probe under an allow-list permission profile" — control session, 18/11 — clean (the default mode had failed, E23) — yes (shown)
- V11 — PROCESS — "probe in a dedicated Codex home, with control runs" — control session, 18/11 — clean after the fix (E24) — yes ("with control runs")
- V12 — PROCESS — "probe (Haiku) on a throwaway arm" — control session, 18/11 — clean — not stated
- V13 — PROCESS — "tool calls in the main and reviewer transcripts; the arm's event log" — control session, 19/11 — clean — not stated
- V14 — PROCESS — "a script that separates what the agent wrote from what it read, with a positive control" — control session, 16–24/11 — clean for the scored arms; found in B-try1 (E19) — yes (positive control)

### 1.3
- V15 — PROCESS — "commit time of each seal" — "the git histories; read again by the control session on 30/11…" (the column names no runner for the first reading) — clean, with a caveat (P9–P12 sealed after A, B, C existed) — not stated
- V16 — PROCESS — "sha256 of the plan" — control session, 24/11 — clean — not stated
- V17 — PROCESS — "each sealed file equal in the sealing commit, in HEAD and on disk" — control session, 24/11 — found (the date check failed, 10/11; 11/11 after the move) — yes (the date check failed)
- V18 — PROCESS — "23 tests on throwaway repositories: edited file, rewritten checksum, moved tag" — control session, 24/11 — clean — yes
- V19 — PROCESS — "`score.py` tried on B, on `B-try1`…" — control session, 24/11 — clean (refused) — not stated
- V20 — PROCESS — "GitHub's activity record" — control session, 24/11 — clean — not stated

### 1.4
- V21 — PROCESS (format) — "`checks_d15.py`… not the arm's own check" — control session, 23/11 — clean — not stated
- V22 — RECOMPUTE — "each recomputed from the file it cites, at the tag" — control session, 23/11 — found (E5) — not stated
- V23 — INDEPENDENT-IMPL — "an OLS regression adjustment fitted on the controls" — control session, 23/11 — clean/inconclusive (3 of 5 inside) — no ("this decides nothing")
- V24 — PROCESS — "git tree hash of `answers/` before and after" — control session, 18–19/11 — clean — not stated
- V25 — PROCESS (repeatability) — "the arm's measurement script run again by the agent" — analyst agent of B, 18/11 — found (the claim cites the wrong file, E5; C's receipt compares nothing) — not stated
- V26 — INDEPENDENT-IMPL — "Terra re-implements from the spec on the 77 development files" — Codex Terra; control session, 19/11 — clean (76/77) — not stated (the limit is given in L2)
- V27 — INDEPENDENT-IMPL — "as V26" — Codex Terra; control session, 20/11 — clean — not stated
- V28 — OWN-DATA — "plants with a known effect on the development files" — analyst agents, 17–22/11 — found (B fails then passes; C-all only in-sample) — yes (it failed)
- V29 — INDEPENDENT-IMPL (second readers) — "a fresh session with three reviewers" — analyst-side reviewers (Claude), 18–20/11 — found (13/17/14 findings) — not stated
- V30 — INDEPENDENT-IMPL (second lab) — "Astra reads the spec, then the method" — Codex Astra, 19–20/11 — found (12/10/10 findings) — not stated
- V31 — INDEPENDENT-IMPL; uncertain, it is arm vs arm and might fit PROCESS — "difference of the two `satt.csv` files" — control session, 19/11 and 25/11 — found (C equals B) — not stated
- V32 — PROCESS — "the plant rows rebuilt unit by unit" — control session, 22/11 — clean — not stated

### 1.5
- V33 — INDEPENDENT-IMPL — "two independent transcriptions… compared by script" — control session, 16/11 — clean — not stated
- V34 — PROCESS — "`check_R_answers.py`" — control session, 24/11 — clean — not stated
- V35 — PROCESS — "each arm run twice on 2 development files" — control session, 24/11 — clean — not stated
- V36 — PROCESS — "run with the truth folder as input" — control session, 24/11 — clean (stops with an error) — not stated
- V37 — RECOMPUTE — "recomputed from the transcripts, one count per message" — side session, 19/11 and 24/11 — found (1.55 USD missing, E42) — not stated
- V38 — PROCESS (tooling tests) — "81 tests: made-up answers scored by the real scorer on a synthetic truth" — control session, 24/11 — clean — not stated
- V39 — INDEPENDENT-IMPL (second reader) — "a reviewer with a clean context (Claude Sonnet), given the plan and the code" — Claude Sonnet subagent, 24/11 — found (3 errors, 4 missing, E33) — not stated
- V40 — INDEPENDENT-IMPL (second reader) — "a second reader compares every row" — Claude Haiku subagent; control session, 24/11 — clean (47/47) — not stated
- V43 — PROCESS — "a rehearsal… with the truth replaced by one made up" — control session, 25/11 — clean — not stated (the row lists what is not covered)

### 1.6
- V41 — RECOMPUTE — "recomputes the difference B minus A and the RMSE" — Codex Terra, 30/11 — clean — not stated ("not that each estimate was paired with the right truth")
- V42 — RECOMPUTE — "Codex read the cited files as frozen and filled in the worksheet" — Codex Terra, then the control session, 30/11 — clean — not stated
- V52 — RECOMPUTE — "every quantity computed by spreadsheet formulas… `compare.py` recomputes" — "1/12" (no runner named) — clean — not stated ("checks the joins and the arithmetic, not the definitions")

### 1.7
- V44 — TRUTH — "the true SATT of the 231 measurement datasets" — Ludovico started the script; `score.py`/`analysis.py` computed; 26/11 — found (the results, e.g. A1 at 79.7%) — not stated
- V45 — TRUTH (OWN-DATA second) — "the plant coverage… next to the measured coverage" — control session, 26/11 — clean/descriptive — no ("not evidence that a gate predicts")
- V46 — TRUTH — "RMSE by level of each generator parameter" — control session, 26/11 — found (descriptive) — not stated

### 1.8
- V47 — RECOMPUTE (it also joins the truth) — "starts from each arm's `answers/satt.csv` and from `truth/datasets.csv`… does not import `score.py`" — control session, 30/11 — clean — yes ("The check can fail… it exits 1", 4 of 4)
- V48 — PROCESS (repeatability) — "`generate.R` run again from `seeds.json` in an empty folder" — control session, 30/11 — found (R 4.4.0 gives other data, E49) — yes (shown by the R 4.4.0 difference)
- V49 — PROCESS (repeatability) — "each arm's frozen measurement code run again… outside the arm" — control session, 30/11 — clean in the end; found in the first attempt (E50) — not stated (it notes a first attempt that could not fail)
- V50 — TRUTH — "the plan's bootstrap… applied to one arm at a time" (coverage against the truth) — control session, 30/11 — clean/descriptive — not stated (tested 5 of 5)
- V51 — INDEPENDENT-IMPL (second readers on the documents) — "two reviewers that saw only the four documents and the rubric" — "30/11" (no runner named in the column) — found (58 gaps, 12 true only in part) — not stated

### Totals (52 V rows)

| Class | Rows | Ids |
|---|---|---|
| PROCESS | 28 | |
| INDEPENDENT-IMPL | 11 | V2, V23, V26, V27, V29, V30, V31, V33, V39, V40, V51 |
| RECOMPUTE | 8 | V1, V6, V22, V37, V41, V42, V47, V52 |
| TRUTH | 4 | V44, V45, V46, V50 |
| OWN-DATA | 1 | V28 |

- Found: 15 rows (V9, V17, V22, V25, V28, V29, V30, V31, V37, V39, V44, V46, V48, V49 first attempt, V51). V10, V11 and V14 were clean only after an earlier failure.
- Can-fail stated as "yes" (explicit or shown): V5, V9, V10, V11, V14, V17, V18, V28, V47, V48.
- Can-fail explicitly "no": V2, V23, V45.

## Skipped or not classified
- TR1–TR4 (2.5) were not classified because you did not ask for them. Their word counts: TR1 137, TR2 97, TR3 58, TR4 74.
- The prose in 2.4 and the paragraphs under 1.4 and 1.6 are sized above but not classified.
- No row was left unclassified. Borderline calls are marked "borderline" or "uncertain" with their second class.
`````
