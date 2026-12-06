# Source check of the five changes of clarity (5/12, late evening)

- **When:** 2026-12-05 21:25 to 2026-12-05 21:26 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 20 Bash.
- **Asked to check:** every passage changed in `README.md`, `report/analysis.md` and `report/error_analysis.md` by the five changes of clarity Ludovico chose late on 5/12 from the second round of the final review (its proposals 8, 3, 6, 7 and 1): the table "How the work ran", the sentence on C-all's standing rule and on the three reference arms, the note on how the tests run, the cluster bootstrap, a pointer reworded, and a key of the ids in the error analysis. Working tree, before the commit.
- **What it found:** every row of the table holds against `provenance/FREEZE.md`, the design documents, `notes.md` and the error analysis, but "its build never runs" for B-try1 is stronger than the source (the agent implemented the spec itself; the harness's build and audit steps never ran, E17). The sentence on the tests was wrong: `test_codex_step.py` and `test_make_arm.py` are pytest modules, which run nothing when launched as scripts, so neither "pytest cannot collect them" nor "all twelve" held. Everything else holds; 2,996 words.
- **What was done with it:** the control session ran the two pytest modules with pytest in a fresh clone of the build of 21:28 (12 passed; receipt `tests-pytest-modules` of 5/12) and rewrote the two sentences with the reader's facts: the B-try1 row now says the harness's build and audit steps never ran (E17), as the analysis does; the note on the tests names the ten scripts and the two pytest modules. **Not checked again by a reader:** those two corrections.
- **Changed from the proposal before this reading:** the proposal said the twelve scripts each print their count; the receipt `tests-as-scripts` showed two printing nothing. In the analysis the shorter form of the change on the bootstrap was applied ("a cluster bootstrap"), keeping "A (its three runs pooled)", a correction checked by a reader on 5/12 that the longer form would have removed to stay within 3,000 words.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `f1c079bb242660c9…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only checker with a clean context. Do not edit, create or delete any file; do not run git commands that change anything. Report in English.

Repository: /Users/monacelli/Documents/acic-eval. Three files have uncommitted changes: README.md, report/analysis.md, report/error_analysis.md. See them with `git diff --word-diff -- README.md report/analysis.md report/error_analysis.md`. Some sources (arms/, harness/) exist only in the built copy at /Users/monacelli/acic-harness-eval-final (built before these changes; use it for sources, not for the changed text).

For EVERY changed passage, check each statement against the sources and give a verdict: HOLDS / STRONGER THAN SOURCE / WRONG / NO SOURCE, with the file and line of the source. Do not propose new wording unless a statement is wrong.

In particular:
1. README, the new table "How the work ran": check every row and date. Sources: provenance/FREEZE.md (freeze and seal times), predictions/ (P1–P8, P9–P12), analysis_plan/, docs/design/design-spec.md and docs/design/design-spec-amendment-2026-11-25.md (approval dates), report/analysis.md (sections 2 and the arms table near line 103–114, "How this document was written"), report/error_analysis.md (E45, V41, V47, V51, and the chronology section near the end), README.md's own "Who did what", notes.md. Specific points: was the design spec approved on 16/11? Did B-try1's build "never run", and was Ludovico's interview and approval of the spec in B-try1 on 17/11? Did B's check fail once and pass after a fix, and was B frozen on 18/11? Was C built from B's frozen spec and frozen on 19/11, with P9–P12 sealed after it the same day? Were the reference arms run and frozen on 24/11 and the plan sealed 24/11? Was the amendment approved 25/11? Scores opened 26/11? Blind review V51 and the recomputations V41 and V47 on 30/11? Reflection written by Ludovico 3/12?
2. README, the sentence on C-all's standing rule and the three reference arms (R-BART with the propensity score as a covariate, R-BART-plain without it, R-OLS linear regression; "the table below shows R-BART, on which P5 is decided"). Sources: predictions/ludovico_Call.md, report/analysis.md around line 107, results/arm_summary.csv, analysis_plan/. Does the README's next table actually show only R-BART among the R arms? Is P5 decided on R-BART?
3. report/analysis.md: "Three reference arms, **R**, use no agent: BART with and without the propensity score, and linear regression, run by script on the same data." and "a cluster bootstrap that resamples the 77 settings whole". Sources: score.py, analysis_plan/, docs/design/design-spec.md.
4. report/error_analysis.md, the sentence "Other ids: P1–P12 are the sealed predictions (`predictions/`; their verdicts in `report/analysis.md`, section 3); T numbers are sections of `notes.md`; R numbers, in the column of what was done, are the remedies of `logs/remedy-log.md`." Check that analysis.md's section 3 holds the verdicts table; that the T numbers used in error_analysis.md are sections of notes.md; that the bare R numbers (R1, R5, R7 ...) in error_analysis.md are headings of logs/remedy-log.md and are not confusable with something else.
5. README, the sentence on tests: "The tests of the evaluator's code are scripts, not pytest modules: ... runs all twelve; each exits with 0 when it passes, and ten of them print their count of passed checks. `pytest` cannot collect them." Count the test_*.py files at the repository root; read the end of each to see whether it prints a count; read logs/verifiche/20261205-222346-371716-tests-as-scripts-22825/log.txt. Do NOT run pytest or the tests.
6. Run `python3 test_report_verified.py` and report the word count for analysis.md (FAILs about sha256 rows are expected and not your concern).

End with: what holds, what does not, what you did not check.
`````

## Report

`````text
I checked every changed passage and found one wrong statement (the tests sentence, item 5) and one that is stronger than its source (B-try1's "build never runs", item 1). Everything else holds. Two things were not checked, or not checked as requested; they are at the end. I changed nothing and ran no git command that writes.

The README says `provenance/FREEZE.md` is in the repo, but it is not in the working tree. It exists only in the built copy, `/Users/monacelli/acic-harness-eval-final/provenance/FREEZE.md`, and I used that copy. Is it meant to appear in the working repo at build time? If so, this is fine.

**1. README table "How the work ran" (README.md lines ~64-77)**

- **16/11 row: HOLDS.**
  - The spec header (`docs/design/design-spec.md` lines 9-12) says "Date 16/11/2026", summary confirmed by Ludovico, then reviewed blind by Astra.
  - The amendment calls it "the approved spec of 16/11/2026" (amendment line 12).
  - P1-P8 and the forecasts were sealed at 2026-11-16T17:29 (commit `fb4dc4f`, FREEZE.md "Seals").
  - A1, A2 and A3 were frozen on 16/11 at 21:01, 21:08 and 21:53, so after the seal.
- **17/11 row (B-try1): HOLDS on the dates, but "its build never runs" is STRONGER THAN THE SOURCE.**
  - `notes.md` lines 113-120 give the interview as 15 answers and the spec approved with "ok" at 17:05 on 17/11.
  - The same lines say the agent then implemented the spec itself and produced 231 answers (`046bd58`). Only `/wf-build` and `/wf-audit` never ran. `error_analysis.md` E17 (line 311) says the same.
  - `analysis.md` line 104 words it correctly ("build and audit steps never ran"). The README's "its build never runs" can be read as "nothing was built".
  - B-try1 is archived and never scored (FREEZE.md; `analysis.md` line 104).
- **17-18/11 row (B): HOLDS.**
  - The check failed once. `notes.md` line ~137: the pre-registered gate stopped in one cell (0.896 < 0.90). `arms/B/logs/interventions.md` has the row at 17/11 23:27 where Ludovico chose fix 1. `analysis.md` line ~118 repeats it.
  - After the fix the pooled gate passed and the 231 answers were written. The audit ran on 18/11. B was frozen on 2026-11-18T08:37 (`b-freeze`, FREEZE.md).
- **19/11 row: HOLDS.**
  - C was built from B's frozen spec. `design-spec.md` line 151 says "C restarts from B's frozen spec"; `notes.md` line ~168 says `b-freeze` plus B's spec.
  - C was frozen on 2026-11-19T21:49.
  - P9-P12 (`predictions/ludovico_Call.md`) were sealed at 2026-11-19T22:20, after the freeze and the same day.
  - "Codex's reviews and re-implementation" matches `analysis.md` line 109.
- **19-22/11 row: HOLDS.** C-all was frozen at 2026-11-22T07:36; `analysis.md` line 110 says "decided on 19/11 ... 19-22/11".
- **24/11 row: HOLDS.**
  - The plan was sealed at 2026-11-24T14:49 (`1d56e67`).
  - The reference arms were frozen with tag `r-freeze` at 2026-11-24T16:47.
  - The row lists the plan first and the reference arms second, which is also the true order.
  - `analysis.md` line 107 says "run and frozen on 24/11".
- **25/11 row: HOLDS.** The amendment says "Approved by Ludovico on 25/11/2026" (amendment lines 8-9).
- **26/11 row: HOLDS.** FREEZE.md says the scores were opened at 2026-11-26T09:02:43. E45 (`error_analysis.md` line 347) says "three days before the date written in the sealed plan" (29/11).
- **30/11 row: HOLDS.**
  - V51 (line 245) is dated 30/11. Its prompt was fixed on 25/11, before any score, which the row does not contradict.
  - V41 (line 214) and V47 (line 216) are dated 30/11.
- **3-5/12 row: HOLDS.** README lines ~270-274: the Reflection was written on 3/12 and revised on 5/12. The row's "3-5/12 ... final build" matches the build dated 5/12.

**2. README sentence on C-all's standing rule and the three R arms: HOLDS**

- The standing rule is "on a failed gate, the agent's recommended fix", from `predictions/ludovico_Call.md` line 11.
- R-BART is "BART with the propensity score", R-BART-plain is "BART without it", and R-OLS is linear regression (`analysis.md` line 107; `results/arm_summary.csv` has all three).
- The table after it in the README (lines ~92-100) lists only R-BART among the R arms, so "the table below shows R-BART" is accurate.
- P5 is decided on R-BART only. `analysis_plan/analysis_plan.md` line 82 says "R-BART-plain never decides it" and line 119 says "R-BART (decides P5)". The verdict at `analysis.md` line 245 uses R-BART.

**3. `analysis.md` edits: HOLD**

- "Three reference arms ... BART with and without the propensity score, and linear regression, run by script on the same data" is backed by `results/arm_summary.csv`, `run_R.R` (it reads `agent_data/measure`) and `analysis_plan.md` line 119.
- "Cluster bootstrap that resamples the 77 settings whole" is backed by `analysis_plan.md` line 44 ("the 77 settings are resampled whole with replacement, 10,000 replicates"). `design-spec.md` line 116 says "cluster bootstrap by scenario" and `score.py` line 12 says "clustered by setting".
- The line-10 rewording points to the last paragraph, "How this document was written" (line 299). That paragraph does say what was written before and after the scores (sections 1-2 before; 3-4 after 26/11).

**4. `error_analysis.md` "Other ids" sentence: HOLDS**

- `analysis.md` section 3 ("## 3. Results", line 146) holds the verdicts table at lines ~238-250, with P1 to P12 verdicts (P5 at line 245).
- The only T numbers used in `error_analysis.md` are T7 and T10. They are headings in `notes.md` ("## T7" at line 64, "## T10" at lines 93 and 111).
- The bare R numbers used are R1, R2, R4, R5, R6, R7, R8 and R9. All are headings of `logs/remedy-log.md`. In `error_analysis.md` they appear in the "what was done" column (lines 313-345) as "R1: the arm maker...", "R7: runs are started under..." and so on. They are not confusable with R-BART, because the arms are always written with a hyphen.
- The `remedy-log.md` in the working repo is Italian. The English one is `logs/remedy-log.en.md`, and the built repo's `logs/remedy-log.md` is English. The sentence is correct for the delivered repo.

**5. Tests sentence: WRONG in two places**

- **The count of twelve holds.** There are 12 `test_*.py` files at the repo root, and the receipt log (`logs/verifiche/20261205-222346-371716-tests-as-scripts-22825/log.txt`) says "scripts: 12, failed: 0".
- **Counts printed: "ten" is not exact.**
  - Nine print a passed count: `test_analysis` (80 of 80), `test_p7_search` (10 of 10), `test_posthoc_intervals` (5 of 5), `test_prereg_check` (23 of 23), `test_provenance` (17 of 17), `test_recompute_from_answers` (4 of 4), `test_rehearse_t13` (5 of 5), `test_report_tables` ("2 of 2 test groups") and `test_score` (20/20).
  - `test_report_verified` prints "4 report file(s) recorded; 0 problem(s)", which counts files, not passed checks.
  - So "ten print their count of passed checks" is a loose count: nine genuine, one different.
- **"pytest cannot collect them" is WRONG for two files, and "each exits with 0 when it passes" is vacuous for them.**
  - `test_codex_step.py` and `test_make_arm.py` are ordinary pytest modules. They have 9 and 3 module-level `def test_...` functions, no `__main__` guard and no runner, and the make_arm tests use the `tmp_path` fixture. Their docstrings say "Run: python3 -m pytest -q ...".
  - Run as scripts they execute nothing and exit 0 with empty output. The receipt log shows exactly that ("exit 0:" with no text).
  - So the loop proves only that these two files import, not that their 12 tests pass.
- `test_provenance`, `test_rehearse_t13` and `test_report_tables` also define module-level `def test_` functions, so pytest might collect them too. I did not verify that.

**6. `python3 test_report_verified.py`**

It reported **analysis.md: 2996 words (limit 3000)**, with `reflection.md` at 500 (limit 500). It also printed three FAIL lines, for analysis.md, error_analysis.md and README, saying each "changed since its row was written". These are the expected hash mismatches, and the script ended with "4 report file(s) recorded; 3 problem(s)".

**Summary**

- **Holds:** every date in the table; the README's C-all, R-arms and P5 sentence; the `analysis.md` edits on the three R arms, the cluster bootstrap and the pointer to the last paragraph; the "Other ids" sentence; the count of twelve test files; the 2996-word count.
- **Does not hold or is stronger than its source:**
  - "its build never runs" for B-try1. Only the harness's `/wf-build` and `/wf-audit` never ran; the agent built and answered itself.
  - "`pytest` cannot collect them" and the all-twelve-exit-0 claim, which are false or empty for `test_codex_step.py` and `test_make_arm.py`.
  - "ten of them print their count of passed checks", which is nine plus one that prints a file count.
- **Not checked:**
  - Whether pytest collects the other `def test_` modules.
  - The truth of `design-spec.md` line 151 beyond its wording.
  - Interview times beyond the 17:05 approval.
  - The `analysis.md` word count after the sha256 rows are corrected.
  - V51's claim about the 25/11 prompt.
  - GitHub's third-party timestamps; I took local commit dates from FREEZE.md.
`````
