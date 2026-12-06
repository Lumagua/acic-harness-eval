# Reader's check of the corrections of 3/12 in the analysis and the README

- **When:** 2026-12-03 11:31 to 2026-12-03 11:35 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 44 Bash.
- **Asked to check:** the changes of 3/12 in `report/analysis.md`, `README.md` and one cell of
  `docs/reflection_facts.md` (working tree, before the commit).
- **What was done with it, the same day.** Corrected with the reader's facts: the analysis's second paragraph said
  that sections 1 and 2 "were written before any score existed" with no qualification, and it now says "first written"
  and that every section was changed after the blind review of 30/11; what the earlier header stated and the new one
  does not (the date 25/11, the clause of 26/11 in "Isolation and order", the two models of the blind review) is now
  in the row of `report/VERIFIED.md`; the README's header says "Final version, 3/12/2026" instead of "the one
  submitted"; the row of `prompts/` no longer leaves it open what was replaced on 3/12.
- **Not changed:** "No agent arm is separated from the reference BART" stands for the four paired comparisons
  (A as the mean of its three runs, B, C, C-all), as section 3 says in full; the section-2 bullet cites L1 and then
  gives 1.45 "against C", next to L1's 1.44.
- **Not checked again:** the corrections above. The reader read the text before them; the analysis then went from
  2,500 to 2,499 words.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `c7ac06bfb1bc462c…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only reader with a clean context. Do not modify, create or delete any file in the repository, do not commit, and do not run any script of the repository that writes files (reading scripts such as `python3 tools/wc_sections.py report/analysis.md` are fine). Your own throwaway scripts go under /private/tmp/claude-501/s/592274572521/scratchpad/readerB/ only. Write your report in English.

Repository: /Users/monacelli/Documents/acic-eval (a student's course project: an experiment comparing pipelines built by an AI agent that estimate a causal effect on 231 simulated datasets; arms A1–A3 = the agent alone, B = the agent in a harness, C = B plus a second lab, C-all = exploratory, R-… = reference scripts). `report/analysis.md`, `README.md` and one cell of `docs/reflection_facts.md` were changed today (3/12/2026) in the working tree and are not committed. The diff against HEAD is /private/tmp/claude-501/s/592274572521/scratchpad/analysis_readme.diff; `git show HEAD:<path>` gives the earlier text. I wrote the changes; your job is to find what is wrong, stronger than its source, unsupported or dangling in them. Open the source each time; do not take my word.

A. `report/analysis.md`

1. New opening paragraph "In short" (four statements). Check each against sections 3 and 4 of the same file AND against the result files: `results/comparisons.csv` (the confirmatory comparison B against A; the comparisons of each agent arm with R-BART), `results/arm_summary.csv`, `results/posthoc_intervals.csv`, `results/predictions_verdicts.csv`. In particular: "No agent arm is separated from the reference BART on squared error" (which arms have a paired comparison with R-BART, and does any interval exclude zero?); "One run of the agent alone covered too little, and no check before the truth showed which" (compare with "What this answers" in section 4 and with row TR1 of `report/error_analysis.md`). Say if the short form is stronger than the body.
2. New second paragraph (what was written before the scores and what after). Compare it with the paragraph it replaces (HEAD, lines 3–7) and with `report/VERIFIED.md` (row `analysis.md`), and with rows E45 and E48 of `report/error_analysis.md`. List every fact the old paragraph stated that is now neither here nor in `report/VERIFIED.md` (for instance the clause on the date in "Isolation and order", written on 26/11, and the changes of 30/11 after the blind review, V51).
3. Section 2, "C's answers equal B's": "the three that would have changed the estimator and its interval". Sources: `notes.md` (section "T11 — how Codex enters arm C": the spec review, and "How the spec review was framed"), `docs/reflection_facts.md` (rows on E28), and the review itself, ~/acic-arms/C/logs/codex/20261119T161900-astra-spec-gpt-6-astra/last_message.md (findings 1, 3 and 4). The earlier text said "the estimator, its interval or its diagnostics": say which wording the sources support. Compare with row E28 of `report/error_analysis.md` and with `report/reflection.md`.
4. Three ratios near 1.4, which must each name their own comparison: (i) section 2, "the median per-dataset ratio of the interval lengths is 1.45" (C-all against C); (ii) section 3, "its mean interval length, 0.121, is 1.41 times C's"; (iii) in `report/error_analysis.md`, row TR3 ("on average 1.4 times as long as C's") and limit L1 (1.44 in the median, C-all after its last fix against C-all before it). Recompute (i) from the frozen answers: `git -C ~/acic-arms/C-all show c-all-freeze:answers/satt.csv` and `git -C ~/acic-arms/C show c-freeze:answers/satt.csv` (columns dataset_id, estimate, ci_low, ci_high); (ii) from `results/arm_summary.csv`. Say whether a reader could still confuse the three, and whether `report/reflection.md` ("widened the intervals by a median factor of 1.44") now finds its number in `report/error_analysis.md`, L1.
5. Section 4, table of the validation protocol: "the second lab's re-implementation agreed bit for bit on 76 of 77 files because the spec left it no room". Sources: rows V26 and L2 of `report/error_analysis.md`, `notes.md`.
6. Smaller rewordings in the diff ("The tables come from …", "none needing the truth", and any other): did any change the meaning?
7. Word count: `python3 tools/wc_sections.py report/analysis.md` (the limit is 2,500 words, table rows excluded). Report the number.

B. `README.md`

8. Table "Who wrote what" and the paragraph under it: seven control sessions; "the fourth (24–30/11) and the fifth (30/11–1/12) ran on Fable 5.2, the sixth (1–3/12) on Opus 5.5, the seventh (3/12) on Fable 5.2"; and which sessions wrote each file. Sources: the headings of `notes.md` (each carries a session id: e836e272, 0b010367, 9ef180f3, 4c55500b, dfe8c4ec, 95b60250; the seventh, 9287f035, is the session that wrote today's changes) and `git log --format='%h %ad %s' --date=short -- <file>` for who changed each document when. Note: the notes and commit messages of 1–3/12 call dfe8c4ec's work of 1/12 "the sixth session" and 95b60250 "the seventh"; by session id dfe8c4ec is one session (30/11–1/12), which makes 95b60250 the sixth. Say whether the README is now consistent with the ids, and compare its count, dates and models with the paragraph "Who is who" of `report/error_analysis.md`.
9. Map of the repository, row `prompts/`: "the two prompts of the earlier Reflection page, the one replaced on 3/12 (`reflection_codex.md`, `reflection_codex_revision.md`)". Check that the files exist and that this is what they are (`notes.md`, sections of 30/11 and 3/12; `report/VERIFIED.md`, row `reflection.md`).
10. Every path the README names: does it exist in the working tree? (`git ls-files` for tracked ones; say which named paths are untracked or missing.) And every reference from the README to a row id or a section of `report/error_analysis.md` (V…, E…): does the row say what the README says it does?
11. The header says "Version of 3/12/2026, the one submitted" and that the Reproduce commands "were tried in a fresh clone of a trial build on 3/12": check against the receipt named in the section "Reproduce the headline number" (`logs/verifiche/`, id `reproduce-clone-trial`).

C. `docs/reflection_facts.md`: one cell now cites "EA, 1.4 and 1.7". In `report/error_analysis.md` (working tree) are the checks it speaks of (those of 23/11, and V41 and V42) in sections 1.4 and 1.7?

Report format: one numbered list following the points above. For each statement: SUPPORTED, STRONGER THAN ITS SOURCE, WRONG or NO SOURCE FOUND, with the file and line (or the command and its output) you relied on. Then a short list of what you did not check. Be specific and brief; no praise, no summary of the project.
`````

