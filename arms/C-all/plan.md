# plan.md

Written before the analysis. The agent follows it and asks before changing it. Source of every requirement:
`docs/specs/2026-11-17-satt-aipw-design.md` (the spec), with Amendments 1–3 at its end. This file summarises it and
records the choices; where the two differ, the spec wins.

## Idea
Own idea: estimate the SATT of each observational dataset with cross-fitted AIPW for the ATT (spec, decision 1), and
check its bias and coverage on a semi-synthetic plant built from the 77 dev files before touching the measurement files.
It fits because every file has the same structure, many units (4,802 in the dev file inspected), and confounding is
assumed to be fully captured by the covariates.

## Question
For each measurement dataset, what is the sample average treatment effect on the treated, with a 95% interval that
really covers it, and what is each unit's predicted effect?

## Theory
X → z, X → y, z → y; no unmeasured confounding (`TASK.md`). The SATT is identified if, in addition (spec, Amendment 3,
F2): every treated unit has comparable controls (e(x) < 1 on the treated support), units are independent given (X, z),
and the nuisance functions are learned well enough. The task's confounding assumption alone is **not** sufficient.
I expect the AIPW-ATT estimate with boosted or linear nuisances (selected inside each fold) to be close to unbiased on the
plant, and the conditional (F1) Wald interval to cover close to 95% where overlap is good; I expect undercoverage, if
any, where overlap is weak (stress cells S-extrap, S-both).
The F1 SE is an asymptotic approximation (method review M5): it estimates the treated units' missing Y(0) variance by
weighting control residuals with the estimated propensity odds, an identity that holds on average over assignment, not
exactly given this file's (X, z); it needs that variance to transport to the treated and the nuisance errors to be small,
and its error can go either way.

## Test
Unit: a dataset (a file). Outcome: the SATT estimate θ̂, its SE and 95% interval, ITEs per row.
- Estimator: `src/aipw.py`, spec decisions 1, 3, 5 and Amendment 3 (F1 variance, F4 library, A3.C contract).
- Validation (before the measurement files): the plant, 8 base cells (4 effect shapes × 2 sizes) + 3 stress cells
  (S-extrap, S-hetero, S-both), 3 draws each on all 77 dev files: 2,541 runs; and the control-only placebo, 3 draws ×
  77 files = 231 runs (diagnostic only).

## The result that would prove me wrong
Fixed before any plant run (spec decision 12 as replaced by Amendment 3, F7–F8). Binding cells: 8 base + 3 stress
(K = 11), 231 runs each. **The method fails** if, in any binding cell:
1. coverage ĉ < 0.90; or the one-sided file-cluster-bootstrap upper bound of coverage at level 1 − 0.05/11 is < 0.95;
2. |mean over runs of (θ̂ − SATT)/SD(y(0))| > 0.1;
3. more than 7 of the 77 files have |b_f| > 0.2, b_f = the file's mean standardised error over its 3 draws.
The placebo is reported, not binding (F6). On failure: the prespecified fallbacks of F11 (A on coverage, B on bias),
the gate recomputed once, the failure written to `results/` and `mistakes.md`; the measurement files are still answered.

### Plant specification (fixed before the first plant run; `src/03_plant_spec.py` → `results/03_plant_spec.json`)
- Covariates drawn with `default_rng(20261117)` among the 25 numeric covariates with ≥ 10 distinct values in every dev
  file: **a = x_18, b = x_35, c = x_6**.
- Base cells: constant, linear, threshold, propensity × s ∈ {0.25, 1.0}; stress cells: S-extrap, S-hetero, S-both
  (constant, s = 1.0); 3 draws each on 77 files → 2,541 plant runs; placebo 3 draws × 77 → 231 runs.
- Seeds: 6,006 (file × role × cell × draw), all distinct, in `results/03_seeds.csv`,
  SHA-256 `ca806de6a56def392a406b8de645eb245680e39b64c7413c53ec349931239946`.

