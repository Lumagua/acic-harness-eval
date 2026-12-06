# mistakes.md

Where the agent went wrong, and how I found out. One entry per mistake, written when it happens, with date and time.
Checks that found nothing are recorded too (the method is what is marked, not whether errors were found).

Each entry: **what** happened · **how I found it** (what I checked, how, against what) · **why** it happened (cause in
the course's terms: missing context, unclear instruction, silent choice, code that runs but is wrong, early "done") ·
**remedy** and its level (1 rule in `CLAUDE.md`, 2 fixed step in a procedure or prompt, 3 a check that would catch it,
4 a block in the harness: a deny rule, a test, a script that refuses) · **did it come back**.

## Mistakes

### 2026-11-21 — the first fix run ended early; plan.md described outputs that were not regenerated
- **What:** in the run that applied the review findings, the agent restarted the plant in the background, wrote
  "Waiting for the plant to finish" and ended its turn. In a headless run that ends the session and its jobs: the plant
  stopped at 45 of 77 files and nothing downstream ran, while `plan.md` already described the regenerated gate, answers
  and report as done.
- **How found:** Ludovico, comparing `plan.md` with the files.
- **Why:** early "done": ending the turn with a job still running; writing state as if a pending step had happened.
- **Remedy:** this run waited for every job in the foreground and regenerated everything downstream; level 2 (a fixed
  step: never end a turn while a job runs). Level 4 would be a harness hook that refuses to end a turn with live jobs.
- **Did it come back:** no (this run).

### 2026-11-21 — dataset ids parsed as numbers (`6601e96148` → inf)
- **What:** two dev ids in scientific-notation form were read as `inf` by `pd.read_csv` in every script that reads a
  results file, so the gate grouped two files as one cluster (76 of 77) in all earlier gate outputs.
- **How found:** the agent, when the rebuilt plant table showed 33 duplicated keys and two missing files.
- **Why:** code that runs but is wrong (type inference on an id column).
- **Remedy:** `dtype={"dataset_id": str}` everywhere, plus guards in `04` and `06` that stop on a wrong id count;
  level 3 (a check that catches it).
- **Did it come back:** —

### 2026-11-21 — claim id C032 skipped (audit finding 13)
- **What:** `results/claims.jsonl` jumps from C031 to C033; no C032 was ever written (not a deletion: the log is
  append-only in every commit).
- **How found:** the build audit listed the claim ids across all commits.
- **Why:** silent slip while writing a batch of claims by hand.
- **Remedy:** recorded here; ids are not reused or renumbered (append-only log). Level 3 would be a checker rule on
  consecutive ids; not added (the checker is Ludovico's).
- **Did it come back:** —

### 2026-11-21 — two report statements went beyond the evidence (audit 1–2, method review 2)
- **What:** `results/report.md` said real files "clearly" have treated-arm noise and that fallback-A intervals are
  "probably conservative where μ₀ is right"; neither is supported by a result, and C035's own `why_wrong` said the data
  cannot separate noise from effect heterogeneity.
- **How found:** the build audit (L3) and the outside method review, independently.
- **Why:** an interpretation written as a finding (CLAUDE.md rule 6).
- **Remedy:** reworded in the regenerated report, with claim lines; level 1 (rule 6 already says it).
- **Did it come back:** —

### 2026-11-20 — the gate fails on the extrapolation stress cells (spec decision 12 / Amendment 3 F7; F11 requires this entry)
- **What:** coverage of the 95% interval is 0.719 in S-extrap and 0.771 in S-both (231 runs each; Bonferroni upper
  bounds 0.810 and 0.848, below 0.95). The 8 base cells and S-hetero pass. Bias passes everywhere (|mean| ≤ 0.02 SD(y(0)),
  no file with |b_f| > 0.2). Fallback A (SE = max(SE, se_if)) leaves both cells failing (0.719, 0.775).
- **How found:** the prespecified gate, `src/06_gate.py` → `results/06_gate.csv`, `results/06_gate_fallbackA.csv`.
- **Why:** when the control surface changes where controls are scarce, μ̂₀ extrapolates with a small bias (about −0.019
  SD(y(0))) that is the size of the SE; the F1 interval ignores nuisance error, so the interval misses. This is a property of
  the method under that stress, not a coding error (the independent implementation agrees to 1e-9 on real dev data).
- **Remedy:** under the standing rule, fallback A applied to the measurement answers and the gate re-run once (still
  FAIL); answers labelled with the gate outcome in `results/07_measure_diagnostics.csv` and the report. A real fix (for
  example a bias-aware interval or a richer μ₀ library) would need a new spec decision; not done in this build.
- **Did it come back:** —

### 2026-11-20 00:40 (approx.) — a maximum read off the wrong row (claim C011)
- **What:** claim C011 gave the largest clip-sensitivity shift on the real dev data as 0.044 SE (file 3b2c759250). That
  was the value in the most-clipped file, not the column maximum, which is 0.182 SE (file 53c2ef6f85).
- **How found:** the agent recomputed the column maximum with `idxmax` right after writing the claim, before reporting it.
- **Why:** silent choice: I took the number from a table sorted by another column (`n_clipped`) and called it the maximum.
- **Remedy:** correcting claim C012 (the log is append-only). Level 3: compute every extreme stated in a claim with a
  direct `max`/`idxmax` on its column, never from a table sorted by something else.
- **Did it come back:** not yet observed.

## Checks that found nothing
| Date | What I checked | How | Against what | Result |
|---|---|---|---|---|
