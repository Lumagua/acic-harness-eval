# Source check of how the README puts the project's question (6/12)

- **When:** 2026-12-06 11:43 to 2026-12-06 11:43 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 5 Bash.
- **Asked to check:** the three changes to the README on how the project's question is put (morning of 6/12, chosen by Ludovico from four points brought by the side session of the Reflection after he read the public version): the first sentence (the question tested, then the underlying question), the confirmatory and exploratory comparisons, the second lab's result in "The result", and a pointer to the validation protocol and the Reflection. Working tree, before the commit.
- **What it found:** the first sentence holds and keeps the harness apart from the second lab, as the analysis does; the confirmatory comparison is B against A. "Adding the second lab changed nothing" was stronger than the source: it holds for C, whose answers equal B's because the findings that would have changed the estimator were rejected, but not for C-all, whose intervals, coverage and point RMSE differ. The protocol's paragraph is titled "A validation protocol, shown as one case". The side session of the Reflection, reading the proposal, also noted that C against B should be called exploratory.
- **What was done with it:** the control session checked those facts in `report/analysis.md` (lines 73–74, 116–118, 228–233) and the result files, rewrote the two sentences and the title, and showed them to Ludovico, who approved them in the control session ("Sì, metti e push"). **Not checked again by a reader:** the rewritten sentences.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `a3e5674baf662ddd…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only checker with a clean context. Do not edit, create or delete files; no git command that writes. Report in English.

Repository: /Users/monacelli/Documents/acic-eval. README.md has uncommitted changes: `git diff --word-diff -- README.md`. Sources under arms/ exist only in /Users/monacelli/acic-harness-eval-final (built before this change).

For every changed passage give HOLDS / STRONGER THAN SOURCE / WRONG / NO SOURCE with source file and line. Do not propose wording unless a statement is wrong. Check in particular:
1. The new first sentence: the question stated as whether a harness makes the estimate more accurate than the agent alone, and whether a second lab's models, reviewing and re-implementing its work, add to that; "the underlying question is how far one can trust…". Compare with report/analysis.md ("In short", section 1 "The question") and docs/design/design-spec.md ("Goal"). Does it make the harness include Codex (it must not: the harness is B's workflow; Codex is the second lab in C and C-all)?
2. "B against A is the one confirmatory comparison; what the second lab adds, C against B, is decided by a sealed prediction (P3)." Check predictions/ludovico.md (P3), analysis_plan/, report/analysis.md (which comparison is confirmatory), results/predictions_verdicts.csv.
3. "Adding the second lab changed nothing: C's answers equal B's, up to rounding (P3, confirmed), and C-all, which accepted every finding of the second lab with no human decision, was not more accurate." Check results/predictions_verdicts.csv (P3, and the predictions on C-all: P9, P10), results/arm_summary.csv, results/comparisons.csv, report/analysis.md. Is "changed nothing" supported or stronger than the source (e.g. did C differ from B in anything, such as intervals)? "Not more accurate" than what?
4. "For the underlying question, what to ask of an agent before trusting its estimate: the five checks of `report/analysis.md`, section 4 ("A validation protocol"), and the Reflection" — does section 4 have a paragraph titled "A validation protocol" with five checks?
End with holds / does not hold / not checked.
`````

## Report

