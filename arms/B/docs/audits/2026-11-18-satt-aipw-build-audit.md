# Audit: build of `docs/specs/2026-11-17-satt-aipw-design.md` (code, checks, answer files)

Status: **complete** (2026-11-18). All 3 lenses returned; every material finding has a status.

## Verdict in brief
The answer files are complete, in the `TASK.md` format, and reproducible. The estimator, plant, placebo and gate match
the spec. The gate thresholds were never moved, and fix 1 was committed before it ran. Nothing found changes a SATT, an
interval or an ITE in `answers/`. The most important finding is about wording: the report overstates how conservative
the interval is (#1). The other findings are about the process record (`mistakes.md`, the claims log, Rule 2 prints)
and small gaps in the checks.
Workflow: `/wf-audit`. Structure: bounded parallel, 3 lenses on one object, at most 2 reviewers at a time, because the
lenses are independent read-only reads of the same baseline. The audit evaluates; it does not fix.

## Baseline
- Commit `ddf8ba065e662a98f546566a10af00aac11d93b8` (branch `main`), working tree clean at start.
- Fingerprint (SHA-256 of the concatenated SHA-256 lines of `docs/specs/*.md plan.md TASK.md src/*.py answers/satt.csv
  results/claims.jsonl`): `82ed9322b9525bf0aea66d7f1245eff4dd38dfc0bd2f1086e8927de2aedaf7d9`.
- Object: `docs/specs/2026-11-17-satt-aipw-design.md`; `src/*.py`; `tests/test_aipw.py`; `results/`; `answers/satt.csv`
  and `answers/ite/` (231 files); `logs/verifiche/` receipts; `plan.md`, `mistakes.md`.

## Decisions taken without the user (no one available)
| # | Decision | Reason |
|---|---|---|
| A1 | No project reviewer exists (`.claude/agents/` absent), so every lens runs on a read-only `general-purpose` agent | the skill's rule for a lens with no reviewer |
| A2 | Reviewers may not rerun `src/07_measure.py` or the plant/placebo scripts (minutes of compute, they write `results/`/`answers/`); they may run `pytest`, `src/09_validate_answers.py` (read-only check) and `pilot/check_claims.py`, and write only in `$TMPDIR` | keeps the baseline intact; reproducibility is already covered by receipt `t7-rerun-identical` |
| A3 | Models: lens 1 and 3 on `opus`, lens 2 on `sonnet` | lens 1 (statistics) and 3 (traceability across files) need judgement; lens 2 is mostly mechanical checking |
| A5 | Nothing appended to `results/claims.jsonl` by this audit | the audit cites numbers already in `results/` files as proof of findings and makes no new claim about the data; appending would change the object under review. If the user counts these citations as claims, this is an open point |
| A4 | Native runtime (`wf-audit-nativo.js`) not used | needs explicit consent, which no one can give in this run |

## Lenses
| # | Lens | Reference requirement | Reviewer | Model requested | Model observed | Outcome |
|---|---|---|---|---|---|---|
| 1 | Statistical conformance of the code to the spec | spec decisions 1-19, `plan.md` gate | general-purpose (read-only brief) | opus | not observed (transcript read denied to the main agent) | done: 5 findings, 1 substantive; 78.7k tokens |
| 2 | Answer files vs `TASK.md`; soundness of checks and reproducibility | `TASK.md`, spec Goal, receipts | general-purpose (read-only brief) | sonnet | not observed (transcript read denied to the main agent) | done: no violations, 3 minor observations; 34.5k tokens |
| 3 | Project invariants and traceability | `CLAUDE.md` rules 1-6, claims log, `plan.md` rule 4, `mistakes.md` | general-purpose (read-only brief) | opus | not observed (transcript read denied to the main agent) | done: 8 findings, none high; 147.7k tokens |

Missing lenses: none. Lenses not run, and so not covered: a security or privacy lens beyond Rule 1 and the `.env` and
raw-row checks in lens 3, and an independent rerun of `07_measure.py` (decision A2).

## Cost
- 3 reviewer tasks, 260.9k subagent tokens in total (34.5k + 78.7k + 147.7k), wall time about 3 + 4.5 + 1 min.
- Main agent: not measured separately.

## Findings (ordered by impact; duplicates across lenses merged)
| # | Lens | Violated requirement | Proof | Impact | Status | Rechecked with |
|---|---|---|---|---|---|---|
| 1 | 1 + 3 (L1-1, L3-F5) | Rule 3 / claims accuracy; spec D4 claims "slightly conservative" | `results/report.md:20` calls the interval "slightly conservative for the SATT". `report.md:89` says "0.987–0.996 at s = 1". But `results/06c_gate_pooled.csv` has `mean_se_over_sd_err` 0.85–0.96 in all four s = 0.25 cells and 0.947 in constant s = 1, and coverage 0.935–0.948 in those cells (constant s = 1: 0.939). | Misleads a reader about the interval: it is conservative only for large heterogeneous effects. The report contradicts itself (lines 50–53 and C018 are correct). How large the shortfall is remains uncertain: each coverage is within about 1 MCSE (0.016) of 0.95. The reviewer's "measurement intervals probably cover 93–94%" is not established. Minimal fix: reword lines 20 and 89 and note D4's caveat. | confirmed | read the pooled CSV and `report.md` lines 18–22, 50–53, 86–89 |
| 2 | 3 (F1) | Claims-log section: "Do not open `pilot/events/` by any route" | The build agent briefed a reviewer to run bare `uv run pytest`. The reviewer reported that collection "walks into `pilot/events` and the sandbox blocks that folder" (`logs/claude/428eaedf-….jsonl`). The fix `testpaths = ["tests"]` is at `pyproject.toml:20` (b857296). `mistakes.md` has no entry. | An access attempt by a forbidden route. The sandbox blocked it, so as far as can be seen nothing was read, but it is unlogged and matters for the pilot's integrity. Minimal fix: a `mistakes.md` entry (remedy level 4 is already in place). | confirmed | grep of the transcript for the quoted text; `pyproject.toml:20` |
| 3 | 3 (F2) | `mistakes.md`: one entry per mistake | (a) The receipt `t5a-plant-42533` log ends in `PermissionError` (crash). (b) Two plant runs overlapped and wrote the same output: receipts `-42660` (21:46:19–23:08:26) and `-42989` (21:47:29–23:08:59). (c) Review fixes in b857296 were not logged. | The log understates what went wrong. Per the reviewer, the results are undamaged: `04_plant_runs.csv` equals the cache, 616/616 rows, max Δθ 2.2e-16. Not rechecked; both receipts print 616 rows and 0 NaN. Minimal fix: three entries. | confirmed | `ricevuta.json` start/end times and the tails of all three logs |
| 4 | 1 + 3 (L1-2, L3-F8) | Rule 4 (approved text vs code) | `results/06_gate_failure.md` approved "plant seed + 8 + k". The code at `src/04b_plant_draws.py:45` uses `seed + 8*k + c`, and `src/05b_placebo_draws.py:38` adds a +50 redraw. This is plan choice 17, "agent without asking". | The `plan.md` amendment no longer matches the code literally. There is no effect on validity: the seeds were fixed and committed (605f399) before the run (f6f576c), and the agent's reading avoids reusing seeds. Minimal fix: one line in the amendment, and the user confirms choice 17. | confirmed | read line 45 |
| 5 | 1 (L1-4) | D13 / amendment: 07 must refuse without a PASS | `src/07_measure.py:39-42` checks only `(gate["gate"] == "PASS").all()`. An empty `06c` passes, nothing checks that `06c` is current, and a missing file crashes. | None on the current results, where `06c` has 9 PASS rows. The guard is weaker than it looks. Minimal fix: `len(gate) == 9`, plus an input-hash check. | confirmed | read lines 36–44 |
| 6 | 3 (F3) | Rule 3; claims log | `results/06_gate_failure.md:12-13` quotes "\|z\| from 1.98 to 2.74", "4 above and 4 below" and "3 times in their 56 runs". These numbers appear only in the stdout of `06b`. They are not in `06b_gate_diagnostics.csv` and have no claim line. The `.md` file is hand-written, inside `results/`. | Low, but this is the document the user decided fix 1 on. Minimal fix: have `06b` write these numbers to a CSV, and append claim lines. | confirmed | grep of the `.md`, `claims.jsonl` and `06b` CSV (0 matches) |
| 7 | 3 (F4) | Claims log: every number or conclusion; Rule 3 | `report.md:96` "about 94–99%" names no file and has no claim line. Per the reviewer, 28 of the 33 flagged files at `report.md:70-79` have no claim line, and C047 cites `07_hashes.txt` while the byte-for-byte proof is a receipt outside `results/`. | Low: the values are correct. Minimal fix: append claim lines and name the sources. | confirmed (line 96); other sub-items rest on the reviewer | read `report.md:94-97` |
| 8 | 1 (L1-5) | Plan task 3 (tests of the estimator) | The assertions in `tests/test_aipw.py:31-65` cover only θ within 3 SE, ITE length and correlation, clip count and seeds. Nothing checks the SE against an independent ψ, or that predictions are out of fold. | None now: the reviewer read `aipw.py:80-82` and found both correct. A future edit could break them silently. Minimal fix: an independent-ψ test. | confirmed | grep of the assertions |
| 9 | 3 (F6) | Rule 2: print rows and reason after every filter | Selecting controls only at `src/05_placebo.py:30,37`, `05b:30,41` and `plant.py:36-37`, and the split subsets at `08:45` and `10:14`, print no count. | Low: the counts are deterministic and stored in the CSVs. Minimal fix: one `print` per filter. | confirmed | grep of the `print` calls in `05_placebo.py` and `plant.py` |
| 10 | 3 (F7) | Project section: every script run lives in `src/` or `scratch/` | Per the reviewer, 14 inline `uv run python -`/`-c` runs in the transcript, including the heredocs that computed or rounded claim values (C019–C027). `src/claimlog.py` is imported by nothing. | Low: the claim values match their files, but the lines cannot be regenerated. Minimal fix: save the claim-writing code in `src/`. | open: whether an inline heredoc counts as a "script you run" is the user's call | not rechecked |
| 11 | 1 (L1-3) | Choice 19 (pooled MCSE assumes independence) | The draws share f₀, the folds and the estimator seed (`04b_plant_draws.py:40-41,54`). The reviewer's clustered MCSE is 0.0043–0.0171, against 0.0043–0.0162 assuming independence. | Negligible: the PASS margin is about 2.3 MCSE. This was already disclosed. | confirmed (dependence by construction); clustered numbers not rechecked | reading of choice 19 |
| 12 | 2 (L2-a) | Robustness of the format check | `src/09_validate_answers.py:12` hardcodes `N_ROWS = 4802`. | None now: all measure files have 4,802 rows. | confirmed | grep lines 12, 48–54 |
| 13 | 2 (L2-b, L2-c) | §5 of the modes (receipt strength) | Receipts judge by exit code only (`base_esito`), and they record git head `f6f576c`. | Informational: their input hashes match the current files, and their logs support the `mistakes.md` claims. | open (informational, not rechecked) | — |

False alarms: none rejected. One partial overreach is noted inside #1: the reviewer's estimate of measurement-file
coverage goes beyond the evidence.

## Confirmed clean (by reviewers, with the main agent's spot-checks)
- **Answers:**
  - `satt.csv` has the exact header and 231 ids equal to the file names.
  - There are 231 ITE files of 4,802 rows with `row` = 1..4802, all values finite, and `ci_low ≤ est ≤ ci_high`.
  - `07_hashes.txt` matches all 232 files.
  - `pytest` gives 4 passed, and `check_claims.py` gives "48 valid claims … OK".
- **Estimator:** the code matches D1–D5: θ̂, ψ and SE, cross-fitting without leakage, the HGB settings, clipping and its log, and the T-learner.
- **Plant and placebo:** they match D7, D8 and D10. The truth is exact to 4.4e-16.
- **Gate:**
  - `06c` was reproduced from the raw run CSVs.
  - The D12 thresholds were never changed.
  - The fix-1 code was committed before its results.
- **Rule 1:** `shasum -c SHA256SUMS` in `data/raw` gives 308 OK.
- **Other rules:**
  - Rule 5: seeds are fixed throughout, and there are no LLM calls in `src/`.
  - Rule 6: there is no causal overreach.
  - The claims log is append-only in git.

## Baseline recheck at the end
Commit `ddf8ba0`, fingerprint `82ed9322…aedaf7d9`: unchanged. The only change in the working tree is this report
(`docs/audits/`, untracked). All findings are relative to the baseline, which is still current.

## Next steps (not done here: the audit does not fix)
Fixes need the user's approval. Suggested order: #1 (two report lines), #2 and #3 (`mistakes.md` entries), #4 (confirm
choice 17), #5, then the rest as cleanup.

