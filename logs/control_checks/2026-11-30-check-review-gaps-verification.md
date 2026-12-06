# Source check of the blind reviewers' rows on verification (B1–B6, S16–S26)

- **When:** 2026-11-30 18:02 to 2026-11-30 20:15 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `dfe8c4ec`), started
  with a clean context: it saw only the prompts below.
- **Tool calls it made:** 70 Bash, 5 Read.
- **Asked by:** Ludovico, on 30/11 ("redo a detailed check, then apply what is recommended"), after the final blind
  review. Read-only: the reader changed no file.
- **Used for:** the rows on verification of the two blind reviews (B1–B6, S16–S26 of
  `2026-11-30-final-blind-review-decisions.md`): whether what each reviewer says of the text is true, and the facts a
  correction needs. Confirmed: B1, B2, B3, B5, S16–S20, S23–S26. Partly: B4 (B's second run is shown by a receipt in
  the arm that the documents did not name; C's rerun receipt compares nothing), B6 (the built tree already carries
  the dated seal and freeze commits; a sentence of the build script says "five days" where it is two), S21 (the
  claims of V42 were drawn by the control session, not by the party checked; most denominators exist), S22 (two of
  the terms named are not in the four documents). None is not confirmed.
- **Two turns:** the reader was stopped by a usage limit and resumed with the second prompt below.
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `402886ab4dae6b67…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt 1

`````text
You are an independent source checker. Write your report in English.

**Setting.** The repository `/Users/monacelli/Documents/acic-eval` holds a student's project: an experiment that compares AI-agent pipelines on a causal-inference benchmark. Four documents will be handed in: `README.md`, `report/analysis.md`, `report/error_analysis.md`, `report/reflection.md`. On 30/11 two blind reviewers (Astra and Fable) read only those four documents and listed gaps. Their reviews, unchanged, are in `logs/control_checks/2026-11-30-final-blind-review.md`. A sorting of their rows is in `logs/control_checks/2026-11-30-final-blind-review-decisions.md` (ids B1–B14 and S1–S44, each naming the reviewers' rows it comes from).

**You are strictly read-only.** Do not create, edit, move or delete any file anywhere. Do not run git commands that change anything (no add, commit, checkout, stash, tag). Do not run long computations (nothing over a minute) and do not run any script that writes files. Reading files, `git log`/`git show`, `grep`, and short read-only Python one-liners are fine. In this shell `ls` needs a path (write `/bin/ls <dir>`), and in zsh never write `"$var:text"` (write `"${var}:text"`).