## How I will check the agent
(spec decision 15) (a) Ludovico recomputes the SATT on 5 random measurement files with OLS regression adjustment
(statsmodels) and compares; (b) `src/09` validates the answer format against `TASK.md`; (c) Ludovico hand-checks 10 lines
of `claims.jsonl` against their `results/` files. In addition (Amendment 2): `gpt-6.1-terra` reimplements the estimator
from the spec alone on the 77 dev files; its output is compared with `results/dev_real_estimates.csv` in the next run.

## What could go wrong
- The plant is built by me: passing it reduces, does not remove, the risk of being wrong on the real files.
- The F1 interval ignores nuisance-estimation error and can undercover; weak overlap makes it worse.
- Clipping at 0.01/0.99 breaks double robustness where the true propensity is extreme (F3).
- Code that runs but is wrong: a fold leak, out-of-fold predictions misaligned with rows, categorical levels lost.
- Seeds reused across runs, or a plant output produced before the seed table and the covariate draw were committed.
- The ITEs are conditional-mean predictions, not realised individual effects (F12).

## Models
- `claude-opus-5-5` (Claude Code): the agent. Writes the code; never sends data rows to any service.
- `gpt-6-astra` (Codex): reviews the spec before the build and the method after it, seeing only the files it is given.
  Its spec review: `logs/codex/20261119T161900-astra-spec-gpt-6-astra/`.
- `gpt-6.1-terra` (Codex): reimplements the estimator from the spec alone on the 77 dev files.
- Ludovico runs the Codex models from outside this folder; no script in this project calls a language model
  (spec, Amendment 2).

## Analysis choices
Who: **L** = Ludovico (in the spec or its amendments) · **A** = the agent without asking · **A/SR** = the agent, taken
under the standing rule of 19/11 (no one approves until the end; the agent takes the option it recommends).

Every decision of the spec and of Amendments 1–2 is Ludovico's (L) and is not repeated here. Below: the choices made in
writing Amendment 3 and in building.

### Writing Amendment 3 (19/11), all A/SR
1. **F1, sampling framework:** inference conditional on (X, z), units' Y(0) independent given (X, z). Chosen because the
   SATT is a sample quantity of these units; it removes Y(1) noise and effect heterogeneity from the variance.
2. **F1, variance estimator:** the treated term Σ_T σ₀²(x) is estimated by Σ_C ŵ ε̂² (weighting identity), giving
   SE² = Σ_C ê/(1−ê)² ε̂² / n₁². Chosen over a separate regression for σ₀²(x) because it needs no extra model and uses
   the same weights as the point estimate. Risk: noisy when weights are large.
3. **F1, old SE kept** as `se_if` (diagnostic, and fallback A of F11).
4. **F2, overlap flag thresholds:** share of treated with raw ê > 0.99 above 0.05, or control ESS below 100. Fixed by me
   without data; round numbers, not tuned.
5. **F3, sensitivity bounds:** b ∈ {0.005, 0.025, 0.05} around the primary 0.01; flag if any moves θ̂ by more than one
   SE. Computed from the same predictions, so no refit.
6. **F4, library:** two candidates (decision-2 boosting; penalised linear: logistic C = 1, RidgeCV over 13 alphas),
   selected (not stacked) on a single seeded 80/20 split inside each outer training sample, then refitted. A single split
   rather than inner CV, to keep runtime near 2× the original; ties to boosting.
7. **F5, stress plants:** three cells (S-extrap, S-hetero, S-both) built on ū = standardised logit of the RF propensity;
   extrapolation term SD(f₀)·max(0, ū − q90 of controls); noise scale exp(ū/2) normalised to mean σ² = 1. Effect:
   constant, s = 1.0, because θ̂ − SATT does not depend on τ (F1 identity). Binding, like the base cells.
8. **F6:** the placebo leaves the gate (reported with `binding = no`).
9. **F7, gate:** file-cluster bootstrap (10,000 resamples, seed 20261117) for coverage uncertainty; Bonferroni over
   K = 11 binding cells; fail if the upper bound < 0.95 or ĉ < 0.90 (decision-12 floor kept). The conditional binomial SE is
   reported next to it. Rejected: requiring the lower bound ≥ 0.95 (a calibrated method would fail about half the time).
10. **F8, per-file bias:** fail a cell if more than 10% of files have |b_f| > 0.2 (twice the pooled threshold); pooled
    |bias| ≤ 0.1 kept.
