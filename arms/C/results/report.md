# SATT, 95% intervals and ITEs for the 231 measurement files: report

Spec: `docs/specs/2026-11-17-satt-aipw-design.md` with Amendments 1–3. Choices: `plan.md`. Every number below has a
line in `results/claims.jsonl` (id in brackets) and comes from the file named there. Agent: `claude-opus-5-5`.

## Method
- **Estimator** (`src/aipw.py`, shared by every run): cross-fitted AIPW for the ATT, 5 folds stratified on `z`;
  boosted trees (sklearn `HistGradientBoosting*`, fixed settings, never tuned) for the propensity ê and the control
  outcome μ₀; ê clipped to [0.01, 0.99], no unit dropped; Wald interval θ̂ ± 1.96·SE from the ATT influence function.
- **ITEs**: μ̂₁(x) − μ̂₀(x), out-of-fold. They are **predictions of the conditional mean effect** given x, used as the
  predictor of each unit's y(1) − y(0); the realised individual effect is not identified (Amendment 3.4).
- **Validation before touching the measurement files**: a semi-synthetic plant on the 77 dev files (real X and z;
  control surface from a random forest fitted on the real controls, plus resampled out-of-bag residuals; 4 effect shapes
  × 2 sizes × 3 draws), and a control-only placebo (true SATT = 0, 3 draws), against a falsifier fixed in advance.
- **Independent implementation**: `gpt-6.1-terra` wrote its own code from the spec and ran it on the real dev files.
  It coincides with mine bit for bit in 76 of 77 files [C017]; no file differs by more than 1.5 SE [C016], the
  mean standardised difference is 0.0002 [C018] and the median SE ratio is 1.0000 [C019]. This shows the code follows the spec; it does not test the spec's own
  choices, which both implementations share.

## Gate (decision 12, Amendment 1): PASS [C020]
Pooled over 231 runs per cell; fails if coverage < 0.90 anywhere or |bias| > 0.1 SD(y(0)) in a plant cell.

| Cell | Coverage | Claim |
|---|---|---|
| constant, 0.25 | 0.931 | C027 |
| constant, 1.0 | 0.900 | C021 |
| linear, 0.25 | 0.935 | C028 |
| linear, 1.0 | 0.970 | C029 |
| threshold, 0.25 | 0.944 | C030 |
| threshold, 1.0 | 0.970 | C031 |
| propensity, 0.25 | 0.961 | C032 |
| propensity, 1.0 | 0.987 | C033 |
| placebo | 0.961 | C022 |

The largest |bias| is 0.0015 SD(y(0)) [C023] and the RMSE is at most 0.0199 SD(y(0)) [C034]. **The constant-effect cell at size 1.0 passes by one run** (208 of 231) [C021]: with a constant effect the
interval has no conservative margin, and coverage there sits near 90–93%, below the nominal 95%. With heterogeneous
effects coverage ranges from 0.935 to 0.987; two of those cells are below the nominal 95%, linear 0.25
(0.935) and threshold 0.25 (0.944) [C044]. Full table: `results/06_gate.csv`
(`src/06_gate.py`).

## Measurement answers
- All 231 files answered; the format checks of `TASK.md` pass (`results/09_validate.txt`) [C035]. A rerun reproduces
  every answer file byte for byte [C036].
- Estimates range from −1.14 to 9.73 in each file's outcome units [C037, C042]; every interval excludes 0
  [C038, C043].
- Overlap: 42 files have some clipped propensities, all at the lower bound (the largest unclipped ê is 0.976), so no
  treated unit has ê > 0.99 and no file is labelled `limited_overlap` [C039].
- The mean ITE over the treated differs from θ̂ by a median of 0.34 SE [C041]; this is a diagnostic, not an error.

## Flagged files (decision 11): 33 of 231 [C040]
A file is flagged when a summary falls outside the range of the 77 dev files (`results/08_dev_vs_measure.csv`). Their
answers are given; the plant says less about them.
- Treated share or clipping outside the dev range: 2840ada2ae, 4bedade935, 5851a83b5d, 7961f47ae4, 7b9a38e827,
  e5ff7a8bf9, ec5bef89fd.
- Outcome level (mean of y) outside: 1ee630ed64, 453151be59, 670fa2ab91, 83a034dcc2, b17f45509d, cee529117b.
- Outcome spread (SD of y, overall or among treated) outside: 1e489c243e, 448e8d2407, 5412fe1563, 7acb153b16,
  be5a367424, c8cc052c97, ec3c7ab503, ed5edb0103.
- Propensity quantiles among the treated outside: 0ed5d826a4, 5a2e571d42, 6fdcb5ab46, 8cbc748c31, 8cbec6a45f,
  8d396e4741, a3377ee903, a374f4966a, a42064739a, af13f9cdca, b679c5b1eb, f2153ed83c.

## Limitations
- **The plant is mine.** Real X and z, a control surface fitted on real data and a different model family reduce, but
  do not remove, the risk that the plant is easier than the real files.
- **Calibration is below nominal for constant effects** and only just meets the 90% falsifier; with heterogeneous
  effects coverage ranges from 0.935 to 0.987, below the nominal 95% in linear 0.25 (0.935) and threshold 0.25
  (0.944) [C044]. The outside review's finding on the SATT variance (finding 1) was rejected by
  Ludovico and is not addressed.
- **Assumptions:** no unmeasured confounding (given by `TASK.md`), overlap for the treated, independent units and
  Wald regularity (Amendment 3.1). Only overlap is partly checked. No causal claim is made beyond the SATT under these
  conditions.
- **ITEs are a by-product**, not tuned for accuracy, and estimate conditional means, not realised individual effects.
