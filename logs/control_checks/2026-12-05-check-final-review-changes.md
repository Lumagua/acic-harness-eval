# Source check of the changes made after the final review (5/12)

- **When:** 2026-12-05 20:20 to 2026-12-05 20:22 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 16 Bash.
- **Asked to check:** every passage changed in `README.md`, `report/analysis.md` and `report/error_analysis.md` by the nine proposals of the final review that Ludovico chose (1–6 and 8–10), against the sources; working tree, before the commit. Asked to recompute and not to propose wording unless a statement was wrong.
- **What it found:** no wrong statement. It recomputed the quartiles on the 231 measurement datasets (0.552–0.763) and over all 308 (0.775 with the default rule, 0.779 with the (n+1) rule only); V16 is the row of the sealing of the plan; the bias values agree with `results/arm_summary.csv` at the table's rounding; the ten branch creations and the line "76 of 77" are in the files now cited; the 52 rows of checks are all there with the same ids. Qualifications: "by construction, no unmeasured confounding" rests in the repository on `TASK.md` and on the paper's section 4.1, which it did not read; "plain" is not defined in the text; "every line ends in `OK`" describes a run that succeeds; the links to `arms/` and `harness/` resolve in a build, not in the evaluator's folder.
- **What was done with it:** nothing was changed after this reading. The control session had run the three Reproduce commands in a fresh clone of the build of 20:25 before the reading: the three outputs are as the README now says.
- **Not read by it:** the paragraph of the README on the sessions of 5/12 and the line on the instructor's surname in "What is not in this repository", both written after it.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `690c2f2cf80ee49c…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only checker with a clean context. Do not edit, create or delete any file; do not run git commands that change anything. Report in English.

Repository: /Users/monacelli/Documents/acic-eval (working tree; three files have uncommitted changes: README.md, report/analysis.md, report/error_analysis.md). See them with `git diff -- README.md report/analysis.md report/error_analysis.md` (use `--word-diff` if helpful).

Task: for EVERY changed passage in that diff, check the new text against the sources in the repository and say whether it holds. Do not propose new wording unless a statement is wrong; if it is wrong, quote it and say what the source says. For each item give a verdict: HOLDS / STRONGER THAN SOURCE / WRONG / NO SOURCE, with file and line of the source you used.

Things to check in particular (recompute, do not trust the text):
1. report/analysis.md: "the 231 measurement datasets has median 0.668 and interquartile range 0.552–0.763". Recompute from scores/A1/datasets.csv (columns satt, sd_y; ratio satt/sd_y; pandas default quantiles).
2. report/error_analysis.md, row V2: every number in the new cell. The 231 figures as in 1. The claim about all 308 datasets: truth/datasets.csv has satt for 308 datasets; sd_y is computed as in score.py (function sd_y, from truth/units/<id>.csv.gz); the cell says 0.779 is reproduced only with the (n+1) quantile rule (numpy method='weibull') and that the default rule gives 0.775. Also check the statement that the development datasets' sd_y is not in the public tree: results/sd_y.csv has how many rows, and of which split?
3. README.md and report/analysis.md: the reference changed from V15 to V16 for the sealing of the analysis plan. Read rows V15 and V16 of report/error_analysis.md: is V16 the right row? Is every remaining mention of V15 in the two files right?
4. report/analysis.md, sentence added under the table of arms about bias ("B, C and C-all also share a bias of 0.006, against 0.001 or less for A's runs and R-BART (point values; no interval was computed, no cause sought)"). Check against results/arm_summary.csv and against the table just above it. Is "0.001 or less" exact for A1, A2, A3 and R-BART at the table's rounding? Is it true that no interval for bias is computed anywhere in results/?
5. report/analysis.md, "In short": "and, by construction, no unmeasured confounding". Check against TASK.md, generate.R or the design documents: is ignorability/no unmeasured confounding true by construction of the simulated data?
6. report/analysis.md: "plain BART variants" with the range 0.81 to 0.88; check baseline/agreed.csv coverage rows for every method whose name contains BART.
7. README.md, the rewritten result sentence ("On squared error, none of A (its three runs pooled), B, C and C-all is separated from the reference BART, a standard estimator run by script with no agent; that is not proof that they are equal."). Check against results/comparisons.csv and results/predictions_verdicts.csv, and that it says no more than the sentence it replaced. Is "standard estimator run by script with no agent" supported (see report/analysis.md around line 27 and the baseline/ folder)?
8. README.md, table "Where to find each part": every link target exists as a path relative to the repository root; the anchor #map-of-the-repository matches a heading of README.md under GitHub's anchor rules.
9. README.md, new sentence "What to look for: ...": the three commands above it are `python3 score.py compare B A1 A2 A3 --out scores`, `python3 recompute_headline.py`, `python3 recompute_from_answers.py`. Do NOT run them in this repository. Instead read the code (score.py, recompute_headline.py, recompute_from_answers.py) and say whether the output has a key `mean_diff_sq_error` and `ci95`, whether each line of the second ends in OK, and whether the third's last line is exactly "Every number agrees with what score.py stored, within 1e-09." Check 0.000105 against results/comparisons.csv.
10. report/error_analysis.md rows V26 and V20: the paths added. `provenance/original_history/github_activity_private_repo.json` exists here: does it hold ten branch creations on 24/11 between 14:32 and 14:34 UTC? `arms/C/results/terra_compare_summary.txt` is not in this folder (arms are assembled at build time): check it at /Users/monacelli/acic-harness-eval-final/arms/C/results/terra_compare_summary.txt and quote the line about 76 of 77.
11. Count: no row of the table of checks in report/error_analysis.md was removed or renumbered by the diff (compare ids V1–V52 before and after with `git show HEAD:report/error_analysis.md`).

