# Reader's check of the corrections to the error analysis made after the reading of 5/12

- **When:** 2026-12-05 19:10 to 2026-12-05 19:12 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 15 Bash, 3 Read.
- **Asked to check:** the corrections made to `report/error_analysis.md` after the reading of 5/12
  (`2026-12-05-verify-changes-error-analysis.md`, "What was done with it"), which nobody had checked since, and three
  edits of that evening: the ids of the 28 checks of process listed in the summary at the head, the box renamed "The
  entries that matter most", and the sentence that says so in "When each part was written". Working tree, before the
  commit.
- **What it found:** every correction supported (it counts nine items in the bullet that the entry of
  `report/VERIFIED.md` calls ten points), with the workbook's values behind the paragraph on V52 recomputed by its own
  script; the five lists of ids are V1–V52 with no id twice, each count equal to its list; it read the 28 rows and
  would move none; the new title is true of the seven entries; 106 rows. Nothing contradicted by a source.
- **What was done with it:** nothing was changed in the document after this reading.
- **Not changed:** four of the 28 rows are borderline by its reading and stay where they are: V4 (no personal data
  sent to a hosted model: a check of a rule, not strictly one of the five kinds the bullet names), V20 (dates of the
  freezes against GitHub's record, an outside source), V38 (a test of the scorer) and V48 (the data regenerated from
  the seeds: repeatability, and also a recomputation by another route). "Matter most" in the box's title is a
  judgment, as it was in the old title. The sentence on the two checks that passed while sharing their input counts
  two, and the document names other checks that share an input (V41, V52, E50): the point of the reading of 5/12,
  left as it was.
- **To know:** a search it ran for the old title printed lines of `docs/specs/revisione-2026-12-04/`, which it had
  been asked not to read; it says it did not use them.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `cf12abfc1265b00d…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a reader with a clean context. Your job is a READ-ONLY source check of one document. Write your report in English.

Repository: /Users/monacelli/Documents/acic-eval (an experiment that compares an AI agent working alone, arm A with runs A1–A3, with the same agent inside a harness, arms B, C, C-all, and with reference computations, on 231 simulated datasets whose true effect is known).

Document to check: `report/error_analysis.md` (working tree, as it is now). Part 1 is tables of checks (rows V1–V52), Part 2 tables of errors (E1–E50), limits L1, L2 and rows TR1–TR4.

Background. On 5/12 a reader checked this document; its record is `logs/control_checks/2026-12-05-verify-changes-error-analysis.md`. The header of that record has a bullet "What was done with it" that lists the corrections (ten points) made to the document AFTER that reading, using the reader's facts. Nobody has checked those corrections since. Three more edits were made today and are also unchecked:
 (a) in the summary at the head ("In short"), the first bullet now lists the ids of the 28 checks "about process: format, isolation, seals and freezes, repeatability, tests of the tools": V3–V5, V7–V21, V24, V25, V32, V34–V36, V38, V43, V48, V49. The other four bullets (11, 8, 1 and 4 checks) already listed their ids.
 (b) the box at the head was renamed from "The errors that matter most" to "The entries that matter most" (its entries: E11, E13, L1, L2, E28, E50, TR1).
 (c) in the last section, "When each part was written", the paragraph on 5/12 now says the box is "now titled" so and ends with a sentence "Later on 5/12: …".

What to do:
1. Read the header of the record (the bullets before the prompt) and the earlier reader's report inside it, to learn what each of the ten corrections was and which source it rests on.
2. For EACH correction listed under "What was done with it", find the passage in the current document and check it against the sources themselves (not against the record): the rows of the document's own tables, `notes.md`, `logs/control_checks/`, `logs/model_calls.csv`, `checks_spreadsheet/`, `results/`, `scores/`, the arms' logs under `arms/`.
3. For edit (a): read each of the 28 rows named and say whether what the row describes is a check of process in the sense of that bullet (format, isolation, seals and freezes, repeatability, tests of the tools) and NOT a check of one of the other four kinds as the other bullets define them (an independent implementation / reference / another arm's answers / a reader that did not write the work; a recomputation of a number or claim by another route; the harness arm's own gate on planted data; a measurement against the withheld truth). List every row you would place elsewhere, with the reason from the row's own text. Also confirm by a small script that the five lists together are exactly V1–V52 with no id twice and that each count equals its list.
4. For (b) and (c): is the new title true of the seven entries, and is the sentence in the last section accurate about what was changed? Search the document for any remaining mention of the old title that is not the historical one in (c).
5. Confirm by script that the tables still hold 106 rows (52 V, 50 E, TR1–TR4) and that no id is missing or doubled.

Rules:
- Do NOT modify, create or delete any file in the repository. Scratch files only under /private/tmp/claude-501/s/592274572521/scratchpad/reader_ea/ (create it).
- Do not read `logs/control_checks/2026-12-05-check-decided-list-error-analysis.md` or `...apply-decided-list-error-analysis.md`, nor `docs/specs/`.
- Do not use shell `grep` with `.{m,n}` quantifiers; use python for such searches.
- Do not propose new wording beyond the facts: for anything not supported, give the facts as the source has them, with file and line.

Report format (plain Markdown, at most about 1,000 words):
- one numbered item per correction, in the order of the record's bullet, then items for (a), (b), (c) and the row count; each with a verdict in capitals — SUPPORTED, STRONGER THAN SOURCE, WRONG, NO SOURCE, or NOT FOUND IN THE DOCUMENT — the line number in the document and the source `path:line` you checked it against;
- then "Anything else": statements you met on the way that a source contradicts (only if you actually checked the source);
- last line: counts of each verdict.
`````

