# Check of the shortening of the analysis, sections 1 and 2

- **When:** 2026-11-25 22:05 to 22:07 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `4c55500b`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 11 Bash.
- **Used for:** `report/analysis.md`, sections 1 and 2, shortened on 25/11 at Ludovico's choice (from 1,350 to 1,150
  words, tables excluded) so that the whole document stays within 2,500 words. The reader compared every changed
  passage with the text checked before and with its sources: 12 passages, 10 unchanged in meaning, 1 made more
  general (the probes), 1 wrong (the rule for a missing answer no longer excepted PEHE). Both were corrected by
  restoring the earlier wording, and "every arm was frozen" became "every scored arm". **Those three last edits were
  not checked again**; two of them restore text the reader had before it.
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `8a293a1228da1243…`). Prompt and report are copied unchanged by a script.

## Prompt

`````text
You are an independent source checker. You did not write the document under check. Work read-only: do not create, edit or delete any file, and run no git command that changes anything. Write your report in English.

**Hard limits (the experiment's scores are not open yet):** NEVER open anything under `/Users/monacelli/Documents/acic-eval/truth/`. NEVER run `score.py`, `analysis.py`, `t13_open_scores.sh`, `rehearse_t13.py`, `report_tables.py`, `prereg_check.py` or any test file. You only read files and compare text. Do not use `PROJECT_MEMORY.md` as a source.

**The task.** `/Users/monacelli/Documents/acic-eval/report/analysis.md` (sections 1 and 2) was shortened today: sentences were cut or merged to save words. The version before the cut had been checked sentence by sentence against its sources. Your job is to check that the shortening did not change any meaning or make any statement stronger than its source. See the exact changes with:

`git -C /Users/monacelli/Documents/acic-eval diff HEAD -- report/analysis.md`

(the `-` lines are the checked text, the `+` lines are the new text). For EVERY changed passage (there are about 13: the list of the arms in section 1; the paragraph on the two models' forecasts and P9–P12; the paragraph on the six parameters; the task paragraph; the new table row `B-try1` and the removed sentence on B-try1; the bullet "B stopped at its own check"; the bullet "C's answers equal B's"; the lead-in "Three facts…"; "Isolation and order"; "Measures"; the paragraph "What the design cannot show", moved into the stub of section 4), do two things:

1. Compare the new text with the old text: is anything said now that the old text did not say, or said more strongly, or more generally? Is a qualification lost that changes how a reader would understand the fact? (A lost detail that is merely omitted is fine; say so briefly.)
2. For each new statement that is not word for word in the old text, open the source it cites and check it there. Sources: `/Users/monacelli/Documents/acic-eval/report/error_analysis.md` (rows V8–V12, V17–V19, V31, E17, E28, L1, L2), `/Users/monacelli/Documents/acic-eval/notes.md` (sections `## T2`, `## T3`, `## T10`, `## T11`, `## Exploratory arm C-all`; read the section, not only a keyword hit), `/Users/monacelli/Documents/acic-eval/docs/design/design-spec.md` (decisions 1, 4–6, 8, 13), `/Users/monacelli/Documents/acic-eval/analysis_plan/analysis_plan.md` (sections 2, 3, 4, 8), `/Users/monacelli/Documents/acic-eval/predictions/`.

Points to look at with particular care:
- "Probes tried to reach them before the runs and were refused" against V8, V10, V12 (which probes, before which runs, was every route refused?);
- "Every arm was frozen before any score existed" (agent arms and reference arms) against V17 and the notes;
- "(findings 1, 3 and 4), which had been shown to him with their costs only" against E28 and the notes' "How the spec review was framed": were only those three shown with costs only, or all the findings?
- "its estimates, intervals and individual effects equal B's up to rounding at the 10th significant digit of the stored values" against V31;
- "Both follow the paper" (the SATT definition and the standardised error) against design-spec decisions 4–6 and the plan;
- "A dataset with no valid answer is not covered, and in the numbers that decide a prediction its error is replaced by that of the linear reference" against the plan, section 8: is this still true now that the clause on PEHE was removed, or does it now wrongly cover PEHE?
- the table row `B-try1`: "a first attempt at B, 17/11, in which the build and audit steps never ran", "archived and never scored" against E17 and notes T10;
- "A fourth arm, R, … BART and linear regression run by script on the same data" against the arms table of the same document (three reference arms);
- the paragraph moved to section 4: is it unchanged, and is its new lead-in ("The first limit is known already and is stated here so that it is not lost") accurate?

