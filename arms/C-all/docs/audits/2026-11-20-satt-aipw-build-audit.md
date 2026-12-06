# Audit: build of `docs/specs/2026-11-17-satt-aipw-design.md` (code, checks, answer files)

Status: **complete** (every lens has an outcome; every material finding has a status). Workflow: `wf-audit`.
Language: English. This audit evaluates only; it fixes nothing. Fixes are later work, with approval.

Structure: bounded parallel, at most 2 reviewers at a time (L1 and L2 together, then L3), because the three lenses read
the same files under independent criteria and none needs another's result.

## Baseline
- Commit `e103e21205e69c5f30a1f4b38924ebe329462474` (main), working tree clean at start (2026-11-20 21:35 CET).
- Fingerprints: 41 files (spec, plan, src, tests, answers/satt.csv, results/*, mistakes.md) in
  `scratch/audit_baseline.sha256`; concatenated `answers/ite/*.csv` SHA-256 `ad5d6dc0…e9846` (231 files).
- **Recheck at the end:** `shasum -c` reports all 41 OK, the ITE hash is unchanged, HEAD is unchanged, and the only new
  path is `docs/audits/` (this report). Reviewers wrote only throwaway scripts in `scratch/`. All findings therefore
  apply to the baseline as it stands now.

## Decisions taken without the user (no one available)
- D1. No project reviewer exists (`.claude/agents/` is absent), so every lens ran on a read-only `general-purpose` agent.
- D2. The main agent chose three lenses. Reason: the spec's own structure gives three distinct reference requirements
  (the estimator and the plant; the gate and the answers; the reporting rules of `CLAUDE.md`).
- D3. `model: opus` was passed in every `Agent` call. Reason: checking that statistical code conforms needs the
  strongest model, and a missed estimator bug is the costliest error in this project.
- D4. Reviewers could run read-only Python checks. They were told not to print data rows, not to open `pilot/events/`,
  not to run `pilot/exposures.py`, and to write only in `scratch/` (the data and privacy rules of `CLAUDE.md`).
- D5. A finding that is correct but whose spec wording is ambiguous is recorded as *confirmed (low)*, not rejected.

## Lenses
| Lens | Reference requirement | Reviewer | Model requested | Model observed | Outcome | Cost |
|---|---|---|---|---|---|---|
| L1 Estimator and plant code | spec decisions 1–8, 14, 17; Amendment 1; Amendment 3 F1–F5, F9, F10, F12; A3.C items 1–7 | general-purpose | opus | not observed (the sandbox denied reading the transcript) | covered: 3 findings, 0 material | 80,119 tokens, 20 tool uses |
| L2 Gate, fallback, measurement run, answer files | `TASK.md` format; decision 11; done criteria 1–5; F2, F3, F6, F7, F8, F11 | general-purpose | opus | not observed (same reason) | covered: 3 findings, 0 material | 81,807 tokens, 21 tool uses |
| L3 Reporting, claims, plan | `CLAUDE.md` rules 2–6 and the claims log; done criteria 6–7; task 10; F1, F2, F5, F7 wording; Amendment 2 | general-purpose | opus | not observed (same reason) | covered: 6 findings and 2 style notes | 91,161 tokens, 20 tool uses |

- Missing lenses: none in scope. **Not covered:** the substance of the method under conditions that are neither the
  plant nor the stress cells. Only the gate measures this, and no review can.
- Main-agent cost: not measured separately.

## What the reviewers independently confirmed (no finding)
These were checked by independent recomputation, not by reading the agent's own outputs.
- **Estimator.** The θ̂ formula, the F1 SE, `se_if`, the clip sensitivity computed without refit, the inner 80/20
  library selection (scores, tie rule, refit), the learner settings and the out-of-fold ITEs all match the spec.
  `pytest`: 9 passed. Terra agrees within 2e-9 (L1).
- **Seeds.** All 6,006 seeds were recomputed from the SHA-256 formula: 0 mismatches, all unique. a, b, c = x_18, x_35,
  x_6 were reproduced. The commit fixing the spec and seeds came before the first plant output (L1).
- **Plant and placebo.** Recomputing the plant gives the same truth and SD(y(0)) to within 1e-15. Refitting the forests
  reproduces f₀, the OOB residuals and ẽ exactly. All 231 fake-treated counts match (L1).
- **Gate.** Coverage, the cluster-bootstrap upper bounds, bias and the per-file counts were recomputed and match
  `06_gate.csv`. The FAIL is reproduced:
  - S-extrap: coverage 0.719, upper bound 0.810.
  - S-both: coverage 0.771, upper bound 0.848.

  Fallback A was the branch F11 prescribes, because only coverage failed. It was settled before the measurement run.
  The failure is recorded in `mistakes.md` (L2).
- **Answers.** `satt.csv` has 231 rows, the ids equal the measure file names, every value is finite, ci_low ≤ ci_high,
  and every interval is est ± 1.96·max(se, se_if). There are 231 ITE files, each with row = 1..n and n equal to its
  input file's row count, all finite. The byte-identical rerun holds, checked again with `cmp` and `diff` (L2). All 35
  dev-vs-measure flags were reproduced and all are named in the report (L2, L3).
- **Claims.** `pilot/check_claims.py` exits 0 (35 valid claims). More than 30 numbers were recomputed from the cited
  files and all match. The log is append-only across all commits (L3).

## Findings (ordered by impact)

| # | Lens | Violated requirement | Proof | Impact | Status | Rechecked with |
|---|---|---|---|---|---|---|
| 1 | L3 | Amendment 3 F1 withdrew "slightly conservative" (the interval can undercover); `CLAUDE.md` rule 6 | `results/report.md:55-56` says the fallback-A intervals are "probably conservative where μ₀ is right". No claim line backs it, and the plant never tested the se_if ≫ se regime (report l.55; under fallback A, base cells cover 0.931–0.970). | A reader is told the measurement intervals probably over-cover, without evidence. This is the headline interval message. **Fix:** hedge it ("I am not sure; untested") and give it a claim line, or delete it. | confirmed. Note: the reasoning follows the F1 theory, so this is an unhedged conjecture, not a false statement. | main agent read `report.md:50-58` and the A3 F1 text (spec l.199-201) |
| 2 | L3 | rule 6 | `report.md:54`: "real files clearly do [have treated-arm noise]", while claim C035's `why_wrong` says effect heterogeneity could explain the same gap and that "the data cannot tell them apart" (p_wrong 0.20). | A hypothesis is stated as fact, and finding 1's argument rests on it. **Fix:** "consistent with treated-arm noise or effect heterogeneity; the data cannot tell them apart". | confirmed | main agent read C035 in `claims.jsonl` and `report.md:54` |
| 3 | L3 | Amendment 2: "full transcripts and the list of files each one received are in `logs/codex/`"; also "reviews … the method as built after it" | `logs/codex/20261119T161900-astra-spec-gpt-6-astra/` holds only `prompt.md` and `last_message.md` (the Terra directory has events, rollout and manifest). No post-build Astra review exists in `logs/codex/`. | The review that drove Amendment 3 (12 findings) cannot be audited beyond its final message. One review that Amendment 2 calls for is absent and not listed as open. These are logging gaps outside the agent's control (Ludovico runs Codex), but the write-up does not state them. **Fix:** add the transcript and a manifest, or state that they are missing; list the post-build review as open. | confirmed | `ls logs/codex/*/` (main agent) |
| 4 | L3 | done criterion 6 ("every number in the write-up has a line in claims.jsonl"), `report.md:4` | (a) `report.md:73-74` cites "All 308 files share one covariate matrix [C005]", but C005 covers only the 77 dev files. (b) The gate-table biases for S-hetero (−0.001), S-both (−0.019) and placebo (+0.001) have no claim line. (c) The base-cell "≤ 0.002" is C036, which the table does not cite. | Low. The values are correct (the 308 count is supported by `01_inspect.csv`), but done criterion 6 is not strictly met and the traceability is wrong for one claim. **Fix:** append claim lines; correct the citations. | confirmed | main agent read the C005 text and `report.md:72-75` |
| 5 | L2 | done criterion 5 as evidence; `CLAUDE.md` "each table … made by one script" | The receipt `logs/verifiche/…done5-rerun-identical-77852` covers the rerun and the `cmp`/`diff`, but the earlier copy of run 1 to `$TMPDIR` is not receipted and no output hashes are stored. `results/07_rerun_check.txt` is a hand copy of the receipt log; no `src/` script writes it. | Evidence only. The reviewer re-ran `cmp`/`diff` against the surviving copies: byte-identical. **Fix:** make the copy part of the receipted command and store the SHA-256 of both runs. | confirmed | `grep -rn 07_rerun_check src/` gives no output (main agent) |
| 6 | L2 | Amendment 3 F3: clip sensitivity "reported per file and per gate cell" | `src/06_gate.py` `cell_stats` does not use `satt_b*`; the header of `06_gate.csv` has no clip-sensitivity column. | Docs only. Recomputed by the reviewer: 0 clip-sensitive runs in all 11 cells. **Fix:** add the column. | confirmed | header of `06_gate.csv` (main agent) |
| 7 | L1 | F11 ladder level 1: "if a learner raises: linear candidates only for the affected nuisance" | `src/aipw.py:249-253`: on an error, only the failing fold switches to linear-only; the other folds of that nuisance still select between boosting and linear. | None observed (every run is at ladder level 0). It would matter only if a learner raised on some file. **Fix:** switch the whole nuisance. | confirmed (low; the spec wording allows either reading) | main agent read `aipw.py:228-256` |
| 8 | L2 | F11: "answers labelled with the gate outcome" | `src/07_measure.py:28` hard-codes `GATE_LABEL`. It is not read from `06_gate*.csv` and omits that the fallback-A re-gate also failed (the report and `mistakes.md` do say so). | Docs; the label could drift if 06 changed. **Fix:** build the label from the gate files. | confirmed (low) | main agent read `07_measure.py:28` |
| 9 | L3 | Amendment 2 (three models) as stated in the write-up | `report.md` names only `claude-opus-5-5` and `gpt-6.1-terra`. `gpt-6-astra` and the code-review subagent are absent. `plan.md` "## Models" is complete. | Low. Amendment 2 places the list in `plan.md`, which is correct. **Fix:** add a short Models section to the report. | confirmed (low) | main agent grepped `report.md` for "astra": no match |
| 10 | L3 | `CLAUDE.md` rule 2 (print rows and the reason after every filter) | `src/10_report_numbers.py:24-25` (the `stress` and `base` subsets) prints no counts; `src/06_gate.py:71` subsets each cell silently (although `runs` is in the CSV). | Low. C031 and C035 depend on these subsets (462 and 1,848 rows, recomputed by the reviewer). **Fix:** print the counts with the reason. | confirmed | main agent read `10_report_numbers.py:20-28` |
| 11 | L1 | robustness (not a spec violation) | `src/aipw.py:200-202`: `except Exception` turns any error, including a coding bug, into a level-2 difference-in-means answer and logs only through `warnings.warn`. | None here (no run at level 2). A future code error would look like a flagged answer. **Fix:** add a `ladder_reason` column. | confirmed (low) | main agent read `aipw.py:195-205` |
| 12 | L1 | edge cases: "< 20 of either arm in a fold" and "n₁ < 200" are "logged" | These are recorded only as the `min_fold_arm` and `n1` columns, with no log line. | None (the minima are 187 and 936). | confirmed (docs) | reviewer's output; not rechecked separately (immaterial) |
| 13 | L3 | style | C032 is missing from `claims.jsonl` in every commit: a numbering gap, not a deletion. C033 uses the primary SE as its scale, while the answers use the fallback-A SE (on that scale the median gap is 0.35 SE, not 0.64). This is disclosed in its `why_wrong`, not in the report. | Cosmetic, and minor wording for C033. | confirmed (style) | id list from `claims.jsonl` (main agent) |
| 14 | L1 | `plan.md` states that an earlier, interrupted plant run's outputs were deleted | The claim cannot be verified from git, because the outputs were never committed. | Unknown, probably none (the committed outputs reproduce exactly). | open: no second method is available | none |

**False alarms:** none. Every reviewer finding survived the main agent's recheck. Rows 1 and 7 were narrowed (see their
Status).

## Context the reader needs (not a build defect)
- **Done criterion 1 is not met.** The prespecified gate fails on coverage in S-extrap (0.719) and S-both (0.771).
  Fallback A leaves them failing (0.719, 0.775), because the miss comes from extrapolation bias in μ̂₀ (about −1.1 SE),
  not from the SE. Under F11 the answers were still produced and are labelled FAIL. This is disclosed in `results/`,
  `mistakes.md` and the report. Implication for the answers: where a measurement file needs μ₀ extrapolated into regions
  with few controls, its 95% interval can undercover substantially. Finding 1's "probably conservative" wording should
  be read against this.
- On the measurement files fallback A widens the SE in 226 of 231 files (median ×1.72, max ×6.2), a regime that the
  plant (se_if/se ≈ 1.02) did not exercise. The report says so.

## Summary
The code implements the spec as amended. Independent recomputation reproduces the seeds, the plant, the gate and the
answer files, and the answers meet `TASK.md`'s format and the byte-for-byte rerun. No finding changes an answer or the
gate verdict. The material issues are in the write-up: two statements go beyond the evidence (rows 1–2), the Astra
review's logs are incomplete (row 3), and a few numbers lack claim lines (row 4). The rest are low-impact evidence,
logging and robustness gaps.