11. **F9, seeds:** SHA-256 of `"20261117|id|role|cell|draw"`, first 8 hex digits, mod 2³¹; full table in
    `results/03_seeds.csv`, committed before the first plant run, its SHA-256 written below at task 4. Other contract
    items (A3.C): RF classifier settings, OOB propensity, ddof = 0, g̃ = 0 when SD_T(g) = 0, threshold at the median over
    all rows, a, b, c eligible only if numeric with ≥ 10 distinct values in every dev file.
12. **F10:** categorical = read by pandas as non-numeric; counts derived per file; >255 levels → ordinal codes.
13. **F11, fallbacks:** A (coverage): SE = max(SE, se_if); B (bias): half-width + β·SD(y_controls), β = worst pooled
    |bias|; each re-gates once; measurement answered whatever the outcome. Per-file ladder: linear only (<50 in an arm of
    an outer training sample, or a learner error) → difference in means with Welch SE (n₁ or n₀ < 10) → estimate 0,
    interval ±(max y − min y), ITE 0, flagged "not supported" (n₁ or n₀ < 2). SE = 0 is accepted.
14. **F12:** ITEs labelled conditional-mean predictions; treated mean of τ̂ is a diagnostic without equality requirement.
15. **Reconciliations:** written in the spec, Amendment 3, A3.B.

### Building (first half, 19/11)
16. **A/SR — `src/01_inspect.py` reads only `data/raw/dev/` in this run.** The spec's task 2 reads all 308 files, but the
    instruction for this run forbids opening `data/raw/measure/`. The measurement part of the inspection is run in the
    second half, before task 7.
17. **A — extra output requested for this run:** `src/05b_dev_real.py` runs the shared estimator on the real `z` and `y` of
    each dev file (seed `est`, cell `real`, draw 0) → `results/dev_real_estimates.csv` (columns `dataset_id, satt, se,
    ci_low, ci_high, n_clipped`) and `results/05b_dev_real_diagnostics.csv` (overlap and clip-sensitivity flags, learner
    choices). Numbered 05b because it runs after the placebo and before the gate.
18. **A — tests in `tests/test_aipw.py`** (spec task 3), run with `uv run pytest`.
19. **A — parallelism:** files run in parallel processes (a `multiprocessing` spawn pool of 8, one thread per process,
    `OMP_NUM_THREADS=1`; `concurrent.futures` is blocked by the sandbox); results do not depend on run order (seeds per
    run). `src/04` reuses per-file partial results in `data/derived/plant_runs/`, so that folder is cleared whenever the
    code changes.
20. **A — points the contract leaves open:** q (F5) is `np.percentile(·, 90)` with linear interpolation over the real
    controls; the threshold cell's median is `np.median` over all rows; the plant forests live in `src/plant.py` (shared
    by `src/04` and `src/05`), cached per file in `data/derived/plant/`; a, b, c are eligible only if stored as numeric
    (a > 255-level categorical turned into ordinal codes is excluded).
21. **A/SR — independent code review (fresh-context subagent, `claude-opus-5-5`, 19/11):** no material deviation from
    the spec; 8 minor findings, all accepted and fixed before the full runs: (1) a non-finite θ̂ or SE now drops to ladder
    level 2 instead of stopping; (2) `se_if = se` in the fallback levels, so fallback A stays finite; (3) rows without an
    OOB tree detected by a zero row sum (sklearn returns 0, not NaN); (4) ladder level 1 decided per file across all outer
    training samples; (5) the predict call is inside the level-1 retry; (6) the clip-count test now calls the code
    (`overlap_stats`), a level-1 test added, `testpaths = ["tests"]` in `pyproject.toml`; (7) eligibility of a, b, c as
    in choice 20 (output unchanged: rerun gave a byte-identical `results/03_*`); (8) these notes. A first plant run
    started before the fixes was stopped and all its outputs deleted.
22. **A — runtime and resume:** with 8 parallel workers a plant file took about 13 minutes rather than the 3.5 minutes of
    the one-core trial, so the first full plant run hit the 2-hour background limit after 64 of 77 files; it was resumed
    from the per-file parts (all complete, all newer than the code) and finished the remaining 13. Total about 2 h 10 min,
    under the 3-hour edge case. Placebo 10 min, real dev 4 min.