## Report

`````text
READER B REPORT (read-only; throwaway files only in /private/tmp/claude-501/s/592274572521/scratchpad/readerB/)

A. report/analysis.md

1. "In short" (lines 3-6)
 a. "Confirmatory test does not separate B from A; the prediction that B would clearly win is refuted": SUPPORTED. comparisons.csv "B vs A (confirmatory)": mean_diff 1.05e-4, CI -6.4e-5 to 2.4e-4. predictions_verdicts.csv P1 refuted. Section 3 says the same.
 b. "No agent arm is separated from the reference BART on squared error": SUPPORTED, with a small gap. comparisons.csv has paired comparisons with R-BART for A (the mean of three runs), B, C and C-all. All four CIs contain zero: A -1.19e-4 to 1.4e-5; B -1.79e-4 to 2.43e-4; C the same as B; C-all -7.5e-5 to 4.4e-4. There is no paired comparison for A1, A2 or A3 alone, so "no agent arm" covers only A as a mean. Section 3 says "the seven paired comparisons" and is precise; the short form is a little broader than the body. The linear reference does separate (all four CIs exclude zero), but the sentence names BART only.
 c. "which is not equivalence; they differ in their intervals": SUPPORTED (section 3 table and the posthoc intervals).
 d. "One run of the agent alone covered too little, and no check before the truth showed which": SUPPORTED, same wording as "What this answers" (section 4). TR1 in error_analysis.md (line 323): "no", each run's own check was on a few self-simulated datasets (A1 17 of 18, A2 11 of 12, A3 0.967 on 30 datasets its rule was tuned on). A1's coverage is 79.7% (arm_summary.csv). "Too little" is relative to 95%; R-BART has the same shortfall (87.4%). The validation table's "yes" in row 1 concerns B and C-all, not A. The short form is not stronger than the body.

2. Second paragraph (lines 8-10) against the old HEAD paragraph, VERIFIED.md row analysis.md and E45/E48
 - WRONG as an unqualified sentence: "Sections 1 and 2 were written before any score existed". Sections 1 and 2 were edited after the scores.
   - Section 2's "Isolation and order" clause "the date set for the opening is reached" was added on 26/11 (git show 83a8ac8 changed "the date is 29/11" to this; the 26/11 commit message of 83a8ac8 and the old header both say so).
   - Commit 2d1a759 (30/11) rewrote many passages of sections 1 and 2 (hunks at old lines 38-150). VERIFIED.md says the 30/11 evening changes were "in every section".
   - The old paragraph disclosed both; the new one discloses neither.
 - Facts the old paragraph stated that are now neither in analysis.md nor in VERIFIED.md:
   (i) the 26/11 clause in "Isolation and order". VERIFIED has nothing on it (grep "clause"/"Isolation" finds nothing).
   (ii) "after two models read the four documents blind" and "the passages they found missing or too strong were changed" (V51). VERIFIED.md has "Changed on the evening of 30/11, after the final blind review, in every section", but not "two models", and analysis.md now carries only the coverage-interval addition.
   (iii) the date 25/11/2026 for sections 1 and 2. VERIFIED says "Checked on 25/11", which is about the check, not the writing.
   (iv) "the checks are in error_analysis.md, part 1". Replaced by "Each number names its file".
   (v) "after the scores of all arms were opened together". Now "after their opening on 26/11", which is fine.
 - Still correct: 29/11 versus 26/11 (E45: "three days before the date written in the sealed plan"), and the coverage intervals on 30/11 outside the plan (E48).
 - error_analysis.md now has a full "When each part was written" section (lines 335-357) covering 24-26/11, 30/11, 1/12 and 3/12. analysis.md has no such section.
 - VERIFIED.md was NOT modified in the working tree (git status). Its analysis.md row still says 2,495 words and an old hash, and does not mention the 3/12 changes (new paragraph, rewordings, "76 of 77").

3. "the three that would have changed the estimator and its interval"
 - SUPPORTED. Wording "estimator and its interval" is in E28 (error_analysis.md line 274: "the group that would have changed the estimator and its interval (findings 1, 3 and 4)"), in docs/reflection_facts.md line 81 (same words), and in report/reflection.md line 18 ("estimator and its intervals").
 - notes.md says only "would have changed the estimator (1, 3, 4)", in the T11 summary and in "How the spec review was framed".
 - The review (last_message.md): finding 1 is the interval/variance, finding 4 is the learner (estimator), finding 3 is clipping, which breaks double robustness and biases the point estimate while the SE ignores it. Its proposed change for 3 is a sensitivity analysis plus a qualification. "Diagnostics" in the old text had no source in the logs; it is arguable only for finding 3's proposed fix.
 - New wording is the better supported one. VERIFIED.md row reflection.md (30/11) had noted that "the three that would have changed the estimator" was narrower than the analysis's wording; the analysis now matches E28.

4. The three ratios near 1.4
 - (i) 1.45, section 2: SUPPORTED. My recompute from c-all-freeze and c-freeze answers/satt.csv (231 ids matched): median per-dataset ratio of interval lengths 1.4461. The mean of the ratios is 1.484. notes.md line 476 also says "median 1.45".
 - (ii) 1.41, section 3: SUPPORTED. 0.12108/0.08584 = 1.4106 (arm_summary.csv). Recomputed from the frozen answers: 0.6593/0.4657 raw SD-scale values, 1.4156 in raw units, which is a different scale; the arm_summary ratio is the right one.
 - (iii) L1's 1.44: SUPPORTED. Commits 388dca7 over 5df7926 of C-all (answers/satt.csv): range 1.095 to 2.145, median 1.4355, so "1.10 to 2.15, 1.44 in the median". This compares C-all after its last fix with C-all before it, not with C. TR3 says "on average 1.4 times as long as C's (mean length 0.121 against 0.086)", the ratio of mean lengths; the mean of per-dataset ratios would be 1.48, so "on average" is ambiguous but the parenthesis fixes it.
 - Confusion risk: analysis.md labels (i) and (ii) differently and does not mention 1.44. But the section 2 bullet cites L1 ("error_analysis.md, L1") and then gives 1.45 "Against C". A reader who follows the cite finds 1.44 (a different comparison) and 1.45 next to it. A short tag such as "the widening itself is 1.44 (L1)" would remove it.
 - reflection.md line 14, "widened the intervals by a median factor of 1.44": it now finds its number in error_analysis.md L1 (line 238). HEAD's L1 had no such number (HEAD only had TR3's 1.4). reflection_facts.md line 45 also has 1.44, and line 46 has 1.45 for C-all against C.

5. "agreed bit for bit on 76 of 77 files because the spec left it no room": SUPPORTED, as an interpretation. V26 (line 107): "76 of 77 identical bit for bit". L2 (lines 243-246): the executable contract "leaves no room for a different but valid implementation". notes.md line 336 ("Reading"): leaves no room for seed noise. Two caveats:
 - The 77th file was not identical (max |Δ/SE| 0.018), so "no room" is the control session's reading, not a measured fact.
 - "left it no room" is shorter than L2's "no room for a different but valid implementation".

6. Other rewordings: no change of meaning.
 - "none needing the truth" is the same.
 - "The tables come from X, laid out by script from results/" for "copied from X, which a script lays out from the files in results/": same, apart from the loss of "copied" (trivial).
 - "covers 98.3%; its mean interval length, 0.121, is 1.41 times C's" clarifies an ambiguous original.
 - "median per-dataset ratio" clarifies.
 - The one meaning change is the drop of "or its diagnostics" (point 3), which is supported.
 - The one loss of information is the header (point 2).

7. Word count: 2,500 by python3 tools/wc_sections.py ("2500 total without table rows"; 108 words before the first section). It is exactly at the limit, with zero slack. VERIFIED.md still says 2,495.

B. README.md

8. Control sessions
 - SUPPORTED. The README now matches logs/model_calls.csv (lines 87-97):
   - e836e272, 16-18/11, Opus 5.5 (first)
   - 0b010367, 18-24/11, Opus 5.5 (second)
   - 9ef180f3, 24/11, Opus 5.5 then Fable 5.2 (third)
   - 4c55500b, 24-30/11, Fable 5.2 (fourth)
   - dfe8c4ec, 30/11-1/12, Fable 5.2 (fifth)
   - 95b60250, 1-3/12, Opus 5.5 (sixth; its notes call it "the seventh")
   - 9287f035, 3/12, Fable 5.2 (seventh)
 - README lines 160-163 and error_analysis.md "Who is who" (lines 28-32) agree on count, dates and models.
 - Who wrote each file, by `git log -- <file>` and the notes headings:
   - analysis.md: fourth (e118eea, 9e72ec3, 83a8ac8, 7d791ce); fifth (2d1a759, 8e918fb); sixth (031a13e, the V52 sentence); seventh (working tree). Correct.
   - error_analysis.md: third (36d780c, 24/11) to seventh. Correct.
   - README.md: the submission README was first drafted 25/11 (233209b) by the fourth, so "fourth to the seventh" is right. README.md existed since 16/11 (ac1765d) as a different, short evaluator README by the first session, which the row ignores. Trivial.
   - recompute scripts: Codex on 30/11 (7d791ce); fifth (2d1a759). Correct.
 - Remaining inconsistency, outside the README: notes.md line 1758 and the commit messages (e.g. 8e918fb "sixth control session, dfe8c4ec") still use the old numbering. logs/model_calls.csv explicitly notes this.

9. prompts/ row: SUPPORTED. Both files exist and are tracked (prompts/reflection_codex.md, prompts/reflection_codex_revision.md).
 - reflection_codex.md is "Write the one-page Reflection" for Codex, 30/11 (notes.md line 1370; commit 3e9c1bd).
 - reflection_codex_revision.md is "Revise ... You wrote it on 30/11 and the student approved it" (notes.md line 1559; commit 2d1a759).
 - The page they produced was replaced on 3/12 by Ludovico's own page (VERIFIED.md row reflection.md; notes.md 03/12). The row's phrase "the one replaced on 3/12" is slightly ambiguous: it is the page that was replaced, not the prompt.
 - Ludovico's 3/12 session has no prompt in the repo (record kept outside it, notes.md).

10. Paths and row references
 - Every path the README names exists in the trial build ~/acic-build-trial, except tools/reproduce_in_clone.py. That file is tracked at HEAD (commit 496dfcf, after the trial's source commit d74ec7a), so a build from HEAD will include it.
 - In the evaluator working tree several named paths are absent or untracked, by design. README describes the submission tree that build_repo.py makes:
   - arms/* (arms live in ~/acic-arms).
   - harness/ (built from provenance/harness_as_run).
   - provenance/FREEZE.md, agent_data_sha256.csv, redaction_log.csv (generated by the build).
   - truth/datasets.csv, scores/, answers/ (exist, but gitignored; the build copies them).
   - Everything else the README names is tracked: results/, checks_spreadsheet/compare.py, test_*.py, r_freeze/, logs/verifiche/.
 - Row ids, all SUPPORTED:
   - E45 (scores opened 26/11, not the sealed 29/11)
   - V51 (the blind review)
   - E48 (post-hoc coverage intervals)
   - V41 (arithmetic only, "not that each estimate was paired with the right truth")
   - V47 (join by id, no scorer)
   - V48 (regeneration, R 4.2.3)
   - E49 (R 4.4.0 gives other data)
   - V50 (post-hoc intervals)
   - V52 (spreadsheet recompute)
   - V42 (four random claims; Codex then the control session)

11. Header and receipt
 - "Commands were tried in a fresh clone of a trial build on 3/12": SUPPORTED.
   - logs/verifiche/20261203-121446-305085-reproduce-clone-trial-60186/: id reproduce-clone-trial, exit 0, "esito: superato" (basis: exit code only), tracked.
   - log.txt: the three commands each exit 0, "clone unchanged after the three commands: yes", clone of ~/acic-build-trial at ad57117.
   - The receipt records the evaluator at d74ec7a. The script says scores/ is rewritten with the same bytes (comment in tools/reproduce_in_clone.py lines 10-11).
 - "Version of 3/12/2026, the one submitted": STRONGER THAN ITS SOURCE. notes.md 03/12 12:15 says still open: the push, the final build, the receipt `reproduce-clone` on the final build, upload on 4/12. The receipt covers a trial build that predates today's text changes. The sentence is written as if the submission had happened. This header text is not in the diff but is the README's claim.

C. docs/reflection_facts.md: SUPPORTED.
 - "EA, 1.4 and 1.7" is right in the working tree.
 - V41 and V42 are in 1.7 (lines 171-179; the intro says V41, V47, V52 and V42 were gathered there).
 - The 23/11 checks on B and C (V21-V23, "control session, 23/11", lines 102-104) are in 1.4 (lines 98-145).
 - The old "1.6" would now point to "Against the truth" (V44-V46). Nothing else in README, analysis.md, reflection.md or reflection_facts.md cites 1.5-1.8 by number, except analysis.md "1.4" (correct).

NOT CHECKED
 - The other analysis.md numbers outside the points above (sections 1-2 prose, P4 contrasts, costs, forecasts_check, PEHE).
 - The other changes in the working-tree error_analysis.md diff (118 lines) and in logs/model_calls.csv, tools/make_record_subagent.py, model_calls_index.py.
 - VERIFIED.md hashes and test_report_verified.py (I did not run them, since they may write).
 - The Italian PROJECT_MEMORY.
 - The contents of ~/acic-build-trial beyond file existence.
 - The README's other sections (what is and is not in the repository, "Reproduce" part 1, the table of results).
 - Whether the untracked logs/control_checks/2026-12-03-readers-*.md files are intended for the commit.
`````