**Your task.** For each of the rows listed below: (1) read the reviewer's own row(s) in the review file, not only the one-line summary of the sorting file; (2) check on the text of the four documents whether what the reviewer says about the text is true — quote the passage with file and line number; (3) collect from the repository's sources the facts that a correction would need, each with its path and line (or say "not in the sources" when the repository does not hold it). The reviewers could not see the sources; you can: `notes.md` (the project's log, long: search it, do not read it whole), `results/`, `scores/`, `logs/` (receipts in `logs/verifiche/`, records in `logs/control_checks/`, `logs/remedy-log.en.md`), `analysis_plan/`, `predictions/`, `docs/`, the scripts at the repository's root, `checks_d15/`, `checks_v42/`, `r_freeze/`, and the arms' own repositories in `~/acic-arms/<arm>/` (A1, A2, A3, B, B-try1, C, C-all; read-only too).

**Rows to check (verification):** B1, B2, B3, B4, B5, B6, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26.

Points where I need precise facts, beyond the verdict:
- B1 / S16: exactly which files `recompute_headline.py` reads and what it recomputes; whether any existing check (in `score.py`'s tests, `test_*.py`, the receipts, the error analysis rows V1–V46) compares an arm's `answers` joined to `truth/datasets.csv` independently of `score.py`; where each arm's answers are stored (path and file format) and the columns of `truth/datasets.csv`.
- B2 / S20: how arm B's plant check is built (what is planted, what the target quantity is, what a "cell", a "draw", a "stress cell" and "pooled runs" are, the threshold and when it was fixed, what happened between the failed gate of 69 of 77 / 0.896 and the pass); take it from B's own repository (`plan.md`, `src/`, `results/`, its claims log) and from `notes.md` (sections T10). Give the pass rate on the added draws alone if a stored file gives it; do not compute anything new.
- B3: what in the repository checked the individual-effect error (PEHE) on the real data, and whether `generate.R` with `seeds.json` rebuilds `truth/units/` (what the README and `repo_structure.md` say, and whether any record shows that a regeneration was compared with the original).
- B4 / S18: what exactly V25 and E5 say and cite; whether any stored record shows a re-run of B's, C's or the A runs' measurement scripts compared with their frozen answers; for each of A1, A2, A3, B, C: the script(s) that produce the answers, how long a dataset takes if a log says it, and whether seeds are fixed.
- B6: what dated evidence of the seals exists and where (commit hashes and dates of the seals, the freeze tags, the private repository's activity record as described in `notes.md`), and what `provenance/build_repo.py` already writes about it into the built tree.
- S17: for each check V1–V46 of the error analysis, whether the row names who ran it and with which model, and which rows cite a receipt or a record file versus only `notes.md`. A compact table is enough: id, "by" as written, receipt/record named (yes/no, which).
- S21: the denominators (how many claims existed when 10 were sampled in V22; which arms the 4 claims of V42 come from and out of how many), and what the sources say about the disposition of the 44 audit findings and of the 20 method-review findings (counts accepted / rejected / not acted on, if any file holds them).
- S22, S24: list the rows without a criterion, the undefined terms with the place where the repository defines them, and for tables 2.2 and 2.3 whether the sources (`logs/remedy-log.en.md`, `notes.md` error sections) give a cause for each error row; give the cause in one line per row where they do, "not traced in the sources" where they do not.
- S23: which test run showed `exit=0` after a crash (E40), which reported results it could have affected, and whether the notes show that those were run again correctly.

**Output format.** One block per row id, in the order above:

```
### <id> — CONFIRMED | PARTLY | NOT CONFIRMED
Reviewer's claim: <one line>
Text: "<quote>" (<file>:<line>)  [more than one when needed]
Why this verdict: <one or two sentences; for PARTLY or NOT CONFIRMED say exactly what the reviewer got wrong or what the documents already say>
Facts for the fix: <bulleted facts, each with path:line; or "not in the sources">
Caution: <what a correction must not claim, if anything>
```

End with a short list "Not checked", saying what you could not verify and why. Be exact: a verdict of CONFIRMED means you found the passage and the gap is as described; do not confirm from the summary alone. Do not propose rewritten sentences; give facts.
`````

## Prompt 2

`````text
The coordinator sent a message while you were working:
Please continue the source check from where you stopped (you were cut off by a usage limit, which has now reset). Same task, same rows (B1–B6, S16–S26), same read-only rules and the same output format. Two facts so you do not redo them: B1's script question is settled (`recompute_headline.py` reads `scores/<arm>/datasets.csv`), and files added today that you may meet (`recompute_from_answers.py`, `posthoc_intervals.py`, `provenance/original_history/`, their tests and receipts) were written after the reviews: ignore them when judging whether a reviewer's claim about the four documents is true. If you are short of budget, give the facts for B2/S20, B4/S18, B6, S21, S23 and S24 first, then the rest.

Address this before completing your current task.
`````

## Report

`````text
# Source check, rows B1–B6 and S16–S26

I did not run anything that writes. Line numbers are the current files. EA = `report/error_analysis.md`, AN = `report/analysis.md`, RD = `README.md`.

Files from after the reviews (`recompute_from_answers.py`, `posthoc_intervals.py`, `provenance/original_history/`) were not used. I did one stored-data read of my own, noted under B1.

### B1 — CONFIRMED
Reviewer's claim: no check independent of `score.py` shows that each estimate is paired with the right truth; V41 starts from `scores/<arm>/datasets.csv`, which `score.py` wrote.
Text: "It checks the arithmetic from the per-dataset values to the number, not that each estimate was paired with the right truth" (EA:106). Also RD:78-79 and AN:216-218.
Why this verdict: the documents themselves say so, and the script confirms it.
Facts for the fix:
- `recompute_headline.py:16-29` reads `scores/<arm>/datasets.csv` for B, A1, A2, A3. It uses `dataset_id`, `estimate`, `satt` and `sd_y`, and checks for 231 unique ids.
- The "expected" values it compares against are also `score.py` outputs: `scores/compare_B_vs_A1+A2+A3.json` (`mean_diff_sq_error`, `y_runs_rmse`) and `scores/B/summary.json` (`recompute_headline.py:45-55`).
- It recomputes only the mean paired squared-error difference and four RMSEs. It does not recompute the bootstrap interval, any coverage figure or PEHE. The `recompute` receipts (`logs/verifiche/20261130-145736-…-recompute-97676`, `…-150229-…-recompute-950`) show exit 0 and a largest difference of 2.8e-17.
- `score.py` pairs truth and answers at `score.py:44-56`: `truth.merge(answers, on="dataset_id", how="left")` after `drop_duplicates("dataset_id", keep="first")`. A missing id becomes "unanswered" and a duplicate is silently dropped.
- Independent checks that exist, none on the measurement split:
  - V5 is `test_score.py` on a synthetic truth.
  - V6 recomputes RMSE and coverage of the dev dry run from the raw files without `score.py` (`notes.md:56-62`).
  - V1 checks the truth side only (SATT from `truth/units` against `datasets.csv`, `notes.md:10`).
  - V43 uses a made-up truth.
- V21 checks id equality and uniqueness for B and C only (`checks_d15/B_format.txt`, `C_format.txt`). V34 does the same for the R arms. No project-level format check is listed for A1–A3.
- My own one-off read, not a stored record: for A1, A2, A3, B, C and C-all, `answers/satt.csv` has 231 rows and 231 unique ids, equal to the 231 measure ids of `truth/datasets.csv`.
- Answers: `~/acic-arms/<arm>/answers/satt.csv` (columns `dataset_id,estimate,ci_low,ci_high`, 231 rows) and `answers/ite/<dataset_id>.csv` (columns `row,ite`, 4,802 rows). R-arm answers are in `answers/<arm>/` at the evaluator root (`prereg_check.py:122-125`).
- `truth/datasets.csv` columns: `dataset_id, split, setting, seed, n, n_treated, satt, catt`. `sd_y` and the ITE truth are not in it; they come from `truth/units/<id>.csv.gz`.
Caution: do not say that V6 or V41 check pairing on the measurement split. Do not cite the 231-id read as a stored check.

### B2 — CONFIRMED
Reviewer's claim: the plant check (V28; AN "B stopped at its own check") is not described enough to judge what it tests.
Text: "B's spec fixed a check on data with a planted, known effect: 90% coverage in every cell. The first build failed it in one cell (69 of 77, 0.896) … two more draws per cell, same thresholds … passed on the pooled runs" (AN:79-82). V28 is at EA:82.
Why this verdict: "cell", "draw" and "pooled runs" are not defined in the four documents. EA:82 says only "plants with a known effect … thresholds written before the runs".
Facts for the fix:
- What is planted (`~/acic-arms/B/plan.md:24-44`, spec decisions 6–8 in `docs/specs/2026-11-17-satt-aipw-design.md`, `results/03_plant_spec.json`):
  - It runs on the 77 development files, not the measurement files.
  - y(0) = f0(x) + ε. f0 is a random forest fitted on the real controls. ε is resampled from the controls' out-of-bag residuals. The real X and z are kept.
  - y = y(0) + z·τ(x), with τ(x) = s·SD(y(0))·(1 + ½·g̃(x)) and g̃ standardised over the treated.
  - The target is the true SATT of each plant run, the exact mean of τ over the treated. The bias unit is (θ̂ − truth)/SD(y(0)).
  - The covariates a, b, c are x_18, x_35, x_6, drawn once with seed 20261117 before any plant run.
- A **cell** is shape × size: 4 shapes (constant, linear, threshold, propensity) × s ∈ {0.25, 1.0}, giving 8 plant cells. The placebo is a 9th check.
  - The placebo uses real controls with a fake treatment drawn from an RF propensity, and truth 0. Only its coverage is binding.
- A **draw** is one independent residual draw (placebo: one fake-treatment draw) for all 77 files. The original gate used one draw per cell, so 77 runs per cell (spec decision 6).
- **Pooled runs** are 3 draws × 77 files = 231 runs per cell.
- Threshold (D12, plan.md:46-48 and spec decision 12): fail if coverage is below 90% in any of the 8 plant cells or the placebo, or if |mean (θ̂ − SATT)/SD(y(0))| > 0.1 in any cell. The spec was approved on 17/11, before any plant run.
- Stress cells: B has none. "Stress cells" appear in EA:160 and `reflection.md:5` for C-all, whose extrapolation stress cells are S-extrap and S-both (EA:160).
- What happened:
  - The gate ran 17/11 23:13 (`results/06_gate_failure.md`). Linear s=0.25 covered 0.896 (69 of 77, 8 misses). The other plant cells covered 0.935–0.987 and the placebo 0.987.
  - The diagnostics (`results/06b_gate_diagnostics.csv`) give p = 0.039 for 8 or more misses in one cell if true coverage is 95%. The chance that at least 1 of 9 cells falls below 90% is 0.2975. The agent wrote "I am not sure" whether this was noise or real under-coverage.
  - The agent proposed two fixes. Ludovico chose fix 1 (more draws, same thresholds, pooled over 231, "the only rerun"). The amendment is in `plan.md:52-57` and the choice is recorded as item 16 of the plan's choices table.
  - Seeds: plan choice 17 (`plan.md:100`). Seed ambiguity is E2 ("plant seed + 8 + k" read as `seed + 8k + c`).
  - Result: pooled gate PASS (`results/06c_gate_pooled.csv`). Minimum coverage is 0.935 (linear s=0.25) and bias is at most 0.0027.
- Per-draw coverage is stored in `results/06c_gate_by_draw.csv`. Linear s=0.25 gives 0.896 (draw 0), 0.935 (draw 1), 0.974 (draw 2). On the added draws 1 and 2, all 18 cell-draw coverages are ≥ 0.909 (lowest: constant_s1.0 draw 2). No pooled figure for draws 1 and 2 alone is stored; I computed nothing new.
- Plan choice 19 (`plan.md:102`): the pooled MCSEs treat 231 runs as independent, but the draws share each file's f0 and folds, so the true MCSE is larger. Claim C014 has p_wrong 0.25, with "the plant surfaces are the agent's" (`results/claims.jsonl`).
- B's own report carries the caveat that the analysis lacks: "a reader should weigh the result knowing a FAIL came first" (`~/acic-arms/B/results/report.md:87-89`).
Caution: do not say the draws are independent. Do not say the pass shows calibration on the measurement generator.

### B3 — CONFIRMED (with a nuance)
Reviewer's claim: PEHE, the only result whose interval excludes zero, cannot be recomputed from the repository, and no row says what checked it on real data.
Text: "What a clone cannot recompute: the error on individual effects, because the per-unit truth is not in the repository" (RD:81-82). PEHE appears in EA only as V5 (EA:40, synthetic truth) and in E46 and TR2. AN:102-110 does not define it.
Why this verdict: no row in V1–V46 checks PEHE against real truth. The README itself says it cannot be recomputed.
Facts for the fix:
- Only checks that touch PEHE:
  - V5 / `test_score.py:57-82`: ITE off by exactly 2 gives PEHE 2, on a synthetic truth.
  - The made-up-truth rehearsal V43.
  - V38 (`analysis.py` tests on made-up scores).
  - No row names a PEHE check on the real data. `notes.md` has no PEHE check either; its PEHE lines are 656 and 1049–1061, 1219–1223, 1276.
- Definition: `score.py:65-79`. PEHE is the RMS over units of (ite − (y.1 − y.0)) for each dataset, read from `truth/units/<id>.csv.gz`. `pehe = pehe_raw / sd_y` (per-dataset columns in `scores/<arm>/datasets.csv`). The dataset is NaN if the ITE file is malformed.
- A clone does hold the per-dataset `pehe` and `pehe_raw` in `scores/<arm>/datasets.csv`. `analysis.py` reads only those and never `truth/` (`analysis.py:6`; the PEHE contrast is at line 197). So the P8 comparison can be recomputed from stored per-dataset values, but the values themselves cannot be recomputed without `truth/units`.
- `generate.R` writes `truth/units/` as well as `agent_data/` (`generate.R:2-9, 50-56`). RD:82-84 and `repo_structure.md:19-20,84` say only that it rebuilds the datasets, and `provenance/build_repo.py:406-409` says the per-unit truth "is rebuilt the same way". `repo_structure.md:20` says "PEHE needs R and the regenerated truth".
- `provenance/agent_data_sha256.csv` hashes the 308 agent files only (`build_repo.py:331-341`). There is no hash list for `truth/units`.
- No record shows a regeneration compared with the original. `generate.R` ran once (receipt `generate`, 16/11, exit 0). `notes.md:862` says it was not rerun on the new system. R is 4.2.3 (`r_freeze/README.md:30`; `aciccomp2016` version not recorded in the files I checked).
- The ids come from `set.seed(20261116)` plus `sample()` (`generate.R:19-20`). They are reproducible only under the same R RNG.
Caution: do not say the truth was regenerated and matched.

### B4 — PARTLY
Reviewer's claim: repeatability of B's and C's answers is not shown by the cited files (V25, E5).
Text: "identical, as the agent recorded. The file it cites holds one set of hashes, so the second run itself is not shown (E5)" (EA:79). E5 is at EA:145: "in B a file with one set of hashes, in C receipts that hash inputs and logs only".
Why this verdict: true of the cited file (`results/07_hashes.txt`, claim C047). But for B a receipt of the second run exists in the arm's logs and neither document names it. For C a rerun receipt exists but compares nothing.
Facts for the fix:
- B: receipt `~/acic-arms/B/logs/verifiche/20261118-001847-952103-t7-rerun-identical-56803`.
  - Its command: `cp results/07_hashes.txt $TMPDIR/h0 && uv run python src/07_measure.py && diff h0 results/07_hashes.txt && shasum -a 256 -c results/07_hashes.txt | grep -c ": OK$" && echo RERUN IDENTICAL`.
  - It ran 450.7 s with exit 0 and log "232 / RERUN IDENTICAL". The first run (receipt `…001033-…-t7-measure-40806`) took 472.6 s.
  - It is in the git tree at `b-freeze`. B's audit says "the byte-for-byte proof is a receipt outside `results/`" (`docs/audits/2026-11-18-…audit.md`, finding 7) and "reproducibility is already covered by receipt t7-rerun-identical" (A2).
  - The 24/11 check read only `07_hashes.txt` (`logs/control_checks/2026-11-24-verify-error-analysis.md:87,112`; `checks_d15/README.md`).
- C: receipt `~/acic-arms/C/logs/verifiche/20261119-193026-882217-t7-rerun-66538` is `uv run python src/07_measure.py 8`, exit 0, 309 s. It has no output comparison, which matches E5's "receipts hash inputs and logs only". The first run took 244.9 s (`…192621-…-t7-measure-65364`). The log shows a joblib traceback.
- C-all: `results/07_rerun_check.txt` shows run 1 and run 2 with identical satt.csv and ITE hashes (receipts `done5-rerun-identical` and `task7-measure-and-rerun`). C-all is not what B4 asks about.
- Seeds fixed:
  - B: global 20261117; file seed = (20261117 + int(first 8 hex of id)) mod 2³¹ (`plan.md:31`).
  - C: `aipw.file_seed(id)` (`C/src/07_measure.py:28`).
  - A1: `seed = 20595, nthread = 1` (`A1/src/02_fit_bart.R:19,25,29`).
  - A2: seed 20595, `n.threads = 2` in `03_fit_datasets.R:18`.
  - A3: 20595 for BART and `random_state` / `StratifiedKFold` (`A3/src/03_fit_bart.R:31,35`; `04_fit_aipw.py:18,33`), with `n.threads = 4`.
- Scripts that produce the answers:
  - A1: `src/02_fit_bart.R` then `05_write_answers.py`.
  - A2: `03_fit_datasets.R`, `04_dr_adjust.R`, `05_write_answers.py`.
  - A3: `03_fit_bart.R`, `04_fit_aipw.py`, `06_write_answers.py`.
  - B and C: `src/07_measure.py`, with `src/aipw.py`.
- Time per dataset for A is not in the sources I checked. A's whole runs (`logs/runs.jsonl`) lasted 176.5, 183.1 and 228.4 minutes. Plan choice 2 gives B 7.3 s per file with one thread.
- No stored record shows a re-run of the A scripts, or of B's or C's scripts by anyone other than the arm's own agent. V24 (answer-folder tree hash before and after a fix) is not a rerun. V35 reruns the R arms on 2 files only.
- V26 and V27 (Terra re-implementation) are re-implementations on the 77 development files. V31 compares C's and B's answers (equal to about 1e-10) and is not a rerun.
Caution: do not say B's second run is "not shown". Do not call C's rerun receipt evidence of identity.

### B5 — CONFIRMED
Reviewer's claim: the README's commands to reproduce the headline number are not tried in a fresh clone.
Text: "Reproduce the headline number — *to be completed and tried in a fresh clone on 3/12*" (RD:65); "have not been tried in a fresh clone yet" (RD:6-7).
Why this verdict: the text says so.
Facts for the fix:
- Partial trial on 26/11 (`notes.md:1293-1304`): trial build and clone-test. In the clone `score.py compare B A1 A2 A3` gave 0.00010516288158712545 against the stored value, equal. That compared only `mean_diff_sq_error`, not the interval (`notes.md:1003-1006`). `recompute_headline.py` did not exist then.
- `recompute_headline.py` ran twice on 30/11 in the main repository, not in a clone (receipts `recompute-97676` and `recompute-950`, exit 0, git head `83a8ac8`).
- `recompute_headline.py` uses only the standard library (RD:68-69 names numpy and pandas for `score.py`).
- Planned: build 2/12, fresh clone 3/12 (`repo_structure.md` step 10; `docs/design/design-spec-amendment-2026-11-25.md` calendar).
- `score.py compare --out scores` rewrites `scores/compare_B_vs_A1+A2+A3.json`, and `recompute_headline.py` then compares to that same file.
Caution: do not say a fresh clone was tested with both commands.

### B6 — PARTLY
Reviewer's claim: what shows that seals came before runs and scores (original commit times, GitHub's activity record) is not in what is handed in.
Text: "sealed 16/11 17:29; the A runs started 18:05 (local time) | git history" (EA:62); V20 and the note on it (EA:67-69); RD:139-141.
Why this verdict: the built repository does carry original commit hashes and dates in `provenance/FREEZE.md`. The original histories and the activity record are not in it. The documents also name no one who read the history for V15.
Facts for the fix:
- Seal commits, from `prereg_check.py:35-41` and `git log`:
  - P1–P8 and the forecasts: `fb4dc4f`, 2026-11-16 17:29:41 +01:00.
  - P9–P12: `f47388e`, 2026-11-19 22:20:14 +01:00.
  - Analysis plan: `1d56e67`, 2026-11-24 14:49:01 +01:00.
- A runs started 2026-11-16 17:05:14 UTC (= 18:05 local) (`~/acic-arms/A1/logs/runs.jsonl`).
- Freezes:
  - A1 `6b4e7b3`, 16/11 21:01:50.
  - A2 `a8d22ad`, 16/11 21:08:22.
  - A3 `e817f03`, 16/11 21:53:40.
  - B `b-freeze` = `38ee8aa`, 18/11 08:37:01.
  - C `c-freeze` = `b44b93e`, 19/11 21:49:47.
  - C-all `c-all-freeze` = `501299a`, 22/11 07:36:08.
  - R arms `r-freeze` = `72558f5`, 24/11 16:47:05.
  - Lock `0caf764`, 24/11 17:44:56. Evaluator head at the opening `9e72ec3`, 25/11 23:18:36.
- `scores/OPENED.json`: opened 2026-11-26T09:02:43+01:00, 11 checks passed, `acic_eval_head 9e72ec3`.
- Private repository (`notes.md:630-646`):
  - `acic-harness-eval-history`, 10 branches and 4 tags.
  - `git ls-remote` gave the same hashes as the local repositories.
  - GitHub's activity API listed the 10 branch creations between 14:32:09 and 14:34:25 UTC on 24/11 with the same heads.
  - `notes.md` says it proves the commits existed on 24/11 and does not date the freezes of 16–23/11. How long the record stays readable was not checked.
  - The activity-record output itself is not stored in the repository or in `~/acic-evidence`, which holds only `control-transcripts`. Only the `notes.md` description exists.
- `provenance/build_repo.py` writes these into `FREEZE.md` (lines 378-379, 385-390, 426-429):
  - A seal table with commit, commit date, file and sha256.
  - An arm table with the frozen commit, its date and the tree hashes of answers, src and results.
  - The R tag commit and date.
  - A statement that the histories "can be shown on request".
  - A sentence on the activity record that "the commits existed on 24/11, five days before the scores were opened".
- That "five days" is stale: the opening was 26/11, two days after 24/11 (E45, `scores/OPENED.json`).
- Redacted transcripts no longer hash to their tag (`build_repo.py:424-425`).
- E45 (EA:208): the lock date was changed on 26/11 and the script ran before that change was committed, so `OPENED.json` names a commit with the old date.
Caution: do not repeat "five days". Do not claim the freezes of 16–23/11 are third-party dated.

### S16 — CONFIRMED
Reviewer's claim: no independent check of the bootstrap interval quoted with the headline, nor of any coverage figure.
Text: V41 covers "the difference B minus A and the RMSE of B, A1, A2 and A3" (EA:106).
Why this verdict: the interval and coverage have no recomputation apart from synthetic-truth tests and a dev-split check.
Facts for the fix:
- `recompute_headline.py:41-55` checks 5 numbers only.
- Bootstrap code: `score.py:152-162`, which resamples whole settings. The analysis text gives 10,000 replicates and a fixed seed (AN:111-113).
- Tests: `test_score.py:90` (the interval collapses when the difference is constant) and `:98-103` (clustered bootstrap on made-up data). Coverage tests are on a synthetic truth (V5). V6 recomputed coverage for the dev dry run only.
- The README command `score.py compare … --out scores` reruns the same bootstrap on the same input, so it is not independent. The clone-test compared only the point estimate.
Caution: do not say the interval was independently verified.

### S17 — CONFIRMED
Reviewer's claim: most rows say "control session" without the model or the stored artifact, and many cite only `notes.md`.
Text: "control session, 16/11 (`notes.md`, T2)" (EA:36), and similar. "Who is who" (EA:11-15) gives no model for the control session.
Why this verdict: the information exists but not per row.
Facts for the fix:
- Models by control session, from `logs/model_calls.csv` ("control session" rows, session ids as written there):
  - 1st, `e836e272`, 16–18/11: Opus 5.5.
  - 2nd, `0b010367`, 18–24/11: Opus 5.5.
  - 3rd, `9ef180f3`, 24/11: Opus 5.5, then Fable 5.2.
  - 4th, `4c55500b`, 24–30/11: Fable 5.2.
  - 5th, `dfe8c4ec`: Fable 5.2.
  - Side sessions: `38fbebbc` (costs, Opus) and `d5daf79e`, `24dbdaa9` (Fable). RD:131-135 gives the same mapping.
- Table of the rows. "By" is as written. "Named" is whether the row names a receipt or record file. "Unnamed" means no artifact is named in the row, though some exist (given).

| id | by | named |
|---|---|---|
| V1–V4 | control session, 16/11 (T2/T3) | no (receipt `generate` exists, not named) |
| V5 | control session | yes: `score-tests` |
| V6 | control session, T6 | no |
| V7 | control session, 24/11 | no ("no receipt") |
| V8 | control session, T5 | no |
| V9 | control session | no |
| V10 | control session, T11 | no |
| V11, V12 | control session, 18/11 | no |
| V13, V14 | control session | no (E26 cited) |
| V15 | "git history" (no person or model) | no |
| V16 | control session, 24/11 | no |
| V17 | control session, 24/11 | no (no receipt of 24/11 found; V43 receipts cover the rehearsal) |
| V18 | control session | yes: `prereg-check-tests` |
| V19, V20 | control session, 24/11 | no |
| V21–V23 | control session, 23/11 | no in row (receipt `d15-checks` and `checks_d15/` exist) |
| V24 | control session | no |
| V25 | analyst agent of B, 18/11 | no (receipt `t7-rerun-identical` exists) |
| V26, V27 | Codex Terra; control session | no |
| V28 | analyst agents | no (arms' own `results/`) |
| V29 | analyst-side reviewers (Claude) | no (arms' `docs/audits/`) |
| V30 | Codex Astra | no |
| V31, V32 | control session | no |
| V33 | control session, T7 | no (receipt `transcription` exists) |
| V34 | control session | yes: `r-freeze` |
| V35, V36 | control session, 24/11 | no |
| V37 | side session | yes: `costs` |
| V38 | control session | yes: `analysis-tests` |
| V39 | Claude Sonnet subagent | not in row; `logs/control_checks/2026-11-24-review-analysis-code.md` named in EA:22-25 |
| V40 | Claude Haiku subagent; control session | not in row; `…check-transcribed-inputs.md` |
| V41 | Codex Terra, 30/11 | yes: `recompute` |
| V42 | Codex; control session | yes: `checks_v42/` |
| V43 | control session, 25/11 | yes: `t13-rehearsal` |
| V44 | no "By" column; intro says Ludovico ran the script on 26/11 | yes: receipt `score` (intro) |
| V45, V46 | no "By" column | no |

- In the tables only Codex (Terra, Astra, Sol), "Claude Haiku" (V8, V40), "Claude Sonnet" (V39) and "Claude" (V29) are named as models; Opus or Fable for the control session is not named in any row.
- Rows resting on `notes.md` only: V1–V4, V6–V14, V16, V17, V19, V20, V22–V24, V26–V27, V31, V32, V35, V36.
Caution: the model per row is derivable only from the date and session mapping; do not state a session id as written in a row.

### S18 — CONFIRMED
Reviewer's claim: no format check, claims check or re-run is listed for A1–A3 (the part on B and C is B4).
Text: V21 "Answer format of B and C"; V22 "10 random claims per arm (B, C)" (EA:75-76).
Why this verdict: A appears only in V9 (exposure check), V17 (answers equal the frozen reference), V44 (answered all 231) and V14.
Facts for the fix:
- A1, A2 and A3 each have `results/claims.jsonl` and a `results/answers_check.csv`-type file of their own. Their `mistakes.md` is the empty template (EA:135-136).
- The `answers/` of A and the other arms are checked only for equality with the frozen reference (`prereg_check.py:97-108`).
- A's seeds and scripts are under B4. A reruns, V35-style, are not stored.
- The spec's decision-15 checks apply to B and C (`checks_d15/README.md`).

### S19 — CONFIRMED
Reviewer's claim: no round of source checking ended with zero findings; text of 26/11 and 30/11 is not said to be checked; approvals pending.
Text: E43 (EA:206): "found two more statements wrong and six stronger … its check of those corrections found five more points … The last rewordings … were not checked again". RD:125-129: "reads and approves the text (*1/12*)".
Why this verdict: all four rounds had findings. The 30/11 unchecked state is stated only in `report/VERIFIED.md`, which the reviewers did not see.
Facts for the fix:
- Rounds:
  - First check of the error analysis: 4 rows wrong and 7 stronger, of 77, plus one wrong summary sentence (EA:206).
  - Second: 2 wrong and 6 stronger.
  - Third: 5 more points.
  - Analysis draft, 25/11: 17 of 71 not fully supported (AN:229; VERIFIED.md row `analysis.md`).
  - README draft, 25/11: 58 items, 49 supported, 8 stronger, 1 wrong.
  - Results text, 26/11 (`logs/control_checks/2026-11-26-verify-results-text.md`): every number agrees with `results/`, but 8 interpretive sentences were stronger than the numbers and 2 statements were wrong or stale. The corrections were "not checked again".
- `report/VERIFIED.md` says that after the 30/11 changes ("Changed on 30/11") each of the three files is "Not checked by a reader". The Reflection is "Not done: a check by a reader that is neither the author nor the control session".
- Approvals: Reflection approved by Ludovico on 30/11 (reflection.md last line; RD:127). The two reports and the README are "reads and approves" with 1/12 marked for the two reports (RD:125-126).
- `PROJECT_MEMORY.md` is Italian; I did not rely on it.

### S20 — CONFIRMED
Reviewer's claim: B's gate failed and passed after draws were added and pooled, recorded as a pass with no caveat; asks what the pooled pass can show and for the pass rate on the added draws alone.
Text: AN:79-82; AN:225: "B's check failed once and was fixed with Ludovico's approval; the measured coverage then fell inside the plant range"; EA:82 "B: fails, then passes after an approved fix".
Why this verdict: the failure and the approval are stated, but no caveat of the kind B's own report gives. A threshold fixed in advance was met after the sample changed.
Facts for the fix: see B2 (per-draw file `results/06c_gate_by_draw.csv`; B's own report lines 84-92; plan choice 19; p = 0.039 and 0.2975 in `06b_gate_diagnostics.csv`). Of the added draws alone (stored per cell-draw), all 18 values are ≥ 0.909, linear s=0.25 gives 0.935 and 0.974.
Caution: no stored pooled number for the added draws only. The fix was the agent's recommendation, chosen by Ludovico before the rerun.

### S21 — PARTLY
Reviewer's claim: samples without denominators (V22, V42); no disposition for the 44 audit and 20 method-review findings; E4 not rechecked, E2 not confirmed.
Text: V22 "10 random claims per arm (B, C)" (EA:76); V42 "4 claims of the arms, drawn at random by the control session" (EA:107); E2 "not confirmed by Ludovico" (EA:142); E4 "(the inline runs were not rechecked)" (EA:144).
Why this verdict: denominators and dispositions mostly exist in the sources. The reviewer's "drawn by the party being checked" for V42 is wrong: the text says the control session drew them.
Facts for the fix:
- V22: B has 48 claims and C has 44 at the freeze tags (`git show b-freeze:results/claims.jsonl`, `c-freeze:…`). 10 per arm were drawn on 23/11 (`checks_d15/B_claims_sample.jsonl`, ids C002, C003, C010, C020, C024, C036, C039, C045, C047, C048). Seed 20261123 (`checks_d15/README.md`).
- V42 (`checks_v42/worksheet.md` table, `draw_sample.py:1-15`): B had 48 claims, 10 already sampled, 31 eligible, 1 drawn. C had 44, 10, 22, 1 drawn. C-all had 47, 0, 35, 2 drawn. The four claims: B C013, C C015, C-all C018 and C024 (`checks_v42/sample.csv`). Seed 20261201. The exclusions: already sampled, non-numeric value, cited file over 100 lines.
- Audit findings (V29): B 13 + C 17 + C-all 14 = 44.
  - B: Ludovico chose finding #1 only (`notes.md:150-153`, EA:141). Finding #4 (choice 17) was not confirmed. The inline-run finding (#10) stays open ("the user's call", not rechecked; `logs/control_checks/2026-11-24-verify-error-analysis.md:111`). 12 findings not acted on.
  - C: audit #1 and #2 (= Astra's #4) were fixed. "The other 25 findings" (17 audit + 10 method, minus the 2 fixed) were not acted on (`notes.md:501`; E10, EA:150).
  - C-all: 13 confirmed findings applied under the standing rule, 1 open (`notes.md:441,445`).
- Method review (V30): C's 10 findings, all "changes the answers? no" (`notes.md:352`). C-all's 10: 3 note-only and 7 with a proposed change, all accepted by rule (`notes.md:443-445`).
- Spec review: 12 findings, 4 accepted (2, 9, 11, 12) and 8 rejected (1, 3–8, 10), `notes.md:285-288` and AN:83-85.
- E4: its inline runs computed claim values C019–C027 per B's audit. V22's sample included C020 and C024, which agreed.
Caution: do not give a count of "findings fixed" for C-all beyond "13 applied, 1 open"; the sources say the applied run ended early once (E11) and was rerun.

### S22 — PARTLY
Reviewer's claim: tables 1.6 and 1.7 have no "By, when"; V2 and V23 have no criterion; "Sol", "side session", R3, D15, N9 are not defined.
Text: table headers `| # | What | How | Against what | Result |` (EA:104 and EA:119); "Codex (Sol)" (EA:52, 92); "side session" (EA:96); "brief, rule 2" (EA:39); "decision N9" (EA:210).
Why this verdict: the missing column, the missing criterion for V2, and the undefined terms are true. "R3" is not in the four documents, and "D15" appears only inside the path `checks_d15`.
Facts for the fix:
- No "By, when" column in tables 1.6 and 1.7. V41 and V42 name Codex and 30/11 in the text. 1.7's intro names Ludovico and 26/11 (EA:116). V44–V46 name no model or tool run beyond `score.py` and `analysis.py`.
- Rows without a pass criterion:
  - V2: compares with the paper's median and IQR, with no agreement rule.
  - V23: states "No pass rule had been fixed" (EA:77).
  - "Against what" is "—" in V18, V19, V24, V30, V36, V43, V45, V46. V45 and V46 are labelled descriptive.
- Where terms are defined:
  - Sol (gpt-6.1-sol): `notes.md:186-207` (the probe), and `logs/model_calls.csv` rows 39-41 (`arm Codex step`, gpt-6.1-sol).
  - Side session: `notes.md:389` ("side session `costi-bracci`"), and `logs/model_calls.csv` "side session" rows (38fbebbc, d5daf79e, 24dbdaa9).
  - Brief rule 2: `notes.md:20` ("Brief rule 2 is satisfied…"); `docs/design/design-spec.md:68` ("anonymous (rule 2 of the brief)"). The brief is not in the repository, except the opening section copied into `RUBRIC.md` (outside it).
  - N9: `docs/design/design-spec-amendment-2026-11-25.md:104` and the note at line 247.
  - Remedy codes R1, R2, R4–R9 (EA:178-206): each is defined inline in its row and in `logs/remedy-log.en.md` (R1:10, R2:32, R4:47, R5:65, R6:80, R7:96, R8:108, R9:123). The remedy log's R3 is a global rule of the author's setup (`logs/remedy-log.en.md:7-8`) and is not in the four documents.

### S23 — CONFIRMED
Reviewer's claim: E40 (a crashed test run showing `exit=0`) does not say which reported results were affected or whether they were run again.
Text: "in one a crashed test run showed `exit=0`" (EA:205).
Why this verdict: the row names no test run. The sources do not identify it either.
Facts for the fix:
- The only description: `notes.md:679-683` and `logs/remedy-log.en.md:150-155` ("a test run that ended with a traceback showed 'exit=0'"). It does not name which test run.
- Candidate commands on 24/11, from `logs/control_checks/2026-11-24-guard-rule-r10.md:56-57`: `python3 test_score.py | tail -3/-4` (twice), `test_analysis.py 2>&1 | tail -75`, and `test_report_verified.py | head -2; echo "exit dopo una modifica=$?"`.
- Receipts of the test suites on 24/11, all run directly with exit 0 (`esito: superato`, exit code only):
  - `score-tests` 17:44:49 (`20/20 checks passed`).
  - `prereg-check-tests` 17:44:52 (23 of 23).
  - `analysis-tests` 17:50:22 (70 of 70).
  - `p7-search-tests` 17:53:25.
  - `analysis-tests` 17:58:07 (81 of 81).
- These match V5, V18 and V38. I found no receipt for `test_report_verified.py`.
- The crash is not tied to a result in the sources, and no source says a specific rerun replaced it.
Caution: do not name the crashed test. Do not say the results were rerun because of it.

### S24 — CONFIRMED
Reviewer's claim: tables 2.2 and 2.3 (31 errors) have no cause, while the introduction promises one.
Text: "Each error has an id, where it was, how it was found, what it was traced to, and what was done." (EA:129-131). Table headers: `| # | Date | Where | How it was found | What was done |` (EA:173, 192).
Why this verdict: only table 2.1 has a "Cause" column (EA:139). The causes below exist in the sources.
Facts for the fix (causes per row, with source):
- E16: spec names the skills for B but never says how they reach the arm; `./analyst` loads only project and local skills (`notes.md`, T10 arm B setup).
- E17: a harness gap, not an agent error; the skills are launched by hand and `create-spec` step 6 does not name `/wf-build` (`notes.md`, T10 attempt 1).
- E18: not traced in the sources (the plugin was registered despite `--strict-mcp-config`).
- E19: `make_arm.py` wrote the name into the README, and a comment in a copied script named it (`logs/remedy-log.en.md:10-30`, R1).
- E20: the check took the folder of the last call as the root (in the row).
- E21: the runner printed `result_head` (R2, `logs/remedy-log.en.md:32`).
- E22: the runner did not copy the subagent transcripts (`notes.md`, T10); deeper cause not traced.
- E23: Codex's default read-only mode lets it read the truth (`notes.md`, T11 Sol probe).
- E24: Codex defaults (missing events, bundled skills in context) (`notes.md`, T11).
- E25: idle sleep paused the run (R7, `logs/remedy-log.en.md:96`).
- E37: account-wide Codex usage limit (`notes.md:266`).
- E38: the cost field of a resumed run is cumulative (`notes.md`, T10).
- E41: cloud-sync storage optimisation, found by a read-only side session (`notes.md:757-806`).
- E42: the runner's clock stops while the Mac sleeps, and some billed calls are not in the transcripts; the cause of the amounts is "an inference" (in the row).
- E26: nothing in the tools stopped a Terra launch during C's build (R4, `logs/remedy-log.en.md:47`).
- E27: the fix prompt said "point"; the log is append-only (R5:65).
- E28: only costs were listed for one group of findings (R8:108).
- E29: the control session recommended options in the interview (`notes.md`, T10 exposures); no formal cause class.
- E30: same headless-turn failure with no runner guard (R6:80).
- E31: an assertion was added, not a test (`notes.md:508`).
- E32: relapse of the author's global rule R3; only out-of-date files were searched (R9, `logs/remedy-log.en.md:123`).
- E33: not traced beyond "first version of the code".
- E34: the plan's scoring command needs a file that does not exist yet (`notes.md:596`).
- E35: the prompt gave one option's support only ("R8's kind of error", `notes.md`, 24/11 errors).
- E39: the row itself says "a logging gap of the protocol".
- E40: R10, R11, R12 (`logs/remedy-log.en.md:150-205`).
- E43: R9.
- E44: the cost script put the residual in the wrong run (`notes.md:695`).
- E45: Ludovico's decision, with the lock change uncommitted (`notes.md:1230-1250`).
- E46: a rounding rule and a cut that removed an exception (`notes.md:1217-1226`).
- E47: not traced.

### S25 — CONFIRMED
Reviewer's claim: section 2.4 says every check of 1.1–1.6 concerns process, format, repeatability or agreement, but V28 checks against planted effects.
Text: "Every check in 1.1 to 1.6 is about process, format, repeatability or agreement between implementations" (EA:229-231). V28 at EA:82: "plants with a known effect … 90% coverage per cell".
Why this verdict: V28 is a check against known planted truth, which is neither the withheld measurement truth nor an agreement between implementations. V2 (against the paper) and V1 (against the generator) are also not in the list.
Facts for the fix: planted truth is defined under B2. AN:225 already calls it "data with a planted, known effect". 2.5 (EA:245-248) says the plant range "is a description, not a test".

### S26 — CONFIRMED
Reviewer's claim: what "frozen" covers is said differently in the error analysis and in the README's map.
Text: EA:17-20: each arm keeps `mistakes.md`, `plan.md`, `results/claims.jsonl` and `logs/`, "frozen by a git tag … or by a commit". RD:97: "`src/` (its code), `answers/` and `results/` … are the frozen parts, with the hashes of `provenance/FREEZE.md`; also `plan.md`, `mistakes.md` and `logs/`". RD:29-30: "frozen means fixed by a git tag or commit, with the hash of each folder listed in `provenance/FREEZE.md`".
Why this verdict: three scopes are in use.
Facts for the fix:
- The tag or commit freezes the whole arm tree.
- `prereg_check.py:97-108` verifies only `answers/` (equal to the reference, no untracked files); this is the lock behind V17.
- `build_repo.py:83-90, 210-222` hashes `answers`, `src` and `results` per arm into `freeze_manifest.csv` / `FREEZE.md`.
- Transcripts are redacted in the handed-in tree and "no longer hash to the tag" (`build_repo.py:424-425`).
- The R arms are frozen by `r_freeze/SHA256SUMS` (answers only).
- E27: C's claims log has two lines edited in place before the freeze.

## Not checked
- B1, B3: I did not re-run any pairing or regeneration check. The "231 ids" read is my own and not stored.
- B4: no per-dataset timing for A1–A3 is in the sources I read; the A reports and `runs.jsonl` give only whole-run time. Whether multithreaded BART in A2 and A3 is bitwise reproducible was not tested.
- B6: the GitHub activity record was not checked against GitHub; I rely on the description in `notes.md:630-646`.
- S17: for several V rows I did not open the notes section to confirm what the row's source says; the table lists what the row itself names.
- S19, S21: I did not re-read the arms' audit reports in full. Counts of findings per disposition come from `notes.md` and the audits' headings.
- S23: the crashed test run could not be identified from the sources.
- S24: causes for E18, E22, E33 and E47 are not traced; I did not open `notes.md` near each row to read every cause sentence in full.
- I did not use the files added today, as instructed.
`````