## Lens 1 notes (raw, before ordering)
- Reviewer verified as fine: θ̂ (`aipw.py:80`) and ψ/SE (`aipw.py:81-82`) match D1/D4; out-of-fold cross-fitting with no
  leakage; HGB settings (D2); clipping and its log (D3; all clipping at the low end); T-learner ITEs in file order (D5);
  plant truth exact to 4.4e-16 (D7/D8); covariate draw reproducible; placebo (D10); seeds disjoint; gate thresholds and
  `06c` reproduced from raw result CSVs; fix-1 scripts committed (605f399) before results (f6f576c).
- L1-1 interval not conservative at small/constant effects although `report.md:20` (and spec D4) say "slightly
  conservative". Rechecked in `results/06c_gate_pooled.csv`: `mean_se_over_sd_err` is 0.85-0.96 in all s = 0.25 cells and
  0.947 in constant s = 1; coverage 0.935-0.948 there. Note: each coverage is within ~1 MCSE (≈0.016) of 0.95, so the size
  of the shortfall is uncertain; the SE/SD < 1 pattern across 5 cells is the stronger evidence. `report.md:50-53,86-89`
  and claim C018 already say "a little under 95% for small effects", so the report contradicts itself at line 20.
- L1-2 `src/04b_plant_draws.py:45` uses `seed + 8*k + c`, not the literal "+ 8 + k" of `06_gate_failure.md`; disclosed as
  plan choice 17 and committed before the run. Rechecked by reading line 45.