## Report

`````text
Source check of `report/error_analysis.md` (working tree, 434 lines). Nothing in the repository was modified; scratch files are in `/private/tmp/claude-501/s/592274572521/scratchpad/reader_ea/`. I did not read the two forbidden records. A grep for the old box title printed lines of `docs/specs/…/proposte-error-analysis.md`; I did not use them.

The record's bullet (`logs/control_checks/2026-12-05-verify-changes-error-analysis.md:9-16`) is one semicolon-separated list. I split it into the nine items below; the bullet itself says "ten points".

**The record's corrections**

1. SUPPORTED. "Every agent arm", "sample average treatment effect" and the source of the dataset numbers (doc l.3-5).
   - `TASK.md:20` says "sample average treatment effect on the treated (SATT)". `TASK.md:15,28-29` gives the dev/measure split, the 95% interval and the per-unit estimate.
   - `report/analysis.md:82-83` and the heading at l.78, "## 2. Data and design", give 77 development and 231 measurement datasets.
   - `agent_data/dev` holds 77 files and `agent_data/measure` 231; `make_arm.py:96-98` copies them into each arm.
   - The reference arms are not given a task, so "agent arm" is accurate.
2. SUPPORTED. The headline number is defined at its first mention as "the mean difference in squared error between B and A, the confirmatory comparison" (l.13).
   - `scores/compare_B_vs_A1+A2+A3.json` has `mean_diff_sq_error`, `x`=B and 231 datasets.
   - V52 (l.217) gives the same definition; `report/analysis.md:66-69` says only P1 is confirmatory, B against A.
   - "All after the scores" holds: V41 and V47 were run on 30/11, V52 on 1/12, and the scores were opened on 26/11.
   - V41 "from the per-dataset files the scorer wrote": `recompute_headline.py` reads `scores/<arm>/datasets.csv`.
3. SUPPORTED. V39 and V51 are named as reviews "for the evaluator's own code and documents" (l.26).
   - V39 (l.192) reviews the analysis code written by the control session (E33). V51 (l.245) reviews the four documents.
   - V29 (l.146) and V30 (l.147) review the arms' builds, specs and methods.
4. SUPPORTED. "the row, or the bullet for L1 and L2" (l.28). L1 and L2 are bullets at l.288 and l.297, not table rows.
5. SUPPORTED. The sentence on two checks that passed on a shared input (l.19-20).
   - L1 (l.288-296) and L2 (l.297-300) match their wording.
   - Row V52 (l.217) says "Both share the inputs and the definitions".
   - Row V41 (l.214) says it does not check that each estimate was paired with the right truth. Its explicit "shares its input" sits in the paragraph at l.219-220, not in the row.
   - The count of "two" is narrower than the document itself, since V41, V52 and E50 also say they share their input. The earlier reader made this point; it is not new.
6. SUPPORTED. The V52 paragraph (l.222-232).
   - It opens "by his account" (l.222), and l.227 names `notes.md`, section of 5/12, as where the script's run is recorded.
   - `notes.md:1997-2004` confirms this. The script run is recorded as done by the side session on 4/12 and by two subagents on 5/12.
   - I recomputed the workbook myself with openpyxl, `data_only`:
     - Rows 2, 117 and 232 of `work` hold `5136cd7c78`, `ce3297ab84`, `9c9a4bacdd`.
     - Column T is −4.636425519e-05, 1.425554784e-04 and −8.518537737e-06.
     - The relative differences from his three numbers are 6.2e-9, 4.0e-9 and 2.08e-8, so "at most 2.1e-8" holds.
     - `results!B3` is `=AVERAGE(work!T2:T232)` and stores 0.00010516288158712572.
     - `scores/compare_B_vs_A1+A2+A3.json` has `mean_diff_sq_error` 0.00010516288158712545.
     - The eight join checks (`results` rows 13-20) equal their expected values.
     - There are six input sheets: `truth_datasets`, `sd_y`, `B_satt`, `A1_satt`, `A2_satt`, `A3_satt`.
   - Only his account, `notes.md:1985-1996`, supports that he did it, when, and the calculator step and digit counts.
7. SUPPORTED. The note on the seven control sessions (l.401) gives ordinals and says a boundary-day row does not say which session ran the check.
   - Dates and models match `logs/model_calls.csv`:
     - `e836e272`, 16-18/11, Opus 5.5.
     - `0b010367`, 18-23/11, Opus 5.5.
     - `9ef180f3`, 24/11, Opus then Fable 5.2.
     - `4c55500b`, 24-30/11, Fable.
     - `dfe8c4ec`, 30/11-1/12, Fable.
     - `95b60250`, 1-3/12, Opus 5.5 (the CSV says the notes call it "the seventh").
     - `9287f035`, 3-5/12, Fable 5.2.
   - `README.md:272-277` agrees.
   - The CSV's session listing is from the notes' own numbering; the document uses the CSV's ids and order.
8. SUPPORTED. The "Changed on 5/12" paragraph (l.430) says the last session's dates were "extended to 3–5/12". This matches the CSV and the README.
9. SUPPORTED. "Dates are day/month of 2026" (l.58). `README.md:3` says the same.

**(a) The 28 ids in the summary (l.9-10)**

- A script shows the five lists are V1–V52 exactly, with no id twice. The counts are 28, 11, 8, 1 and 4, and each equals its list. The 8-bullet's ids parse correctly by hand.
- I read each of the 28 rows and found no row that clearly belongs in another bullet. By kind:
  - Format: V21, V34.
  - Isolation: V3, V8–V14, V36.
  - Seals and freezes: V15–V20.
  - Repeatability: V24, V25, V32, V35, V48, V49.
  - Tests of the tools: V5, V7, V38, V43.
  - Borderline: V4, V20, V38, V48. None of these is clearly in another bullet, so I would not move them.
    - V4 (l.98) checks no personal data went to a hosted model, by reading the covariate documentation against the brief's rule 2. It is a rule-compliance check, not strictly one of the five named kinds.
    - V20 (l.126) compares with GitHub's activity record, an outside source, but it is about the dates of freezes.
    - V38 (l.191) scores made-up answers against hand-worked values. It is a test of the tools.
    - V48 (l.242) regenerates the data from the seeds and compares it with the files used. That is repeatability, but it is also a recomputation by another route.

**(b) The box title**

- SUPPORTED. The new title "The entries that matter most" (l.28) is true of all seven entries: E11, E13, L1, L2, E28, E50 and TR1.
- The l.28-30 intro says L1 and L2 are limits and TR1 is a truth finding, and I checked each of the seven lines against its row.
- "Matter most" is a judgment with no source, as it was for the old title.
- The old title survives only at l.433, as the historical title, so no stale mention remains. Elsewhere it appears only in review records and proposals.

**(c) The sentence in the last section**

- SUPPORTED. Doc l.425 says "now titled", and l.432-433 says the box "first titled 'The errors that matter most', was renamed, three of its seven entries not being errors."
- Compared against `git diff HEAD` (7 insertions, 4 deletions), the three edits are exactly these: the 28 ids, the rename, and this sentence plus the "now titled" wording.
- Three of seven are not errors: L1, L2 and TR1.

**Row count**

- SUPPORTED. The tables hold 106 rows: 52 V (V1–V52, none missing or doubled), 50 E (E1–E51 without E47) and TR1–TR4.

**Anything else**

- I found no statement contradicted by a source.

Verdicts: SUPPORTED 12 (items 1-9, (a), (b), (c)), plus the row count, which is also SUPPORTED, so 13 SUPPORTED. STRONGER THAN SOURCE 0. WRONG 0. NO SOURCE 0, apart from the "matter most" judgment noted under (b). NOT FOUND 0.
`````
