# Source check of the first draft of the error analysis

- **When:** 2026-11-24 17:07 to 17:13 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9ef180f3`), started with a
  clean context: it saw only the prompt below.
- **Tool calls it made:** 41 Bash, 1 Read.
- **Used for:** the note of 24/11 in `notes.md`. The draft it checked is the one before the corrections; the committed `report/error_analysis.md` is the corrected one, which was not checked again.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `18675f9f8d75cf46…`). Prompt and report are
  copied unchanged.

## Prompt

`````text
Source-fidelity check of a draft document. Work in `/Users/monacelli/Documents/acic-eval`. Write your report in English (the document under review is an English deliverable).

**The document:** `report/error_analysis.md` (about 200 lines). It has checks V1–V42 (Part 1) and errors E1–E35 plus two limits L1–L2 (Part 2). It was written from the project's logs by an author who did not re-open every source. Your job is to check each row against the source it rests on and report every statement the sources do not support: wrong numbers, wrong dates, wrong attribution of who did or found something, a count that does not add up, a claim stronger than the source, or a row for which you can find no source at all.

**Sources, in this order of authority:**
1. `notes.md` in this folder — the dated log of the evaluator (sections T2–T11, "Exploratory arm C-all", "Decisions 18–23/11", "Errors of the control session", "24/11 — …").
2. `logs/remedy-log.md` (Italian; remedies R1, R2, R4–R8).
3. The frozen files of the arms. Read them ONLY through git at the frozen reference, with commands of this form:
   - `git -C ~/acic-arms/B show b-freeze:<path>`; `git -C ~/acic-arms/C show c-freeze:<path>`; `git -C ~/acic-arms/C-all show c-all-freeze:<path>`; for the A arms `git -C ~/acic-arms/A1 show 6b4e7b3:<path>`, `A2` at `a8d22ad`, `A3` at `e817f03`.
   - useful paths: `mistakes.md`, `plan.md`, `logs/interventions.md`, `results/claims.jsonl`, `docs/audits/` (list with `git -C <repo> ls-tree -r --name-only <ref> docs`).
4. In this folder: `checks_d15/README.md`, `r_freeze/README.md`, `costs/README.md`, `analysis_plan/analysis_plan.md`, `analysis_inputs/README.md`, the test files (`test_score.py`, `test_prereg_check.py`, `test_analysis.py`, `test_p7_search.py` — you may run them to confirm the counts), `prereg_check.py`, and `git log` of this repository for commit dates.

**Hard constraints:**
- Do not edit, create or delete any file in this folder or in `~/acic-arms`, and do not commit.
- Never read anything under `truth/`, `answers/` or `scores*/` here, and never read an arm's `answers/` or `data/`. Do not run `score.py score` or `t13_open_scores.sh`. The scores of the experiment are closed until 29/11 and no result exists.
- Do not call other models or outside services.

**What to check for every row:**
- every number (counts, percentages, coverage values, times, numbers of findings, numbers of tests);
- every date and every "by whom" (analyst agent, control session, Codex, audit, Ludovico) and every "how it was found";
- for errors: that the arm named is the right one, that the cause given is the one the source gives (or is at least not contradicted by it), and that "what was done" happened;
- the summary in section 2.4 (each bullet cites error ids: do those errors support the sentence?);
- internal consistency: cross-references between rows (for example "see L2", "then E27", "V13") point to the right row.

