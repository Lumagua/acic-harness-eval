# Reading of the pushed build as an AI grader, criterion Verification (5/12, night)

- **When:** 2026-12-05 22:27 to 2026-12-05 22:29 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 13 Bash.
- **Asked:** read-only reading of the pushed build (head 8103bb0) in a fresh clone; criterion Verification, with every Reproduce command and test run: grade 8.5 of 10, everything ran, nine pieces of evidence followed and all supported.
- **What was done with it:** the control session verified the proposals it kept on the sources; Ludovico chose five (A–E), applied late on 5/12 and checked by another reader; proposals that would add analysis after the scores, rewrite the Reflection or remove a limit were not taken.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `a39a743e5fb48fc9…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are an AI grading agent for a university course (20595 Business Analytics, Bocconi), grading a student's Individual AI Project repository. Read-only on the repository: do not edit files in it. Work in the clone at /private/tmp/claude-501/s/592274572521/scratchpad/clone_final5 (the submitted repository, commit 8103bb0). You may run the commands the README gives (they leave the clone unchanged; check `git status` after) and the test scripts.

Rubric (syllabus, Appendix B): Verification 20% — what you checked, how you checked it, and against what; evidence that the agent's output was tested rather than accepted; the method is what is marked, not whether errors happened to be found. (Other axes: Analysis 50%, Reflection 30%.)

Your criterion: VERIFICATION. Read README.md, report/error_analysis.md and report/VERIFIED.md. Run the three commands of "Reproduce the headline number" and the tests as the README says. Follow at least eight pieces of evidence the documents cite (receipts in logs/verifiche/, records in logs/control_checks/, result files) and say whether each supports its claim.

Report:
1. A grade out of 10, with the three main reasons for and against.
2. Up to six concrete changes that would most raise this grade, ranked by effect: file and line, current text quoted, exact replacement text in English, why a grader would score it higher. No change may overstate, remove a check or an error row, renumber ids, or claim something the files do not support.
3. Every command you ran and its outcome; anything that failed or did not match.
4. Anything wrong or inconsistent you found, with file:line.
Report in English, concise.
`````

## Report