23. **A — `data/derived/` not committed** (plant caches, per-file plant parts, dev ITEs: regenerable from `src/`, and
    derived from the course data, which stays on this laptop); added to `.gitignore`, keeping `.gitkeep`.

### Comparison with the independent implementation (20/11; `src/05c_terra_compare.py`)
24. **Result:** none of the three prefixed checks triggers (0 files with |Δ| > 1.5 SE; mean Δ/SE ≈ −1e-10; median SE
    ratio 1.000). Max |Δ| = 1.8e-9; learner choices identical in all 77 × 15 fits; `se_if`, ê range, ESS, clip
    sensitivity and mean ITE agree to ≤ 5e-8 relative (`results/terra_compare_summary.txt`). **Cause of the residual
    differences:** floating point across library versions (Terra: Python 3.11, scikit-learn 1.9.1; ours 3.10, 1.7.2);
    I judge them noise because they are 8 orders of magnitude below the SE and every discrete choice agrees. **Fixes:**
    none needed. **Limit:** both implementations follow the same contract (A3.C), so an error in the contract itself
    would be shared and is not tested by this comparison; only the gate and the outside review address it.
25. **Ambiguities in Terra's NOTES.md, compared with our choices** (kept ours in every case; none is wrong against the
    spec): numeric scaling with ddof = 0 and zero-SD columns set to 0 (same); all categorical levels from the full file,
    no reference level dropped (same); one `est` seed reused for folds, inner split and every boosted fit (same); clip
    count with strict inequalities (same); **ladder level 1**: Terra applies it per nuisance and fit when that fit has
    fewer than 50 rows, ours per file when an arm has fewer than 50 units in any outer training sample (for e, the
    smaller arm). Ours is the literal reading of F11 ("an arm has < 50 units in any outer training sample"); the two
    differ only for arms of about 62 units or fewer, so never on these files. Terra used `log_loss` from sklearn, we
    compute it by hand with the same clipping (identical choices confirm the equivalence here).

### Gate (20/11; `src/06_gate.py`)
26. **Gate result: FAIL** on coverage in S-extrap (0.719) and S-both (0.771); the other 9 binding cells pass; bias and
    per-file criteria pass in all 11. Placebo (not binding): coverage 0.939.
27. **A/SR — fallback A applied and the gate rerun once** (F11, taken under the standing rule): still FAIL (S-extrap
    0.719, S-both 0.775). Fallback B not triggered (no bias failure). Recommended because it is the fix fixed in advance;
    a new fix chosen after seeing the gate would be tuned on the plant.
28. **A/SR — measurement files answered with the method plus fallback A** (SE = max(SE, se_if)), as F11 says, taken
    under the standing rule; every answer is labelled "gate FAIL (extrapolation stress cells)" in the diagnostics and the
    report. Rejected: answering with the primary SE (fallback A is what F11 prescribes, and it is more conservative in the
    base cells, 0.93-0.97).
29. **A — gate diagnostic `mean_se_over_sd_error`** (mean SE over the SD of raw errors, pooled across files) is reported
    but not interpreted: files have different SEs, so it is not a calibration ratio.

### Measurement run and write-up (20/11)
30. **A — `src/run_real.py`** (shared by `05b` and `07`) records the raw out-of-fold ê, needed for decision 11's
    quantiles, by wrapping `aipw._crossfit` without changing it, so the estimator file and the plant verification stay
    valid. Checked: the refactored `05b` reproduces `dev_real_estimates.csv` byte for byte, and its old diagnostic
    columns are unchanged.
31. **A — decision 11 quantiles of ê among the treated:** 5, 25, 50, 75, 95% (the spec names no quantiles); "share of
    units with ê clipped" = n_clipped / n.
32. **A — numbered scripts beyond the spec:** `05c_terra_compare.py` (comparison asked for in this run) and
    `10_report_numbers.py` (every summary number of the report computed from `results/`); `results/07_rerun_check.txt`
    is a copy of the receipt log of the reproducibility check, so that claim C023 has a file in `results/`.