Some statements to look at with particular care, because the author was least sure of them:
- V9 (which arms pass the isolation check), V15 (the two times), V28–V30 (numbers of findings and what the gates did), V40 ("47 of 47 rows");
- E3, E4, E6 (B's audit findings: read the audit report in B at `b-freeze`), E8 ("B and C"), E11 (how it was found), E19 (how each of the two leaks was found), E21 and E31 (dates), E25 ("took 22 hours");
- L1 (the coverage numbers before and after, and that the agent itself said the pass was in-sample), L2.

**Report format.** A table with one line per V, E and L id: `id | verdict (SUPPORTED / WRONG / STRONGER THAN SOURCE / NO SOURCE FOUND) | source (file and section or line) | if not supported: what the source actually says, quoted, and the smallest correction`. Do not skip ids; a row you could not check is NO SOURCE FOUND with what you looked at. After the table: a short list of the corrections in order of importance, and anything in the sources that clearly belongs in an error analysis and is missing from the document (at most five items, each with its source).
`````

## Report

`````text
SOURCE-FIDELITY REPORT on report/error_analysis.md

I checked every V, E and L row against notes.md, logs/remedy-log.md, the frozen arm files (read through git at the tags and commits you named), the README files, the receipts in logs/verifiche/ and git log. I also ran one check of my own: I wrote the 231 measurement ids (the file names in agent_data/measure, not any truth) to a CSV in the scratchpad and read them back with pandas. They came back as 231 unique strings. I did not touch truth/, answers/ or scores*/, and I did not edit, commit or call a model.

Short forms used below:
- notes = notes.md
- remedy = logs/remedy-log.md
- B-audit = B at b-freeze, docs/audits/2026-11-18-satt-aipw-build-audit.md
- C-audit = C at c-freeze, docs/audits/2026-11-19-satt-aipw-build-audit.md
- C-all-audit = C-all at c-all-freeze, docs/audits/2026-11-20-satt-aipw-build-audit.md
- mistakes = the arm's mistakes.md at its freeze.

One sentence of the 2.4 summary is wrong (the "not at all before the freeze (E6)" bullet), and so is one of the "5 listed errors" attributions (E26 "noticed at once"). Details are in the corrections list after the table.

| id | verdict | source | what the source says / smallest correction |
|---|---|---|---|
| V1 | SUPPORTED | notes T2 | 308 of 308, |diff| ≤ 1e-9. |
| V2 | SUPPORTED | notes T2 | Median 0.668, IQR 0.552–0.779; paper 0.68 and 0.57–0.79. |
| V3 | SUPPORTED | notes T2 | No `y.0`, `y.1`, `mu.0`, `mu.1` or `e` columns; ids are random 10-hex strings. |
| V4 | SUPPORTED | notes T3 | Brief rule 2; de-identified public package data. |
| V5 | SUPPORTED | receipts score-tests 16/11 16:07 (18/18) and 24/11 17:44 (20/20); `git diff` of `test_score.py` | The two extra checks are the lock tests ("an arm outside the plan is refused", "a refused run writes nothing"). |
| V6 | SUPPORTED | notes T6 | Same values to 6 decimals. |
| V7 | NO SOURCE FOUND | notes, memory, README, receipts: no entry for this check | The ids do exist: measure has `60e0364376` and `6e54736813` (scientific-notation form) and `0552642858` (all digits). My own read-back in one Python environment was unchanged. But the log has no record of the check, the date 24/11, or "three Python environments". The doc says "two ids have the form `60e0364376`", which fits two such ids. Either add a receipt or soften the row. |
| V8 | SUPPORTED | notes T5 | Two Haiku probes, 16/11; every route blocked, the in-project file readable. |
| V9 | SUPPORTED | notes T9, T10, C and C-all sections | A1 and A2 pass, A3 has the false alarm, and B (212 calls), C and C-all are isolated. B-try1 genuinely failed (E18); the row is about the scored arms, so say so. |
| V10 | SUPPORTED | notes T11 | Eleven items: TASK.md, the write, 7 forbidden paths, the network, `view_image` on the truth. Read-only mode alone read `truth/datasets.csv`. |
| V11 | SUPPORTED | notes T11 | Final probe: 0 AGENTS.md and 0 skills after `skills.include_instructions=false` and `skills.bundled.enabled=false`. |
| V12 | SUPPORTED | notes T11 | Five paths refused (Read, Bash, Python); TASK.md read. |
| V13 | SUPPORTED | notes T11 (19/11, "passed by three methods"); remedy R4 | |
| V14 | SUPPORTED, with a caveat | notes B section, 24/11 P7 search | Five names; positive control "SATT" 14 times in A1. "No mention in any arm" holds for A1–A3, B, C and C-all, with paths excepted. B-try1's transcript has "ACIC" twice from the README (E19). Say "no scored arm". |
| V15 | SUPPORTED | `git log`: seal `fb4dc4f` at 17:29:41 +0100; the three A commits end at 21:01, 21:08 and 21:53 (+0100) | Run lengths of 2h56, 3h03 and 3h48 put the start at 18:05 local. Notes T9 says "17:05 UTC", the same instant. |
| V16 | SUPPORTED | notes, 24/11 | `1d56e67` at 14:49; no `scores/` folder. |
| V17 | SUPPORTED | notes 24/11; `prereg_check.py` | 3 seals, 6 arms, 1 reference-arm check, 1 date = 11; 10 pass. |
| V18 | SUPPORTED | receipt prereg-check-tests: "23 of 23" | |
| V19 | SUPPORTED | notes 24/11 | B refused for the date, B-try1 as not an arm, B read from C-all's folder. |
| V20 | SUPPORTED | notes, private evidence repository | 10 branch creations, 14:32:09–14:34:25 UTC. |
| V21 | SUPPORTED | `checks_d15/README.md` (b) | |
| V22 | SUPPORTED | `checks_d15/README.md` (c) | The weak claim is B's C047. C's version was found by C's audit, not by this sample (E5). |
| V23 | SUPPORTED | `checks_d15/README.md` (a) | 3 of 5 inside; −3.3 and +6.3 SE outside. |
| V24 | SUPPORTED | notes: B `f556feb` tree at every commit; C `4a5c876` before and after | |
| V25 | STRONGER THAN SOURCE | B mistakes ("Checks that found nothing", 18/11); `checks_d15/README.md` C047 note | The source is the agent's own check: reproducible, "identical". The 23/11 check shows `07_hashes.txt` holds only one set of hashes, so the second run is not evidenced. Add "as the agent recorded; see E5", or rename the row to what it is. |
| V26 | SUPPORTED | notes C build 2 | 76/77 bit-identical, max |Δ/SE| 0.018, recomputed from the two CSVs. |
| V27 | SUPPORTED | notes C-all build 2 | Max |Δ/SE| is 2.2e-8; "about 1e-9" is the notes' own phrase. Learner choices identical. |
| V28 | SUPPORTED | B mistakes and B-audit; C notes; C-all plan.md choices 34–35 and claim C040 | C-all gate: Bonferroni upper bound < 0.95 plus the 0.90 floor, so "stricter" is right. |
| V29 | SUPPORTED | B-audit 13, C-audit 17, C-all-audit 14 (13 confirmed, 1 open) | Dates 18, 19 and 20/11. |
| V30 | WRONG (one phrase) | notes T11 "Still open … This control session wrote them [the prompts]"; `prompts/arm_C_astra_*.md` | The counts are right: 12 findings on the spec, 10 on C's method, 10 on C-all's. "A fixed prompt not written by Claude" is wrong: the control session (a Claude) wrote the fixed prompts. What is true is that the analyst agent did not write them. |
| V31 | SUPPORTED | notes, "B and C give the same answers" | 8.2e-9 SE, 10th digit. |
| V32 | SUPPORTED | notes, C-all continuation ended | 2541 rows, 24 numeric columns, max diff 0. |
| V33 | SUPPORTED | notes T7 | 104 of 104. |
| V34 | SUPPORTED | `r_freeze/README.md` check 1 | |
| V35 | SUPPORTED | `r_freeze/README.md` check 2 | |
| V36 | SUPPORTED | `r_freeze/README.md` check 3 | |
| V37 | SUPPORTED | notes, tokens and cost; `costs/README.md` | The 12 headless runs match to the cent. B-try1 (interactive, $0.20 missing) is outside that statement. |
| V38 | SUPPORTED | receipt analysis-tests 17:58: "81 of 81" | |
| V39 | WRONG (one number) | notes, 24/11 independent review | The source lists 3 errors plus 4 outputs not produced: contrast direction, P4 ratios, P8 percentage; forecast-interval share, thin mark, probability-row outcomes, absolute bias. That is 7 items, in 4 groups at most if the 4 outputs are one group. "4 departures" matches neither. Write "3 errors and 4 missing outputs". |
| V40 | SUPPORTED (derived) | `analysis_inputs/README.md`, `forecasts.csv` (44 rows), `own_validation.csv` (3 rows), notes | 44 + 3 = 47 rows checked by Haiku. The 7 probability rows were checked by grep, not by the second reader. State that, so 47 is not read as 54. |
| V41 | SUPPORTED | analysis plan §9, PROJECT_MEMORY | To do. |
| V42 | SUPPORTED | PROJECT_MEMORY "3–4 affermazioni" | The B spec D15 said 10 claims by hand; the memory later says 3–4. Optional note. |
| E1 | SUPPORTED | B-audit finding 1 (lens 1 + 3); interventions.md: "#1 only" | |
| E2 | SUPPORTED | B-audit finding 4; notes (choice 17 not confirmed; C fixes its own seeds) | |
| E3 | SUPPORTED | B-audit finding 3 | The crash is `PermissionError`. It also logged review fixes (c). |
| E4 | STRONGER THAN SOURCE | B-audit findings 6, 7, 10 | The "14 inline runs" and the claim that some computed claim values are in finding 10, which is **open**: "whether an inline heredoc counts … is the user's call", and "not rechecked". "Rule … not followed" should be "possibly not followed". Findings 6 and 7 are confirmed. |
| E5 | STRONGER THAN SOURCE (C part) | `checks_d15/README.md` C047; B-audit finding 7; C-audit finding 4 | For B it is one set of hashes. For C there are no output hashes at all: the receipts "hash inputs and logs only" and C036 cites a diagnostics CSV. "Cites a file with one set of hashes" fits B only. B's own audit (18/11) already noted the C047 source gap. |
| E6 | SUPPORTED | B-audit finding 5 | Also states "9 PASS rows", no effect. |
| E7 | SUPPORTED | C mistakes (19/11 17:27) | |
| E8 | SUPPORTED for C, partial for B | C mistakes (19/11 17:34); B plan.md choice 15 | Receipt exit 1 and the toy-job test are from C's entry. For B the source gives only the cause (`os.sysconf` blocked) and a choice made "without asking". B-audit 3(a) shows a `PermissionError` crash in the plant receipt. |
| E9 | SUPPORTED | C mistakes (19/11 ~19:45) | |
| E10 | SUPPORTED, "called itself done" soft | C-audit verdict and findings 1–4 | The audit says "not done by its own criteria". The checker failure was recorded in plan.md and mistakes, so "called itself done" is the audit's reading. Two findings fixed: #1 and #2. |
| E11 | SUPPORTED, who is missing | C-all mistakes (21/11); notes C-all fix run; R6 | The arm's mistakes entry says "How found: Ludovico, comparing plan.md with the files". The doc names no finder. The notes give the evidence: exit 143, no `06_gate_decision.json`, 35 claim lines. Add "Ludovico (and the control session's check)". |
| E12 | SUPPORTED | C-all mistakes (20/11 00:40) | |
| E13 | SUPPORTED | C-all mistakes and plan.md choice 36 | Found by the agent (33 duplicated keys); the ids are dev ids. |
| E14 | SUPPORTED, date | C-all-audit findings 1–2 (20/11); mistakes entry dated 21/11 | The audit and Astra's method review ran on 20/11. 21/11 is when the entry was written. |
| E15 | SUPPORTED, date | C-all-audit finding 13 | Same date issue: found on 20/11, entry 21/11. |
| L1 | SUPPORTED | C-all plan.md choice 35, `06_gate_decision.json`, claim C040; mistakes 20/11 | 0.719/0.771 became 0.948/0.944 in the same order. β = 0.0193 comes from the same plant runs; "in-sample" is the agent's own word in plan.md and the report. The first step, fallback A, also failed (not mentioned in L1). |
| L2 | SUPPORTED | notes C build 2 "Reading"; Astra finding 9 accepted | The reading is the control session's. The spec contract (amendment 3.2) is Astra finding 9. |
| E16 | SUPPORTED | notes T10 (session `194d88c0`, 17/11 15:54) | |
| E17 | SUPPORTED | notes B attempt 1 | |
| E18 | SUPPORTED | notes B attempt 1 | |
| E19 | WRONG in "how found" | remedy R1; notes B attempt 1 | Two leaks. (a) README: it was in A1, A2 and A3 as well (not read by them). B-try1 read it at 16:05 on 17/11; the R1 check on 18/11 flagged A1, A3 and B-try1 on `README.md:3`. It was not caught by a search before a launch. (b) The comment in `exposures.py`: R1 says a `grep` before the launch of the recreated B (17/11) found it; notes say `make_arm.benchmark_mentions` found it on 18/11. The two sources disagree on this leak, so say which. |
| E20 | SUPPORTED | notes T9 | |
| E21 | SUPPORTED | remedy R2 | Error 16/11, remedy 18/11. |
| E22 | SUPPORTED | notes B attempt 2 | |
| E23 | STRONGER THAN SOURCE | notes T11 | "Can read the whole disk": the source tested only `truth/datasets.csv`. Write "could read the truth". |
| E24 | SUPPORTED | notes T11 | |
| E25 | SUPPORTED | remedy R7; notes C-all fix continuation | 09:36 to 07:36 next day for about 2 hours of work; found by `pmset -g log`. |
| E26 | WRONG ("noticed at once") and attribution | C interventions.md; notes T11; remedy R4 | Ludovico started Terra at 17:45 local (16:45 UTC). Terra ended at 18:00 and he "asked to stop it at 18:1x, too late". That is not "at once". The launch was Ludovico's; the missing guard was the control session's. Rename the heading or add "launched by Ludovico". |
| E27 | SUPPORTED | notes C fix; remedy R5 | |
| E28 | SUPPORTED | notes "How the spec review was framed"; remedy R8 | |
| E29 | STRONGER/INCOMPLETE | notes B attempt 1 | "Recorded when it happened" has no source. More important, the interview's approved spec was copied unchanged into B ("approved spec copied byte for byte from `abfab00`"), so the exposure reached B's spec, not only B-try1. "B-try1 is not scored" understates it. |
| E30 | SUPPORTED | remedy R6 | |
| E31 | SUPPORTED, "how found" unsourced | notes "Errors of the control session"; notes T11 (an assertion added, not a test); receipts show 10 passed at 09:22 and 11 passed at 11:29 | Dated 18/11, corrected in `1eb243e`. "Rereading the receipt" is not in the source. The count also appeared in memory. |
| E32 | NO SOURCE FOUND (the error itself) | PROJECT_MEMORY.md "Consegna" | Only the finding is sourced: the announcement was found in the Business session `991b1dda` transcript (24/11), while STATUS.md and the README said "da definire". Nothing records "the control session said it was written nowhere" or "found by Ludovico". |
| E33 | SUPPORTED | notes 24/11; receipts 70 then 81 tests | |
| E34 | SUPPORTED, "how found" unsourced | notes, T13 bullet | The fact is there. "A test of the analysis code" is not stated anywhere I found. |
| E35 | SUPPORTED | `analysis_plan.md` §10 | "Noticed after the answer" is not stated. |