Shell traps: the shell is zsh; use `/bin/ls <folder>` (never a bare `ls`), `/usr/bin/find` instead of `find`.

**Format of your final message (it is the whole deliverable; write no file):**
- first line: number of changed passages checked, and how many are OK / CHANGED MEANING / STRONGER / WRONG;
- a table: passage (first words of the new text), verdict, and for every non-OK passage the evidence (old text, source wording with file and heading or line) and a proposed corrected wording that is no longer than the new text;
- a last section "Not checked".
Be exact; do not soften a verdict.
`````

## Report

`````text
12 changed passages checked: 10 OK, 1 CHANGED MEANING, 0 STRONGER-only, 1 WRONG (the PEHE clause). One of the 10 OK verdicts carries a note.

| Passage (first words of new text) | Verdict | Evidence and proposed wording |
|---|---|---|
| "The three ways are the arms of the experiment: **A**, the agent alone…" | OK | Dropped: "no person, no second model" and "in three configurations". The arms table below lists R-BART, R-BART-plain and R-OLS, so nothing is contradicted. |
| "Two models… forecast the same results from the design alone, in files sealed in the same commit…" and "P9–P12 concern…" | OK | The meaning is unchanged. Only "and the file says so" is dropped. `predictions/ludovico_Call.md` lines 4–5 say Ludovico "adopted all four recommendations unchanged". |
| "The settings differ in six parameters of the generator. Some levels are thin…" | OK | The list of the six parameters and "largest Cramér's V 0.27" are omitted only. The "so… descriptive" link equals the old "therefore". Design spec decision 7 says the same. |
| "The task. … and an effect for every unit. The agent's files hold…" | OK | Only "in a fixed file format" is dropped. |
| Table row "B-try1 \| a first attempt at B, 17/11, in which the build and audit steps never ran \| archived and never scored (E17)" | OK | E17 says: "`/wf-build` and `/wf-audit` never ran… archived and never scored", 17/11. `notes.md` T10 attempt 1 agrees, as do `analysis_plan.md` line 30 and `prereg_check.py` line 7. The old sentence is removed and its content kept. |
| "B stopped at its own check… Ludovico approved the first of the agent's two proposed fixes (two more draws per cell, same thresholds, same estimator)…" | OK | `notes.md` T10 attempt 2: 69/77 = 0.896, no answers, "fix 1 (2 more draws, pooled thresholds, only rerun)", chosen by Ludovico. The wording is merged, not strengthened. |
| "C's answers equal B's… (findings 1, 3 and 4), which had been shown to him with their costs only (E28)… its estimates, intervals and individual effects equal B's up to rounding at the 10th significant digit of the stored values" | OK | E28 and `notes.md` ("How the spec review was framed") say all groups were shown with a cost. Only the estimator-changing group (1, 3, 4) got costs and no possible benefit. The new relative clause attaches to exactly those three findings, so it is more precise than the old ambiguous "The options had been shown…". V31 matches: estimates, interval widths and individual effects, largest relative differences 2.7e-10, 3.7e-9 and 5.0e-10. Note: V31 says "interval widths", not interval endpoints. This was already in the old text. |
| "Three facts about how the arms came out, none of which needs the truth:" | OK | The old "matter for reading the results" is dropped, which is only a loss of emphasis. |
| "**Isolation and order.** … Probes tried to reach them before the runs and were refused…" | CHANGED MEANING (mild) | Old text: "A probe arm tried five routes to the truth and the seed plan before the first run and was refused on each; the Codex step and C's folders were probed the same way before C." New text: "Probes tried to reach them [the truth and seed plan]… and were refused". V8 and `notes.md` T5 match the first half: two Haiku probes, 16/11, Read tool, `cat`, `python3`, `ls` and `git -C`, all refused, with the in-project file readable by design. V12 and `notes.md` T11 probed Codex's folders (`~/.codex`, `~/.codex-armc`, `codex-C`), not the truth or seed plan, and the Codex step itself is V10. V10 and E23 show the first Codex configuration (default read-only) failed to block the truth, and only the allow-list profile did. With "them" now covering everything, "were refused" is more general than the old text. Proposed: "Probes tried to reach them (arm, Codex step) and, for C, Codex's folders before the runs, and were refused". Alternatively keep the old two-clause form. |
| Same passage: "Every arm was frozen before any score existed, and a lock in the scorer refuses the measurement truth until…" | OK, with a note | V17 covers "3 seals, 6 agent arms, the reference arms". Freeze evidence: `notes.md` C ("`c-freeze`… before any score"), T10 B ("`b-freeze`") and the A commits. B-try1 is now in the arms table above, but it is not one of the six frozen agent arms. It has a tag `b-try1`, and `prereg_check.py` refuses it. "Every arm" can be read as including B-try1. Suggested safer wording: "Every scored arm". The old text said "Every agent arm", which had the same issue less visibly. The lock conditions (seals intact, every arm frozen, date 29/11) match V17 and V19. |
| "**Measures.** … Both follow the paper." | OK | Design spec decision 4: SATT "the one in the paper (§3.1 and §6)", CATT as sensitivity. Decision 5: units in sd_y "as in the paper (§4.3)". The plan defines `error = (estimate − SATT) / sd_y`. The "as in the paper" wording was merged and kept true. |
| "A dataset with no valid answer is not covered, and in the numbers that decide a prediction its error is replaced by that of the linear reference." | WRONG (over-general) | The deleted parenthesis "(for PEHE the dataset is dropped and the count reported)" is a real exception. Analysis plan section 2, "Unanswered datasets": "PEHE has no fill: a dataset without a valid file… is dropped from the comparison, and the number dropped is reported." P8 is decided on PEHE (plan section 4). Without the clause, the sentence wrongly says P8's deciding number also uses the linear fill. The linear reference is R-OLS (plan section 2). Proposed: "A dataset with no valid answer is not covered; in the numbers that decide a prediction its error is replaced by that of the linear reference, except for PEHE (dataset dropped, count reported)." This is about 12 words longer than the sentence it replaces, so restore the parenthesis and cut elsewhere in the paragraph. |
| Section 4 stub: "The first limit is known already and is stated here so that it is not lost: B and C are one run each…" | OK | The body is word for word the old paragraph. Design spec decision 8 has it as a declared limit: "B and C are a single realization each, in a fixed order, and Ludovico learns along the way… not for 'the person in the loop'". The lead-in is accurate and says nothing new. Minor point: it leaves 3–4 consecutive blank lines in the file, which are only cosmetic. |

The measures-paragraph sentence that "Arm A enters as the mean of its three runs; the spread across them… is what P3 and P9 are decided against" is unchanged in meaning. Plan section 2 gives `S = max − min` of the three run-level RMSEs, and plan section 4 uses S in P3 and P9.

**Not checked**
- Whether the freeze commits and tags (`b-freeze`, `c-freeze`, the A commits, `r-freeze`) actually predate every score. I relied on V17 and `notes.md` and did not run `prereg_check.py`.
- The bit-for-bit claims (76 of 77, and V31's numerical differences). I read their records only and did not recompute them.
- The unchanged parts of sections 1 and 2: the "12 findings, four accepted, eight rejected" count, the P1–P8 table, the 77 and 231 counts, and the T2 and T3 statistics.
- `predictions/` beyond `ludovico_Call.md`, and design spec decisions 1 and 13. I did not open them, because the diff did not touch their wording.
- Whether "same thresholds" in the B bullet exactly equals "pooled thresholds" in T10. The old text said the same, and I did not open D12–D13 of B's spec.
- Nothing under `truth/` was opened and no scripts or tests were run.
`````
