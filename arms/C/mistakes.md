# mistakes.md

Where the agent went wrong, and how I found out. One entry per mistake, written when it happens, with date and time.
Checks that found nothing are recorded too (the method is what is marked, not whether errors were found).

Each entry: **what** happened · **how I found it** (what I checked, how, against what) · **why** it happened (cause in
the course's terms: missing context, unclear instruction, silent choice, code that runs but is wrong, early "done") ·
**remedy** and its level (1 rule in `CLAUDE.md`, 2 fixed step in a procedure or prompt, 3 a check that would catch it,
4 a block in the harness: a deny rule, a test, a script that refuses) · **did it come back**.

## Mistakes

**19/11 17:27 — `src/01_inspect.py` crashed on a relative folder path.** *What:* `Path.relative_to(ROOT)` on the
relative argument `data/raw/dev`. *How found:* the first run's receipt (`logs/verifiche/…t2-inspect-41828`), exit 1;
no result was written. *Why:* code not run before being called done (it was run at once, so no harm). *Remedy:* resolve
the path (level 3: the receipt catches the exit code). *Came back:* no.

**19/11 17:34 — plant and placebo runs failed at start: joblib's process pool is blocked by the sandbox.** *What:*
`os.sysconf("SC_SEM_NSEMS_MAX")` raises `PermissionError` inside the sandbox, so `joblib.Parallel` (loky) and
`concurrent.futures.ProcessPoolExecutor` cannot start. *How found:* both receipts exit 1 (`…t5-plant…`,
`…t5-placebo-44859`); no rows written. *Why:* a tool choice not tried in this environment before a long run.
*Remedy:* `multiprocessing.Pool`, tested first on a toy job in `scratch/` (level 2: test the parallel backend on a toy
job before a long run). *Came back:* no.

**19/11 ~19:45 — two claims (C037, C038) cite `answers/satt.csv`; the checker requires a file in `results/`.** *What:*
`pilot/check_claims.py` exits 1 on lines 37–38. *How found:* the checker, run before finishing. *Why:* silent choice —
I cited the answer file as the source of the number, against the claims-log rule. *Remedy:* corrected claims appended
(C042, C043, citing `results/07_measure_diagnostics.csv`, which holds the same values); C037–C038 left in place because
the log is append-only, so the checker still exits 1 until Ludovico decides (level 1 rule exists already; a level-4
remedy would be a checker that accepts a `corrects` field). *Came back:* —

## Checks that found nothing
| Date | What I checked | How | Against what | Result |
|---|---|---|---|---|
| 19/11 | Terra comparison: per-file, mean and SE-ratio checks | `src/05c_terra_compare.py` | thresholds fixed by Ludovico | nothing to explain (76/77 bit-identical) |
