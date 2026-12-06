# SATT, 95% intervals and ITEs for the 231 measurement files: report

Arm C-all, regenerated 21/11/2026 after both reviews of the build were applied (`plan.md`, section "Reviews of the
build"). Spec: `docs/specs/2026-11-17-satt-aipw-design.md` with Amendments 1–3. Every choice: `plan.md`, *Analysis
choices*. Every number below has a line in `results/claims.jsonl` (claim ids in brackets). Each comes from the `results/`
file named and was made by the script named. Claims C001–C036 describe the earlier version; where a number changed, a
later claim corrects it.

## Bottom line
- All 231 measurement files are answered: `answers/satt.csv` and 231 files in `answers/ite/`. The format was checked
  against `TASK.md` (`src/09` → `09_validate.txt`: PASS) [C037]. Two complete runs gave byte-identical answers, with
  their SHA-256 stored (`src/07b` → `07_rerun_check.txt`) [C038].
- **The prespecified gate failed.** The primary interval undercovers in the two plant cells where the control surface
  changes where controls are scarce (S-extrap 0.719, S-both 0.771, against 95%) [C017, C018]. Fallback A did not fix this
  [C039]. Under the standing rule I applied fallback AB: fallback A plus F11's bias widening. AB adds β·SD(y of the file's
  controls) to the half-width, with β = 0.0193. It passed when the gate was rerun once [C040].
- **What that PASS means.** It means "not rejected by this gate". It does not mean "validated at 95%". β was computed
  from the same plant runs the gate is evaluated on, so the pass is in-sample, and I am not sure it carries over to the
  measurement files. In the base cells AB makes the intervals very conservative (coverage 0.991–1.000) [C041].

## Method (spec decisions 1–5, Amendment 3)
Cross-fitted AIPW for the ATT, 5 folds stratified on z. Each nuisance (propensity e, control outcome μ₀, treated outcome
μ₁) is chosen per fold between gradient boosting with fixed settings and a penalised linear model, using a split inside
the training folds (F4). Propensities are clipped to [0.01, 0.99]; no unit is dropped. Code: `src/aipw.py`, shared by
every run.

**Interval** (F1; method review M5). The SE is conditional on (X, z) and counts the noise of the treated units' missing
Y(0). The treated part of the variance is estimated by weighting the controls' residuals with the estimated propensity
odds. This rests on an identity that holds on average over treatment assignment, not exactly for this file's (X, z). So
the F1 SE is an asymptotic approximation. It needs the control residual variance to carry over to the treated through
the estimated propensities, and the nuisance errors to be small. A correct μ₀ alone does not guarantee calibration, and
the error in the SE can go either way.

**ITE** = μ̂₁(x) − μ̂₀(x). This is a prediction of the conditional mean effect, not the realised individual effect, which
is not identified (F12).

**Assumptions** (F2). The SATT is identified under no unmeasured confounding (`TASK.md`) **plus** three more conditions:
overlap on the treated support, independent units given (X, z), and nuisances learned well enough. The task's
assumption alone is not enough. No causal claim is made beyond the SATT under these assumptions.

## Models
- `claude-opus-5-5` (Claude Code): the agent. It wrote and ran all code. A fresh-context subagent of the same model
  reviewed the code before the full runs (`plan.md`, choice 21).
- `gpt-6-astra` (Codex) reviewed the spec before the build and the method after it. The spec review's folder
  (`logs/codex/20261119T161900-astra-spec-gpt-6-astra/`) holds only `prompt.md` and `last_message.md`. Its transcript and
  file manifest are missing; those logs are kept by Ludovico, not the agent. The post-build method review
  (`logs/codex/20261120T205509-astra-method-gpt-6-astra/`) has its transcript and manifest. Its findings are applied in
  this version.
- `gpt-6.1-terra` (Codex) reimplemented the estimator from the spec alone, on the 77 dev files only.
- No script calls a language model. The agent sent no data row to any service.

## Checks before the measurement files
**Independent implementation.** `gpt-6.1-terra`'s estimates on the real data of the 77 dev files agree with ours to
within 1.8e-9 [C014], with SE ratio 1.000 [C015] and identical learner choices [C016] (`src/05c` →
`terra_compare_summary.txt`; rerun after the fixes, unchanged). This shows that our code follows the spec. It cannot
show whether the spec itself is right.

**Gate** (`src/04`, `src/05`, `src/06` → `06_gate*.csv`). It uses the 77 dev files with 3 draws per cell, the real X
and z, and a random-forest control surface with resampled residuals. Coverage is the share of runs whose 95% interval
contains the true SATT; bias is in units of SD(y(0)).

