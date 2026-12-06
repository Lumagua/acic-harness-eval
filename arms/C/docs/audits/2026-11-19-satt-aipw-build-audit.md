# Audit: build of `docs/specs/2026-11-17-satt-aipw-design.md` (code, checks, answer files)

Date: 2026-11-19. Skill: `wf-audit`. Owner: main agent `claude-opus-5-5`. Status: **complete** (every lens has an
outcome; every material finding has a status). The audit evaluates only: **nothing was fixed**.
Structure: bounded parallel. The three lenses are independent reads of the same frozen baseline, with at most 2 running at a time.

## Verdict in brief
- The **answers are sound**. Two methods agree on this:
  - L1 reimplemented the estimator from the spec and reproduced it to every printed digit.
  - L2 recomputed the gate within 1e-12; the result is PASS.
  - L3 validated the format with its own script.
- None of the confirmed findings changes an estimate, an interval or an ITE.
- The build is **not "done" by its own criteria**:
  - Criterion 6 fails: the claims checker exits 1.
  - Criterion 5 has no artifact that proves it.
- The write-up **overstates calibration** in two sentences.
- The tests **do not guard cross-fitting**.

## Baseline
- Commit `8bf742b` (main), working tree clean at the start, 14 commits.
- SHA-256 of the files under review (first 12 hex):
  - spec `cc3f910b75d7` · plan.md `5024d08a56ff` · TASK.md `6ea2b23e3194` · CLAUDE.md `b008d88b79e8` · mistakes.md `0ecba73f10b1`
  - src/aipw.py `c44f4fc68e21` · src/plant.py `be2ca2e8db41` · src/01 `8fd4288390f4` · src/03 `0a708d46f36b` · src/04 `fb0bc5af3a97` · src/05 `53669d7852a4` · src/05b `c5c5f837fbb5` · src/05c `7bc2d69d1507` · src/06 `899397c3a30d` · src/07 `aeabcda2f04c` · src/08 `b29df2209b7e` · src/09 `7aae5746215d` · src/claimlog.py `ea7eaa107d82` · tests/test_aipw.py `26e7aefa5d8d`
  - results/04 `7c9bf83d9f3e` · 05 `b6ab1e9170d1` · 06_gate `99e52d9ae57b` · 07 `8100b590c06a` · 08 `459ca665ccac` · report.md `a309c2b15192` · claims.jsonl `5fd81176d0fe`
  - answers/satt.csv `e8620b00632a` · concatenation of the 231 `answers/ite/*.csv` `eb2a9f9d44ab`
- **Recheck at the end:**
  - HEAD is still `8bf742b`.
  - `git status` shows only the untracked `docs/audits/` (this report). `scratch/`, which is gitignored, holds the audit's throwaway checks: `audit_f1_zero_arm.py` and `audit_mut/`.
  - The concatenated ITE hash is unchanged.
  - **No file under review changed during the audit**, so every finding holds for the baseline.
- No one in this audit read `pilot/events/` or `.env`, and no data row was sent outside the laptop.

## Decisions taken without the user (no one was available; the recommended option was taken in each case)
- D1. **No project reviewer exists** (`.claude/agents/` is absent), so every lens used a read-only `general-purpose` reviewer with the §2 brief. Each brief gave the object, the criteria and the requirements, but not an expected verdict.
- D2. **Model:** `opus` was passed in every `Agent` call. Statistical code review needs the strongest model, and the call overrides any `model:` line.
- D3. **Lenses:** three. Privacy and data egress got no separate lens:
  - No script calls a network service.
  - L3 covered the CLAUDE.md rules.

- D4. **No lines appended to `results/claims.jsonl`.** The claims log is part of the object under audit, and an audit
  does not write to it. The numbers above restate existing results or come from the audit's own checks, and their proof
  is given in place. Ludovico decides whether audit numbers should go into the log.

## Lenses
The model was requested as `opus` in each call. I did not open the transcripts, so the `message.model` actually used was **not observed**.