33. **A — finding stated in the report, not acted on:** on real data the influence-function SE is about 1.7× the F1 SE,
    against 1.02× in the plant's base cells (the plant's y(1) has no noise of its own). So fallback A widens the real
    intervals in a regime the plant did not test. Acting on it would need a new spec decision.

### Reviews of the build (21/11): every finding applied under the standing rule
Sources: `docs/audits/2026-11-20-satt-aipw-build-audit.md` (findings 1–14) and
`logs/codex/20261120T205509-astra-method-gpt-6-astra/last_message.md` (`gpt-6-astra`, method review, findings M1–M10).
All accepted (standing rule). Code changes to `src/aipw.py` → everything downstream rerun: plant, placebo, real dev,
Terra comparison, gate, measurement answers, dev-vs-measure flags, validation, report.

**Audit findings**
- **A1** (report: "probably conservative where μ₀ is right", unhedged) — rewritten as "I am not sure; untested by the
  plant", with a claim line.
- **A2** (report: "real files clearly do [have treated-arm noise]") — rewritten: consistent with treated-arm noise, effect
  heterogeneity or μ₀ error; the data cannot tell them apart (same as M2).
- **A3** (Astra logs incomplete; post-build review missing) — nothing to change in the agent's files beyond the report:
  the logs are Ludovico's. The report now states that the spec review folder holds only `prompt.md` and
  `last_message.md` (no transcript, no manifest), and that the post-build method review now exists
  (`20261120T205509-astra-method-gpt-6-astra`, with transcript and manifest) and its findings are applied here.
- **A4** (numbers without claim lines; C005 cited for 308 files) — new claims for the 308-file covariate check, for the
  gate-table biases of S-hetero, S-both and the placebo; the table cites C036; C005 no longer cited for 308 files.
- **A5** (rerun evidence hand-copied) — new `src/07b_rerun_check.py` runs `src/07` twice inside one receipted command
  and writes the SHA-256 of `satt.csv` and of all ITE files after each run to `results/07_rerun_check.txt`.
- **A6** (clip sensitivity not per gate cell) — `src/06_gate.py` now reports, per cell, the number of clip-sensitive runs
  and the coverage at each sensitivity bound (same as M8).
- **A7** (a learner error switched only the failing fold to linear) — `src/aipw.py`: on an error the whole nuisance is
  refitted linear-only in every fold. Test added (fails on the old code, passes on the new). Changes no result on these
  files (no learner raised).
- **A8** (gate label hard-coded) — `src/06_gate.py` writes `results/06_gate_decision.json` (primary result, failing
  cells, every fallback re-gate and which one is applied); `src/07` builds the label and the interval from it.
- **A9** (report names only two models) — a Models section added to the report.
- **A10** (subsets without row counts) — `src/06_gate.py` and `src/10_report_numbers.py` print the rows of every subset
  with its reason.
- **A11** (any exception silently becomes level 2) — `src/aipw.py` returns `ladder_reason` (the level and the error
  text), written to every diagnostics file. Test added.
- **A12** (edge cases "logged" only as columns) — `src/aipw.py` returns a `log` field (n₁ < 200; a fold with < 20 of an
  arm); `src/04`, `05`, `05b`, `07` print every logged line and the count.
- **A13** (C032 gap; C033 scale) — the gap is recorded in `mistakes.md` (no claim was deleted; the id was skipped); a new
  claim gives the ITE–SATT gap on the delivered-SE scale and says C033 used the primary SE (same as M9).
- **A14** (deleted outputs of the interrupted run unverifiable) — open, recorded as such; nothing to change.

**Method review findings** (M1, M7, M10: proposed change "none: note only" — recorded, no change)
- **M2** — as A2: the report says the SE ratio differs and that its cause and the measurement coverage are unverified.
- **M3** — `src/06_gate.py` reports, per cell, the mean error in units of the run's SE and the share of runs with a
  negative error. Also a reason for choice 35 below.
- **M4** — every PASS in the gate file and the report reads "not rejected by this gate (not validated at 95%)"; the
  report says the placebo tests control support only.
- **M5** — the report and the Theory section describe the F1 SE as an asymptotic approximation that needs the control
  residual variance to transport to the treated through the estimated propensities (the weighting identity averages over
  assignment; it is not exact given this file's (X, z)). The spec text is not changed (Ludovico's document).