`````text
Checked against the repo (no arms/ sources needed). Read-only; nothing was edited.

**1. First sentence (question, harness, second lab): HOLDS.**
- `report/analysis.md` line 3 ("In short") asks whether a harness around an AI agent makes the estimate more accurate. Line 31 (section 1, "The question") says "How far can one trust a causal estimate that an AI agent built?". `docs/design/design-spec.md` line 36 (Goal) has the same "underlying question".
- The README does not make the harness include Codex. It names the harness as B and keeps the second lab apart ("whether a second lab's models ... add to that"). That matches the glossary in `report/analysis.md` lines 17-18: the harness is the interview/spec/build/audit workflow that B, C and C-all ran in, and the second lab is Codex.
- Minor: the design-spec Goal says "personal harness (Claude Code, plus Codex as a second lab)". It bundles Codex into the thing tested. The README follows the analysis's separation, which is the more precise one.

**2. "B against A is the one confirmatory comparison; ... C against B ... decided by a sealed prediction (P3)": HOLDS.**
- `analysis_plan/analysis_plan.md` line 69 says of B against A, "This is the only confirmatory test".
- The `results/comparisons.csv` row is labelled "B vs A (confirmatory)". The "C vs B" row is not.
- `predictions/ludovico.md` line 11 holds P3, "C adds little or nothing over B", and P1-P8 were sealed before the first run. `results/predictions_verdicts.csv` gives P3 as confirmed.
- `analysis_plan.md` line 80 says P3's condition "holds almost by construction" because C's answers equal B's. `report/analysis.md` line 228 repeats this: P3 is "confirmed only in the sense that nothing changed". The README's "decided by a sealed prediction" is accurate. It does not mention that P3 was nearly guaranteed.

**3. "Adding the second lab changed nothing: C's answers equal B's, up to rounding (P3, confirmed), and C-all ... was not more accurate."**
- **C equals B up to rounding: HOLDS.**
  - `results/arm_summary.csv`: RMSE 0.0210739049 for B and C, differing at about 1e-12. Coverage is 0.9567 for both and interval length 0.08584 for both, differing at about 1e-11.
  - `results/comparisons.csv`: the C−B mean difference is −1.1e-13 and its interval is ±4e-13.
  - `report/analysis.md` lines 116-119 and 228: the largest absolute difference between estimates is 5.0e-10, and V31 covers the intervals and individual effects.
  - P3 is confirmed in `results/predictions_verdicts.csv`.
- **"C-all ... was not more accurate": HOLDS, and understates the source.**
  - C-all's RMSE is 0.0236 against C's 0.0211, which is the point-value direction of "less accurate" (P9 refuted, `report/analysis.md` line 249). The comparator is C. The README does not say "than what"; a reader could take it as "than C", which is correct.
  - The paired C-all vs C interval is −7.7e-07 to 2.8e-04, so it reaches zero. `analysis.md` line 233 says "less accurate" holds for the point value only. "Not more accurate" is safe on both counts.
- **"Adding the second lab changed nothing": STRONGER THAN SOURCE, as a standalone claim.**
  - It holds for C. It does not hold for C-all, which is also "the second lab" (every finding accepted).
  - C-all differs from C in estimates, with a median movement of 0.24 of C's standard error (`analysis.md` lines 122-123). Its intervals are longer (0.121 against 0.086; median ratio 1.45), its coverage is 98.3% against 95.7%, and its RMSE is higher.
  - The second clause, "and C-all ... was not more accurate", partly covers this. It still reads as if C-all changed nothing, when the source says it changed the intervals and the point RMSE.
  - The source's own hedge is "C equals B ... only in the sense that nothing changed", scoped to C. The README's "changed nothing" has no such scope.
  - Also, P3's confirmation was nearly guaranteed by construction, which the README sentence does not say.

**4. Section 4 and the five checks: HOLDS, with a naming nuance.**
- The section 4 heading (`report/analysis.md` line 261) is "Limits and a validation protocol", not "A validation protocol".
- Inside it, a paragraph titled "A validation protocol, shown as one case." (line 269) has a table with exactly five numbered checks. The README's quote of the title is a truncation, but the content matches.
- `report/reflection.md` exists.
- The README says "what to ask of an agent before trusting its estimate". The protocol is worded "Checks to ask for when commissioning a causal analysis from an agent", and it notes that one run per arm does not support thresholds. Fine.

**Overall:**
- Holds: passages 1, 2 and 4.
- Does not fully hold: passage 3. "Adding the second lab changed nothing" is unscoped; it is true for C and false for C-all. Everything else in that sentence is supported.
- Not checked: the sources under `arms/`, and `error_analysis.md` V26, V31 and L2, which I read only through `analysis.md`'s citations.
`````