| Lens | Object | Reference requirement | Reviewer | Model | Outcome |
|---|---|---|---|---|---|
| L1 Code vs spec | `src/aipw.py`, `src/plant.py`, `src/01`, `03`, `04`, `05`, `05b`, `07` | spec decisions 1–17, Amendments 1–3 (A3.2 governs), plan.md choices | general-purpose | opus asked; actual not observed | returned: 1 defect, 1 doubt, 3 notes |
| L2 Checks and gate | `tests/`, `src/05c`, `06`, `08`, `09`, their outputs, receipts, git order | spec decisions 11–13, A1, A3.2.8, A3.3, done criteria 1–7, task checks | general-purpose | opus asked; actual not observed | returned: 2 defects, 3 doubts |
| L3 Answers, write-up, rules | `answers/`, `results/report.md`, `claims.jsonl`, `plan.md`, `mistakes.md` | TASK.md format, done criteria 2–4 and 6–7, task 10, A3.1/A3.3/A3.4, CLAUDE.md rules 1–6 and the claims log | general-purpose | opus asked; actual not observed | returned: 3 defects, 4 doubts |

- **Missing lenses:** none.
- **Not covered:** a statistical review of the spec's own choices. One example is whether the decision-4 variance is conservative for the SATT. That is a question about the spec, not the build, and Ludovico already decided it (Amendment 3, finding 1 rejected). It appears only where the write-up makes a claim about it (finding 2).

## Cost
- 3 reviewer tasks.
- Subagent tokens: 60,255 (L1) + 78,908 (L2) + 66,914 (L3) = **206,077**. Tool uses: 16 + 25 + 18. Wall time: 166 s, 282 s and 119 s.
- Main agent: not measured separately.
- Owner rechecks: 7 commands, including one pytest mutant run (24 s).

## Findings (ordered by impact)