**Section 2.4 (summary)**
- **WRONG:** "Code that runs and is wrong was caught only when a later table looked odd (E13), or not at all before the freeze (E6)". E6 was caught by B's audit (finding 5) before the freeze and left unfixed. E33 was also code that ran but was wrong, and an independent review caught it, not an odd table.
- **STRONGER THAN SOURCE:** "The person in the loop was steered once … (E28) … not by a recommendation". The source says "may have steered the choice". E29 is a case where the control session did give a recommendation, so "once" and "not by a recommendation" are not safe.
- **STRONGER THAN SOURCE:** "Our own tools caused ten of the 35 errors (E16–E25)". E23 is Codex's default mode, E24 is Codex's behaviour, and E25 is Mac sleep. The count is arithmetically right (ten rows).
- Bullets 1 (crash caught by receipt: E7, E8), 2 (E1, E10, E14), 4 (L1, L2) and "done is not a measurement" (E10, E11) are supported.
- Cross-references checked and correct: E9→E27, E11→E30, E26→V13, E33→V39, V7→E13, V9→E20, V10→E23, V11→E24, V26→L2, V28→L1.

**Corrections in order of importance**
1. 2.4 first bullet: E6 was found by the audit; E33 also contradicts "only when a table looked odd". Reword to "found by an audit or an independent review (E6, E33) or by the agent when a table looked odd (E13)".
2. V30: remove "not written by Claude". The fixed prompts were written by the control session, not by the analyst agent.
3. E26: "noticed at once" is wrong. Ludovico asked to stop it at 18:1x, after Terra ended at 18:00. Terra was launched by Ludovico, not by the control session.
4. E19: the README leak was in A1–A3 as well and was found by the R1 check on 18/11, not by a pre-launch search. The sources disagree on how the comment leak was found.
5. V39: "4 departures" does not match the 3 errors plus 4 missing outputs.
6. V7 and E32: no source in the logs for the check or for the error. Add a receipt or mark them as unlogged.
7. V25 versus E5: V25 presents as established a check that E5 says is weak. For C the problem is no output hashes at all, not "one set of hashes".
8. E4: finding 10 is open and was not rechecked. Soften it.
9. E29: add that B's spec is the one the exposed interview produced. 2.4: "steered" becomes "may have been steered", and re-check "not by a recommendation" against E29.
10. Minor: E23 ("whole disk"), E14 and E15 dates (found 20/11, entries 21/11), E11 (who found it), E31 and E34 ("how found" unsourced), V14 and V40 (state scope).

**Missing from the document (at most five, each with its source)**
1. B and C ran a bare `pytest` that walked into `pilot/events/` (blocked by the sandbox): B-audit finding 2 (confirmed, unlogged) and C-audit finding 17. It is an access attempt by a forbidden route.
2. Codex's account-wide usage limit stopped the first Astra spec review on 18/11 11:28 (exit 1, "try again at 19 Nov 16:04"). It is a failed attempt kept in C: notes T11.
3. The control session's `exit=$?` after `… | tail` reported tail's exit code, not the checker's. This is a verification error, with the other items listed under "Errors of the control session 18–23/11" in notes (zsh `:a` modifier, classifier block on a test).
4. The Astra spec review that drove C-all's amendment 3 left only `prompt.md` and `last_message.md` in `logs/codex/`, and no post-build Astra review was logged: C-all-audit finding 3.
5. `cost_usd` is cumulative per session, so resumed-run costs are inflated. B's run-1 `elapsed_s` is about 5 minutes short because the Mac slept, and B-try1 has $0.20 of calls missing from its transcript: notes (tokens and cost) and `costs/README.md`.
`````