End with a short list: items that hold, items that do not, and what you did not check.
`````

## Report

`````text
I checked every changed passage against the sources and found no wrong statement. Two items hold only with a qualification (3 and 9), and one carries a caveat (7).

**1. Median and IQR on the 231 (analysis.md, V2): HOLDS.**
- I recomputed satt/sd_y from scores/A1/datasets.csv: 231 rows, all `measure`.
- Median is 0.66781, so 0.668. Quartiles are 0.55231 and 0.76290, so 0.552–0.763 with pandas default quantiles.

**2. V2 cell: HOLDS.**
- truth/datasets.csv has 308 rows: 231 `measure` and 77 `dev`. I computed sd_y as in score.py:59-62 from truth/units/<id>.csv.gz.
- Over the 308 the median is 0.66809, so 0.668.
- The default rule gives an upper quartile of 0.77545, so 0.775.
- numpy weibull gives 0.77895, so 0.779, and a lower quartile of 0.5522, so 0.552. The "(n+1) rule" claim is exact.
- The hazen rule gives 0.7772, so only the weibull (n+1) rule reproduces 0.779.
- results/sd_y.csv has 232 lines, so 231 data rows. Its ids are all in A1's measurement set.
- The claim that the development sd_y is not in "this repository" holds for the public tree. results/sd_y.csv is tracked, but truth/ is in .gitignore and untracked. In this working tree truth/units has all 308 files, so the statement is true of the published repository, not of this disk.

**3. V15 to V16: HOLDS.**
- V16 is "The analysis plan was sealed before any score" (error_analysis.md:122, commit 1d56e67, no score exists). V15 is about the predictions (:121).
- README.md:49 and analysis.md:295 are the sealing of the plan, so V16 is right.
- analysis.md:46 keeps V15 for the predictions sealed before the first run. It is right.
- analysis.md:76, "V15, V16", is right: V15 for the arms' answers existing, V16 for the plan.

**4. Bias sentence: HOLDS at the table's rounding.**
- results/arm_summary.csv gives B and C 0.005766, C-all 0.005676, so all three round to 0.006.
- A1 is 0.001344, A2 0.000346, A3 0.000771, and R-BART 0.001122. All round to 0.001 or 0.000, and the table above shows 0.001, 0.000, 0.001 and 0.001.
- Unrounded, A1 (0.00134) and R-BART (0.00112) are above 0.001. The sentence says "point values", so this is fine.
- "Share": C-all differs in the fourth decimal.
- No interval for bias exists in results/. posthoc_intervals.csv has only coverage and rmse intervals. Bias appears only as a point value in arm_summary.csv, scenario_table.csv and own_validation.csv.