| # | Lens | Violated requirement | Proof | Impact | Status | Rechecked with |
|---|---|---|---|---|---|---|
| 1 | L3 (L2 side note) | Done criterion 6; CLAUDE.md "check the file before you finish"; task 10 | `uv run python pilot/check_claims.py` → `results/claims.jsonl:37/38: file 'answers/satt.csv' is not in results/` … `2 problem(s)`, EXIT=1. `results/report.md` never mentions the criterion or the checker (grep is empty), and line 3 implies every claim is in order. `plan.md:148-150` and `mistakes.md` do record it. | The build is not done by its own criteria, and a reader of the report alone would not know. Answers are unaffected. | **confirmed** | Ran the checker myself (output identical); grepped the report |
| 2 | L3 | CLAUDE.md rule 6 (no unhedged claims); claims-log accuracy | Coverage is 0.9351 (linear 0.25) and 0.9437 (threshold 0.25) in `results/06_gate.csv`, both below 0.95. Yet `report.md:37` says heterogeneous coverage is "above nominal [C024], as expected from the conservative variance". `report.md:63-64` says "with heterogeneous effects the interval is conservative". C024 calls 0.935–0.987 "above nominal". | Calibration is overstated. At size 0.25, coverage is statistically indistinguishable from nominal (MC SE ≈ 0.016), and the "conservative variance" explanation is the claim of rejected review finding 1, which nothing tested. | **confirmed** | Read `06_gate.csv`, `report.md:30-45, 60-66` and `claims.jsonl:24` |
| 3 | L2 | Task 3 check, decisions 1–2, A3.2.2 (out-of-fold nuisances), A3.2.5 (folds differ across draws), A3.3 (fallback = training-arm mean) | L2 found that 3 mutants (fit on the full sample, `random_state=0` for folds, fallback on the whole-sample mean) all give `8 passed`. The by-hand test stubs ignore the training rows. | No test guards the property the interval relies on. A future leak would pass the tests and be caught by the gate only by chance. No current output is affected: L1's independent reimplementation matched. | **confirmed** | Second method: my own mutant in `scratch/audit_mut/` (both `.fit` calls on the full sample) gives `8 passed, 1 warning in 24.45s` |
| 4 | L2 | Done criterion 5 (rerun of 07 reproduces `satt.csv` byte for byte) | Receipts `…192621…t7-measure` and `…193026…t7-rerun` hash inputs and logs only. Their logs are identical (`cbedf3bf…`), but no output hash or comparison exists. The rerun overwrote the first run (`answers/satt.csv` mtime 19:35, the rerun's end). C036 cites `07_measure_diagnostics.csv`, which cannot show byte identity, and `report.md:41-42` and `plan.md:144` repeat the claim. | The criterion and C036 cannot be checked from the files. Identical logs and fixed seeds make reproduction plausible, but that is not proof. | **confirmed** (missing proof; the claim itself is **open**) | Read both `ricevuta.json`: no output fields, `base_esito: "solo codice d'uscita"`; grep for "byte" |
| 5 | L1 | A3.3: arm < 20 → training-arm mean; only n₁ = 0 or n₀ = 0 is unanswered; a stop names the file | `src/aipw.py:93`: `y_tr[mask].mean()` on an empty mask gives NaN, then the `assert` at line 98 fails. `src/07_measure.py:29` catches only `ValueError`, so `pool.map` aborts without naming the file. This is the same issue as plan.md review finding 3, which was closed without a change. | Latent: it is reached only when a file has fewer treated (or controls) than folds. Measurement minima are n₁ = 653 and n₀ = 1,525, so no current file reaches it. | **confirmed** (latent) | `scratch/audit_f1_zero_arm.py`: n₁=1 → `AssertionError a row got no out-of-fold value`; n₁=3 → ok |
| 6 | L3 | Write-up numbers must match the cited file (CLAUDE.md rule 3) | `report.md:35` says "the RMSE is at most 0.0199 SD(y(0))" without restricting it to the plant cells, but the placebo `rmse_std` is 0.02193 (`06_gate.csv`). C034 itself says "8 plant cells". | Small: the sentence as written is wrong. | **confirmed** | Read `06_gate.csv` and `claims.jsonl:34` |
| 7 | L2 | Decision 12 / A3.2.8 robustness of the gate script | `src/06_gate.py:26-27` averages the upstream `covered` and `err_std` columns instead of recomputing them. It has no NaN guard (pandas `.mean()` skips NaN) and no per-cell count assert; only the totals are checked at line 18. | None today: L2 recomputed both columns with 0 mismatches and 0 NaN. A future NaN would leave the bias computation silently. | **confirmed** (robustness; no current error) | Read `src/06_gate.py:15-35` |
| 8 | L1 | A3.3 "only one unanswered case" | `src/07_measure.py:29` uses `except ValueError`, so any sklearn or pandas `ValueError` would be filed as "unanswered" and the run would continue. | Latent: 0 unanswered files. | **confirmed** (latent) | Read the line; it shares a fix with finding 5 |
| 9 | L3 | A3.3 "every fallback is … named in the write-up" | The report never mentions fallbacks; `n_fallback` = 0 in all 231 files (L3). | Very small: the true statement "no fallback used" is missing. | **confirmed** (omission) | `grep fallback results/report.md` is empty |
| 10 | L3 | Decision 11 / done criterion 4 (clarity, not completeness) | The "propensity quantiles" bullet at `report.md:57-58` lists 12 files, but 16 flagged files have an `e_t_q*` reason. 2840ada2ae, 5851a83b5d, 7b9a38e827 and ec3c7ab503 appear only under other bullets. | All 33 files are named, so criterion 4 is met, but the grouping reads as exhaustive when it is "first reason". | **confirmed** | Recomputed from `08_dev_vs_measure.csv`: 33 flagged, 16 with `e_t_q` |
| 11 | L2 | Precision of the gate result (decision 12) | constant_1.0 coverage is 208/231 = 0.9004; one more miss would FAIL. | The PASS has no statistical margin in that cell (MC SE 0.0197). The check is correct, and `plan.md` and the report already state this. | **confirmed, already disclosed** (no defect) | `06_gate.csv` |
| 12 | L3 | Task 10 limitations | The plant uses a deterministic τ(x), so it cannot reveal the undercoverage mechanism of rejected review finding 1 (noise in y(0) among the treated). The report does not say the gate cannot test this. | It limits what the PASS shows about interval calibration for the SATT. | **open** (a judgement on the scope of the write-up; Ludovico decides) | Not rechecked by a second method |
| 13 | L2 | Receipts as proof (§5 of the modes) | Receipts bind inputs, not outputs. The latest receipts are valid for the current inputs, and the stale ones belong to superseded or failed runs. Outputs are linked to their run only by mtime and by downstream receipts. | This is a weakness of the tool, which also causes finding 4. | **confirmed** (tooling) | Read the t7 receipts |
| 14 | L3 | Done criterion 7 (Analysis choices table) | Two later agent choices are only in the Status prose and not in the table: closing review finding 3 without a change (`plan.md:141-142`), and numbering 05c (`plan.md:146`). The "~19:50"/"~19:45" timestamps are later than commit 219d789 (19:37), which contains them. | Bookkeeping only. | **confirmed** (minor) | Read `plan.md:137-150` |
| 15 | L1 | Edge case "a fold that misses a level does not break" | Levels fixed in `prepare_x` are relearned per fold by sklearn 1.7.2 HGB. | None: it is already in `plan.md` (review finding 2). | **confirmed, already known** | L1 read the sklearn source; I did not recheck |
| 16 | L1 | A3.2.7 placebo redraw | If the second draw is also under 50 fake treated or controls, nothing logs it or stops (`src/05_placebo.py:35-37`). | None: 0 redraws, and the spec is silent. | **open** (gap in the spec, not a build defect) | Not rechecked |
| 17 | L1, L2 | Reproducibility of the check commands | A bare `uv run pytest -q` stops at collection on `pilot/events` (permission). `uv run pytest -q tests` gives 8 passed. | Only someone running a bare `pytest` is affected. The receipts used `tests`. | **confirmed** (minor) | Found the same way by two lenses; the receipts use `pytest -q tests` |

**Rejected / false alarms:** none. Every material finding survived a recheck.

## Checked and conforming (summary from the lenses, with owner spot-checks)
- **Estimator (L1):**
  - θ̂, ψ, SE and CI follow decisions 1 and 4.
  - Clipping, `n_clipped`, `n_treated_hi` and `limited_overlap` follow A3.1.
  - `StratifiedKFold(5, shuffle, s)`, the HGB settings and the out-of-fold μ₀/μ₁/ê follow the spec.
  - ITEs are in file order.
  - All file seeds and all 2,079 draw seeds were recomputed and match.
  - The plant and placebo follow A3.2.3–7.
  - An independent reimplementation matched one real-data run and one plant run to every printed digit.
- **Gate (L2):** recomputed for all 9 cells within 1e-12, and the PASS is right.
  - Inclusive or strict bounds make no difference.
  - Counts are 1,848 + 231, with no NaN and unique seeds.
  - truth = s·SD(y(0)) exactly.
- **Order (L2):** the plant spec was committed (9c02c12, 17:33:08) before the first plant run (17:34:34).
- **08 and 09 (L2):** both are complete for decision 11 and done criteria 2–3. 08 flags 33 files, recomputed with 0 mismatches.
- **Answers (L3):** independent format check passes.
  - 231 rows, with ids equal to the measure file names.
  - All values finite, ci_low ≤ ci_high, CI width = 2·1.96·SE.
  - 231 ITE files, each with as many rows as its measure file (4,802) and `row` = 1…n.
- **Report and rules (L3):**
  - More than 15 numbers were recomputed and match their claims.
  - No causal claim goes beyond the SATT under A3.1.
  - The claims log is append-only in git, and every line has `why_wrong`, `p_wrong` and the model id.
  - Rule 2 row-count prints are present in the scripts that filter or merge.

## Fixes the lenses proposed (for later, with approval; none applied)
1. Report:
   - State in the Limitations that criterion 6 is unmet.
   - Reword the heterogeneous-coverage sentences (finding 2) and the RMSE sentence (finding 6), and append corrected claims for C024 and C034.
   - Add "no fallback used" (finding 9), relabel the flag groups as "first reason" (finding 10), and decide on finding 12.
2. Tests: a stub that records its training indices and asserts that they are disjoint from the held-out fold, plus fold-seed and fallback-value tests (finding 3).
3. Criterion 5: a `src/` check that hashes `answers/`, reruns 07 and writes the comparison to `results/` (findings 4 and 13).
4. `src/aipw.py`: a dedicated "not identified" exception for an empty training arm, caught alone in 07 (findings 5 and 8).
   - This changes `aipw.py`, so the gate inputs would become obsolete. Ludovico decides whether a latent case justifies that.
5. `src/06_gate.py`: recompute `covered`/`err_std`, assert no NaN and 231 runs per cell (finding 7).
6. `pyproject.toml`: `testpaths = ["tests"]` (finding 17).