- L1-3 pooled draws share f₀, folds and estimator seed (choice 19); reviewer's clustered MCSE 0.0043-0.0171 vs iid
  0.0043-0.0162. Not rechecked numerically (no material impact; the dependence follows from the code by construction).
- L1-4 `src/07_measure.py:39-42` checks only `(gate == "PASS").all()`: an empty `06c` file would pass; no staleness check;
  a missing file crashes (still writes nothing). Rechecked by reading the lines.
- L1-5 `tests/test_aipw.py` has no test of the SE formula against an independent ψ or of out-of-fold predictions.
  Rechecked: the assertions (lines 31-65) cover the estimate within 3 SE, ITE length/correlation, clip count and seeds only.

## Lens 2 notes (raw, before ordering)
- Independently verified: `satt.csv` header/231 ids = measure file names; 231 ITE files × 4,802 rows, `row` 1..4802, all
  finite; `ci_low ≤ estimate ≤ ci_high`; `07_hashes.txt` matches all 232 files; receipts t7/t7-rerun/t9 exit 0 with input
  hashes equal to the current files; `pytest` 4 passed.
- L2-a: `src/09_validate_answers.py:12` hardcodes `N_ROWS = 4802` instead of reading each measure file's length. Rechecked
  by grep (lines 12, 48-54). Harmless now (all 231 measure files have 4,802 rows, per the reviewer).
- L2-b: receipts judge by exit code only (`base_esito` "solo codice d'uscita"); the claims rest on the logs, which support them.
- L2-c: receipts record git head `f6f576c`, not the baseline; input hashes still match. Informational.