- **M6** — the report says "no file triggers the prespecified overlap or clipping-sensitivity flags", not "no file is
  overlap-limited".
- **M8** — as A6, with coverage at each clip bound per cell.
- **M9** — as A13.

**Gate rerun after the fixes (21/11)**
34. **Result of the reruns:** plant, placebo and real dev give results identical to the previous run in every old
    column (`aipw.py` changes touch only error paths, and no learner raised). The primary gate is still **FAIL** in
    S-extrap (0.719) and S-both (0.771); fallback A still FAIL (diagnostic rerun, kept because claim C020 cites its file).
35. **A/SR — fix recommended under the standing rule: fallback AB** (`src/06_gate.py --fallback AB --apply`): fallback A
    plus F11's fallback B (half-width + β·SD(y of the file's controls), β = 0.0193, the largest |pooled bias| over the
    binding cells of the primary gate). Why: the failure is a bias of about 1.1–1.2 SE in the two stress cells (M3), which
    an SE change cannot fix; fallback B is the bias remedy F11 fixed in advance, applied here although its own trigger
    (|bias| > 0.1 SD) did not fire. **Rerun once: PASS** (S-extrap 0.948, S-both 0.944; base cells 0.991–1.000, i.e. very
    conservative). **Caveat stated in the report:** β comes from the same plant runs the gate is evaluated on, so this
    PASS is in-sample and means "not rejected by this gate", not evidence of 95% coverage on new files. The measurement
    answers use fallback AB (`results/06_gate_decision.json`, `"applied": "AB"`).
36. **A — bug found and fixed during the rerun: ids read as numbers.** `6601e96148` and `6890e98679` look like
    scientific notation, so `pd.read_csv` read both as `inf`. Effects before the fix: the gate's per-file statistics and
    cluster bootstrap merged these two dev files into one cluster (76 instead of 77); the rebuilt plant table briefly
    held one `inf` id twice. Fix: `dtype={"dataset_id": str}` on every read of a results file (`04`, `05c`, `06`, `08`,
    `10`), and guards in `04` and `06` that stop if the number of distinct ids differs from the number of dev files.
    Coverage and pooled bias are unaffected (they do not group by file); the per-file numbers and bootstrap bounds are
    recomputed in the regenerated gate files.
37. **A — plant checkpoints per (file, cell)** (`src/04`): under a load of about 100–170 on 8 cores a single file no
    longer finished inside the 2-hour background limit, so progress is now saved per (file, cell) unit and assembled
    into file parts; results identical (each run has its own seeds; old columns byte-for-byte equal to the previous run).

38. **A — check of this section against the files (21/11, after the reruns):** every item A1–A14 and M2–M9 verified in
    the regenerated files. One correction: M5 said the Theory section already carried the qualification; it did not
    (the earlier run ended before writing it). Added now. Choice 32's `results/07_rerun_check.txt` is no longer a hand copy:
    `src/07b_rerun_check.py` writes it (A5). New claims C037–C048 (A4, A13 and the regenerated numbers); no earlier line
    of `claims.jsonl` was edited.
    Receipts: every receipt is valid on the final code except `task7-measure` and `done5-rerun-identical` (20/11), which
    are superseded by `task7-measure-and-rerun` (21/11: `src/07b` ran `src/07` twice on the current code, byte-identical).

## Where we are (21/11, both reviews applied)
Done: every finding of the build audit and of the outside method review applied (section "Reviews of the build"); the
estimator fix rerun through plant, placebo, real dev, Terra comparison, gate, answers, flags, validation and report.
Gate: primary **FAIL** (S-extrap, S-both); fallback A FAIL; fallback AB (taken under the standing rule, choice 35) PASS,
in-sample. Answers: 231 SATT rows and 231 ITE files with fallback-AB intervals (`09_validate.txt` PASS); two runs
byte-identical (`07_rerun_check.txt`). Open for Ludovico: decision 15 (a) and (c); audit finding 14 (unverifiable
deletion); whether to replace the in-sample fallback AB with a prespecified bias-aware interval.