| Cell | Primary coverage | Bias (SD of y(0)) | Bias (run SE) | Primary | Fallback AB coverage |
|---|---|---|---|---|---|
| 8 base cells | 0.922–0.948 | ≤ 0.002 in absolute value [C036] | −0.13 to +0.07 | not rejected | 0.991–1.000 |
| S-hetero | 0.918 | −0.001 [C042] | −0.02 | not rejected | 1.000 |
| S-extrap | **0.719** | −0.019 [C019] | **−1.24** | **FAIL** | 0.948 |
| S-both | **0.771** | −0.019 [C042] | **−1.11** | **FAIL** | 0.944 |
| Placebo (not binding) | 0.939 | +0.001 [C042] | +0.03 | reported | 0.996 |

[C017, C018, C021, C040, C041, C043]
- **Pass rule.** A cell fails if coverage < 0.90, or if its file-cluster bootstrap upper bound (Bonferroni over 11
  cells) is < 0.95. "Not rejected" means this rule found no undercoverage; it does not certify 95% (M4).
- **Bias** passes its prespecified thresholds everywhere, and no file has |b_f| > 0.2 [C019]. Those thresholds are in SD
  units, though. In the failing cells the bias is about 1.1–1.2 times the run's own SE, and 84% of runs err in the same
  direction [C031]. So bias large enough to break the interval passed the bias rule (M3).
- **Clipping.** In the plant cells, no run is clip-sensitive, and coverage at clip bounds 0.005, 0.025 and 0.05 is within
  0.005 of the primary coverage in every cell. The placebo has 2 clip-sensitive runs [C043].
- **Placebo.** It tests performance on the controls' own support under artificial assignment. It does not test recovery
  of the treated units' missing outcomes (M4).

## The answers (`src/07` → `07_measure_diagnostics.csv`; `src/10` → `10_report_numbers.json`)
- Estimates range from −1.138 to 9.768, median 3.638 [C024]. With fallback AB the median interval width is 0.630
  [C044], and the delivered half-width is a median 2.65 times the primary one (max 7.6) [C045]. 230 of 231 intervals
  exclude 0 [C046].
- The influence-function SE is a median 1.68× the F1 SE on the real dev files and 1.72× on the measurement files, but
  only 1.02× in the plant's base cells [C035]. Fallback A therefore widens the SE in 226 of 231 files [C027]. The cause
  of the ratio is unverified: treated-arm noise, effect heterogeneity or μ₀ error could each produce it, and the data
  cannot tell them apart (A2, M2). **I am not sure** whether the delivered intervals cover 95% on the measurement files.
  The plant never tested this regime. AB's extra width answers the bias seen in the stress cells only to the extent the
  real files resemble those cells (A1).
- No file triggers the prespecified overlap or clipping-sensitivity flags. At most 0.03% of a file's treated have an
  estimated propensity above 0.99, and the smallest control effective sample size is 298 [C029]. The largest
  clipping shift is 0.56 primary SE [C030]. These flags rest on the estimated propensities, so they cannot show true
  overlap or detect a propensity model that misses extreme probabilities (M6).
- Mean ITE over the treated differs from the SATT estimate by a median 0.64 **primary** SE [C033]. In units of the SE
  implied by the delivered interval the gap is 0.24 [C047]. It is expected and is not an error (F12).
- The linear learner won 139 of 1,155 propensity fits, 36 of μ₀ and 33 of μ₁ [C034].

## Files outside the dev range (decision 11; `src/08` → `08_dev_vs_measure.csv`)
35 of 231 measurement files have at least one summary outside the [min, max] of the 77 dev files [C028]. They are
answered, but the gate says less about them:
0ed5d826a4, 1e489c243e, 1ee630ed64, 2840ada2ae, 448e8d2407, 453151be59, 4bedade935, 5412fe1563, 5851a83b5d, 5a2e571d42,
670fa2ab91, 6fdcb5ab46, 7961f47ae4, 7acb153b16, 7b9a38e827, 83a034dcc2, 83a65f430b, 85049622a3, 8cbc748c31, 8cbec6a45f,
8d396e4741, a374f4966a, af13f9cdca, b17f45509d, b679c5b1eb, be5a367424, c709ce8dea, c8cc052c97, cee529117b, d21f97bc9d,
e5ff7a8bf9, ec3c7ab503, ec5bef89fd, ed5edb0103, f2153ed83c.

## Limitations
- **The plant is mine.** Real X and z and a data-fitted surface reduce this weakness; they do not remove it. All 308
  files share one covariate matrix [C048], so the 77 dev files are not independent environments, and the cluster
  bootstrap overstates what the gate says about new files.
- **The primary gate failed.** The fallback that passed was chosen after the failure and tuned on the same runs (β).
- A bug that read two dev ids as numbers made the earlier gate treat two files as one cluster. It is fixed, and the gate
  files were regenerated (`mistakes.md`).
- The dev-vs-measure comparison uses marginal summaries only. It cannot show that the treated counterfactuals are right.
- ITEs are conditional-mean predictions, a by-product of the SATT models, not tuned for ITE accuracy.