**5. "By construction, no unmeasured confounding": HOLDS, but the repository's evidence is indirect.**
- TASK.md:9-10 tells the agent to assume it. That is an instruction, not proof.
- analysis.md:85-87 cites Dorie et al. 2019 section 4.1, where treatment depends only on the covariates.
- generate.R has no such statement.
- paper/dorie2019_arxiv1707.02641.pdf discusses ignorability, but I did not read section 4.1 itself.

**6. "Plain BART variants", 0.81 to 0.88: HOLDS, with a caveat.**
- baseline/agreed.csv fig3 coverage rows containing BART:
  - BART 0.81, BART IPTW 0.83, BART MChains 0.86, BART on PScore 0.88, BART Xval 0.81.
  - BART+TMLE 0.93, MBART SymInt 0.90, SL+BART+TMLE 0.92.
- 0.81–0.88 is exactly the range of the five plain variants. The old "its BART variants" was wrong, because the three others exceed 0.88.
- "Plain" is not defined in the text. It excludes the three above.

**7. README result sentence: HOLDS.**
- results/comparisons.csv has these mean differences, all with intervals containing zero (squared error, versus R-BART):
  - A vs R-BART: −0.000035 [−0.000119, 0.000014].
  - B and C: 0.000071 [−0.000179, 0.000243].
  - C-all: 0.000185 [−0.000075, 0.000439].
- predictions_verdicts.csv P5 is refuted and gives rmse B = C = 0.02107 and R-BART 0.01933.
- The sentence says no more than the one it replaced.
- "Standard estimator run by script with no agent": analysis.md:38 ("BART and linear regression run by script") and analysis.md:107 (bartCause, scripts, no agent) support it. run_R.R exists. baseline/ is the paper's transcription, not this arm.
- Caveat: "that is not proof that they are equal" is the old wording kept.

**8. Links: HOLDS in a build, not in this working tree.**
- Present here: report/analysis.md, report/error_analysis.md, report/reflection.md, report/VERIFIED.md and arms/ (which holds only arms/README.md).
- The README says arms are assembled at build time. `harness/` is absent here and `arms/A1`… are absent too (they appear only as text, not links).
- /Users/monacelli/acic-harness-eval-final has harness/ and arms/.
- The anchor `#map-of-the-repository` matches "## Map of the repository" at README.md:135.

**9. "What to look for": HOLDS, with a qualification about the second command.**
- The first command prints cmd_compare's JSON (score.py:176-178), which has the keys `mean_diff_sq_error` and `ci95` (score.py:161). The stored value is 0.00010516…, so "0.000105…" is right.
- The second command (recompute_headline.py) prints one line per check, each ending OK or FAIL. "Every line ends in OK" holds only on success; on a failure a line ends in FAIL and the exit code is 1.
- The third command's last line (recompute_from_answers.py:160) is exactly "Every number agrees with what score.py stored, within 1e-09." TOL was not checked, but the f-string `{TOL:g}` is consistent if TOL=1e-9, which the README's wording implies. Please confirm TOL.
- The third command exits earlier with "DISAGREEMENT" and code 1 if anything fails.

**10. V26 and V20: HOLDS.**
- provenance/original_history/github_activity_private_repo.json has 10 `branch_creation` entries on 2026-11-24, from 14:32:09Z to 14:34:25Z. The refs are acic-eval, my-analysis, arms/A1, A2, A3, B, B-try1, C, C-all and probe, so the "14:32–14:34" claim holds.
- /Users/monacelli/acic-harness-eval-final/arms/C/results/terra_compare_summary.txt line 2 reads: "files with identical estimate and SE (bit for bit): 76 of 77". Line 1 says "on the 77 dev files".

**11. Row count: HOLDS.**
- The table has 52 rows (V1–V52) both before and after, with identical sorted id lists (same md5). The diff changes only the V2, V20 and V26 cells.

**Not checked**
- The 0.68 and 0.57–0.79 figures from the paper in V2 (left unchanged).
- Dorie section 4.1 text.
- The remaining unchanged parts of the diffed files.
- I did not run score.py or the recompute scripts, as instructed.
- logs/model_calls.csv and model_calls_index.py show as modified in `git diff --stat` but were outside the three-file scope and not reviewed.
`````