`````text
VERIFICATION grade (repo 8103bb0): 8.5 / 10.

1. REASONS
For:
- The method is shown, not only asserted. The headline number is recomputed three ways (V41, V47, V52), and V47 and V52 start from the answers and the truth rather than from scorer output. V47 has negative controls that make it exit 1 (swapped answers, missing row, swapped truths). I ran the tests and they pass.
- Errors found by checks are logged with their cause. E50 is the check that "could not fail" (a 4-second re-run that fitted nothing). L1 and L2 say what a passing check does not show. V41 and V52 state that they share inputs with what they check. The "In short" classification (28/11/8/1/4 = 52) is consistent with the rows: I counted all 52 V rows, no id is missing and none is double-counted. The 50 E rows are consistent too.
- Everything I could run reproduces. Each cited receipt, record and result file I followed supports its claim (list in section 3).
Against:
- Several of the independent checks share an input with what they check, and the documents admit it. Terra and C agree through a common spec (L2). C-all's gate was tuned on the plants it is scored on (L1). V41, V47 and V52 all start from the same answer files. The true SATT was checked only against the generator (V1), and individual-effect scoring from a regenerated truth "has not been tried". A reader sees that the strongest headline checks are all recounts of arithmetic.
- Many checks were run by models on models' work (Sonnet readers, Codex Terra). The code of `recompute_from_answers.py` and `posthoc_intervals.py` had "no independent reader" (README table). V7, V49 and several others have "no receipt" or are kept only in `notes.md`. V49 covers A1–A3 on 3 datasets each and not C-all.
- Readability: Part 1 rows are very long cells, and the README is dense (Reproduce section line 131 is one very long sentence). A grader has to work to find the single strongest piece of evidence.

2. CHANGES, ranked. All are wording only and none changes a fact.
(a) README.md ~line 131, "What to look for: in the JSON that the first command prints, ..." (the end of that long paragraph). Replace the whole paragraph with this short table-style text:
"Expected output, checked on 6/12 in a fresh clone (exit 0 each, clone unchanged): (1) `mean_diff_sq_error` 0.000105163 with `ci95` [-0.0000637, 0.000245]; (2) five lines, each ending `OK`; (3) final line 'Every number agrees with what score.py stored, within 1e-09.' A wrong pairing of an answer with a truth makes (3) exit 1 (`python3 test_recompute_from_answers.py`)."
Why: a grader can verify in 30 seconds, and the negative control is stated at the point of use. Do NOT write "6/12" unless a receipt of that date exists. The latest receipt is `20261205-222910-...reproduce-clone-26893`, so use "5/12, receipt reproduce-clone, 22:29". I reproduced it identically today.
(b) report/error_analysis.md, "Where the agents' output was tested rather than accepted" (the paragraph at about line 22–28). Add one sentence at the end:
"What was found by these tests: E5 (a claim with weaker evidence than stated), E13, E50, and the 12 + 10 + 10 findings of Astra; what they did not find: any wrong headline number (V41, V47, V52 all agree to 1e-9)."
Why: it says what the method yielded. The rubric marks the method, but a one-line yield statement makes it explicit that the agent's output was tested and not accepted. Check that E5 is a real row before adding; I did not verify E5's text.
(c) report/error_analysis.md line 243 (V49). The row already ends with "Not run again: C-all ...". Append: "Receipt: none; the logs are `logs/reruns/2026-11-30/rerun_log.txt` ('RERUN IDENTICAL to the frozen answers (diff -r)', files: frozen 232, rerun 232) and `rerun_A_log.txt` (per-dataset 'satt row identical')."
Why: the claim then points to the exact file lines. I followed them and they support it.
(d) report/error_analysis.md line 216 (V47), end of the "Not covered" list. Add: "Neither V41 nor V47 nor V52 checks `truth/datasets.csv` against the per-unit truth beyond V1 (308 of 308 at generation); the regeneration of the truth is V48."
Why: it makes the shared-input limit explicit in the row a grader will read first. It is already true in the files (V1, V48 and README line 151).
(e) README.md line 144, add after "(12 tests)": "Run on 6/12 in a clone: all ten scripts exit 0 (80, 10, 5, 23, 17, 4, 5, 2 groups, 4 files/0 problems, 20 checks) and pytest gives 12 passed." Again use the date of an actual run, or say "reproduced by the grader". The only existing receipts are `tests-as-scripts` and `tests-pytest-modules` of 5/12 (22:26 and 22:28), so cite them instead.
Why: it states what the tests cover. Check which test script has which count first; I got these from my own run.
(f) report/error_analysis.md V7, V25, V42 and other "no receipt" rows: add a pointer to the file where the output is kept, where one exists (V7 and the other row cites only `notes.md`). Only add pointers you can open.
Why: it reduces the "self-reported" impression.

3. COMMANDS RUN
- `python3 score.py compare B A1 A2 A3 --out scores`: output printed, mean_diff_sq_error 0.00010516288158712545, ci95 [-6.374e-05, 2.448e-04], n_datasets 231. This matches README and `results/comparisons.csv`. (My PIPESTATUS display was empty because of zsh, so I did not capture exit codes directly. No error was printed. The receipt of 5/12 22:29 records exit 0 for all three.)
- `python3 recompute_headline.py`: five lines, each OK (differences ≤ 2.4e-17).
- `python3 recompute_from_answers.py`: ended with "Every number agrees with what score.py stored, within 1e-09." (largest 5.4e-19).
- Ten test scripts, each `python3 test_X.py`, all exit 0: analysis 80/80, p7_search 10/10, posthoc_intervals 5/5, prereg_check 23/23, provenance 17/17, recompute_from_answers 4/4, rehearse_t13 5/5, report_tables 2 groups, report_verified (4 files, 0 problems), score 20/20.
- `python3 -m pytest -q test_codex_step.py test_make_arm.py`: 12 passed.
- `python3 checks_spreadsheet/compare.py`: "ALL AGREE", rc 0 (my `echo $?` came after a pipe, so I trust the "ALL AGREE" line and the V52 reader record).
- `git status --short` after all runs: empty (clone unchanged).
- One command of mine was blocked by a local hook (an `echo ====` zsh quirk); I reran it without the echo.

Evidence followed (9) and result:
1. Receipt `recompute` (20261130-145736...): exists, command `python3 recompute_headline.py`, status complete. It lists input hashes. Supports V41.
2. Receipt `recompute-from-answers-tests` and the 4/4 tests: supports V47's claim that the check can fail.
3. Receipt `reproduce-clone` 5/12 22:29: exit 0; its log shows all three commands and "clone unchanged ... yes". Supports README line 131.
4. `results/posthoc_intervals.csv`: every coverage figure (79.7, 96.5, 95.7, 90.6 for A pooled, 98.3, 87.4, 84.4) matches the README table and V50. Supported.
5. `arms/C/results/terra_compare_summary.txt`: "76 of 77 ... bit for bit". Supports V26 and L2.
6. `checks_d15/claims_check.csv`: 20 claims (10 per arm), recomputed against claimed values, `agrees` True in the rows I read (head only; I did not read all 20). Supports V22 in part.
7. `logs/reruns/2026-11-30/rerun_log.txt`: "RERUN IDENTICAL to the frozen answers (diff -r)", 232 files each. `rerun_A_log.txt`: per-dataset "satt row identical, ITE file identical: True". Supports V49.
8. `logs/control_checks/2026-12-01-verify-v52.md`: a reader ran `compare.py` itself and listed what it found imprecise in the first wording of the V52 row (e.g. a tolerance that is relative). The fixes appear in the current row. Supports V52.
9. E50 row (line 350) and V49 row text agree with the logs (fit removal, 1–2 minutes per arm). Supports E50.
Also `checks_v42/` (sample.csv, worksheet.md, draw_sample.py) present. I did not open the worksheet values.

4. INCONSISTENCIES / WEAK POINTS
- No factual mismatch found between README, VERIFIED.md and the files I ran.
- README.md:131: the reproduce paragraph says the last run "before this build" was 5/12 on the preceding build; the final build itself (8103bb0) has a receipt only by an earlier build, and I cannot see a receipt on exactly this commit. This is weaker than "run on this commit" and the document does say so.
- error_analysis.md:~99 (V5) says 18 of 18 on 16/11 and 20 of 20 on 24/11; `test_score.py` gives 20 of 20 today. Consistent.
- error_analysis.md line 10: the process list "V3–V5, V7–V21 ..." is internally consistent with the 52 count (verified by script).
- V2 (about line 94) is honest that 0.779 is reproduced only over all 308 datasets and the IQR on the 231 is 0.552–0.763; a scale check with no stated rule of agreement. A grader may read this as a soft check.
- V49 and V7: "no receipt" (2 occurrences of that phrase in error_analysis.md); kept in `notes.md` only.
- I did not open `results/predictions_verdicts.csv` or the Reflection, and did not run the R regeneration (not runnable here).
`````
