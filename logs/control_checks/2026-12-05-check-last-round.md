# Source check of the last round of changes (5/12, night)

- **When:** 2026-12-05 22:02 to 2026-12-05 22:05 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 36 Bash.
- **Asked to check:** every passage changed in the last round of 5/12 (14 small changes from a final check of the build of 22:29, chosen by Ludovico; the new sentences of the README shown to him in this session before they were written): in the README a paragraph on what makes the test checkable, the rubric axes beside each part, the syllabus in the table of permissions, the brief's ideas 8 and 9 and its end output of 16/11, the last Reproduce receipt; in the analysis two small changes; in the error analysis three; two sentences in `arms/README.md`; the note on Haiku in the index; the Reflection reordered. Asked not to propose wording for the Reflection.
- **What it found:** one wrong number, in V51: the 14 gaps flagged by both join 15 distinct rows of Fable's, not 17 (two rows of Fable's are in two gaps each). Four sentences stronger than their source: "the one confirmatory comparison, sealed before the first run" (the prediction was; the analysis plan's rule was sealed on 24/11); "have the same kind of limit" for V41 and V52 (V41's row does not say what it shares); "those runs had no step that writes them" (for B-try1 an inference from E17); the index's note that Haiku's call was Claude Code's own (the record gives token totals, not the call's purpose). Everything else holds against the sources, the syllabus and the brief included; the Reflection's words are the same, only reordered, in the order of L1.
- **What was done with it:** the control session recounted the rows of the decisions file (16 of Astra's, 15 of Fable's, distinct) and corrected V51; the four sentences were rewritten with the reader's facts ("whose prediction was sealed before the first run"; V41 and V52 "start from the same inputs as what they check, and their rows say what that leaves unchecked"; the A runs' prompt names neither file, checked, and in B-try1 the build and audit steps never ran, E17; Haiku "appears only in the token totals… what that call was for is not recorded"). **Not checked again by a reader:** those five corrections.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `7dc021412c0cc81e…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a read-only checker with a clean context. Do not edit, create or delete any file; do not run git commands that change anything. Report in English.

Repository: /Users/monacelli/Documents/acic-eval. Uncommitted changes in README.md, arms/README.md, report/analysis.md, report/error_analysis.md, report/reflection.md, model_calls_index.py and logs/model_calls.csv. See them with `git diff --word-diff`. Some sources exist only in the built copy /Users/monacelli/acic-harness-eval-final (arms/*, provenance/FREEZE.md, harness/); use it for sources (it predates these changes). Course documents, outside the repository: /Users/monacelli/Documents/Data_Science/20595-business-analytics/individual-ai-project/fonti/Syllabus-DSBA-20595-2026.pdf and Individual-AI-Project-Brief.pdf (read with `pdftotext -layout <pdf> -` piped to grep or sed).

For EVERY changed passage give a verdict: HOLDS / STRONGER THAN SOURCE / WRONG / NO SOURCE, with file and line of the source. Do not propose wording unless a statement is wrong. report/reflection.md is the author's own text: for it only say whether the words are the same as before (only reordered) and whether the new order matches the order of events in report/error_analysis.md, L1, and docs/reflection_facts.md.

In particular:
1. README: the paragraph "What makes the test checkable…": check against predictions/, provenance/FREEZE.md (seal times), report/error_analysis.md V15 and V16, and the "Reproduce the headline number" section.
2. README: the new column of rubric axes and weights in "Where to find each part": check against the syllabus, Appendix B (axes and weights) and its description of each axis. Is mapping the error analysis to "Verification" and VERIFIED.md to "Verification" fair to the descriptions?
3. README: the permissions table: the sentences on the syllabus naming Claude Code, ChatGPT Edu and Codex among the course's tools and listing Codex and Claude Code for the sessions on coding agents on 16/11 and 19/11. Check the syllabus text and calendar. Is "it does not say which agent this project may use" accurate? Does any sentence say more than the syllabus (for example imply a permission)?
4. README: the paragraph on the brief's ideas 8 and 9 and the end output of 16/11. Check the wording of the brief; that A1–A3 are three independent fresh sessions (README, report/analysis.md); that Codex's review in C was of the spec and the method (report/error_analysis.md V29, V30), with 12 findings on the spec, 4 accepted and 8 rejected; that V41 is a script Codex wrote, V47 a script that starts from the answers and the truth, V52 a spreadsheet, all after the scores. It must not say who ran V52; flag it if it does.
5. report/analysis.md: "the one confirmatory comparison, sealed before the first run" — was the confirmatory comparison (B against A, P1 and its rule) sealed before the first run? Distinguish the prediction (P1, sealed 16/11 before the A runs) from the analysis plan's decision rule (sealed 24/11). Is the new phrase accurate, or stronger than the source?
6. report/error_analysis.md: (a) the sentence on V41 and V52 "have the same kind of limit, and their rows say what each shares with what it checks" — read rows V41 and V52: do they each say what they share with what they check, and is it the same kind of limit as L1/L2 (a check sharing input with what it checks)? (b) V51: "these are gaps, not rows: the 14 join 16 of Astra's rows and 17 of Fable's" — recount from logs/control_checks/2026-11-30-final-blind-review-decisions.md, section 1 table (columns Astra and Fable). (c) the seventh control session on Opus 5.5 for its last turns of 5/12: consistent with README.
7. README "Reproduce": "the last run before this build was on 5/12, on the build that preceded it (receipt `reproduce-clone` of 5/12, 22:29)". Check logs/verifiche/ for that receipt and its log.
8. arms/README.md, the new paragraph: data/raw empty in every arm of the build; each arm's data/README.md describing 77 + 231 files; generate.R and seeds.json; that mistakes.md in A1, A2, A3 and B-try1 is byte-identical to arm_template/mistakes.md (here, in this folder), and plan.md in A1–A3 is byte-identical to the analyst template (`git -C /Users/monacelli/my-analysis show b0cac67:plan.md`); "those runs had no step that writes them" — check against how A runs and B-try1 are described (report/analysis.md arms table; report/error_analysis.md E17); does B-try1 have a plan.md that is filled? Is "provenance/FREEZE.md lists what each freeze covers" accurate?
9. logs/model_calls.csv rows of A1, A2, A3: the note on a Haiku call. Check in /Users/monacelli/acic-harness-eval-final/arms/A1/logs/claude/*.jsonl (search "modelUsage" and the model of each assistant turn) and runs.jsonl.
10. Run `python3 test_report_verified.py` and give the word counts (sha256 FAILs are expected).

End with: holds / does not hold / not checked.
`````

## Report

`````text
Verdicts per changed passage. One passage is WRONG: V51's "17 of Fable's" should be 15. Four are partly stronger than their source (items 5, 6a and 9, and the arms/README closing clause in item 8).

**1. README, "What makes the test checkable…" (README.md:15): HOLDS.**
- V15 (error_analysis.md:121) and provenance/FREEZE.md "Seals" table: P1–P8 and the forecasts sealed 16/11 17:29+01:00 (`fb4dc4f`). The A runs started 2026-11-16T17:05:14Z, which is 18:05 local. P9–P12 sealed 19/11 22:20 (`f47388e`). C-all's folder was created 22:34.
- The plan was sealed 24/11 14:49 (`1d56e67`), after every agent arm was frozen (A 16/11, B 18/11, C 19/11, C-all 22/11). Scores were opened 26/11. "After the arms' answers" is supported by FREEZE.md and analysis.md:75 and :295. The V16 row itself does not say it.
- "Three commands" matches the Reproduce section.
- Caveat: the seal times are local commit times. FREEZE.md, "What this does not prove", says a third-party date exists only for 24/11.

**2. README, rubric-axis column (README.md:19-26): HOLDS.**
- Syllabus Appendix B (syllabus text, line 307 onward): Verification 20%, Analysis 50%, Reflection 30%.
- Error analysis → Verification fits the description "What you checked, how you checked it, and against what" (the V-rows have those columns). It also holds the errors and their causes, which overlaps the Reflection description.
- VERIFIED.md → Verification is looser. It records checks of the report files, not tests of the agent's output. It is defensible as "what you checked, how", but it is the weakest of the mappings.

**3. README, permissions table (README.md:37-38): HOLDS.**
- Syllabus line 37: students "will use ChatGPT Edu, Codex and Claude Code to analyse data, build assistants and run agents".
- Calendar: Mon 16/11 and Thu 19/11 "Coding Agents & Evaluation I/II" list "Codex / Claude Code" as tools.
- The word "OpenCode" does not appear in the syllabus, so "it does not say which agent this project may use" is accurate. The OpenCode wording is in the brief.
- No sentence implies a permission. "The syllabus names Codex in the same places" is also true.

**4. README, ideas 8 and 9 and the 16/11 end output (README.md:31): HOLDS.**
- The brief's idea 8 is "Three fresh sessions… answer the same question on their own".
- Its idea 9 is "a second, fresh session audits it line by line, and you decide which criticisms hold".
- The 16/11 end output includes "Your headline number recomputed without the agent".
- A1–A3 are "three independent runs" (README.md:42). They are separate headless sessions with separate session ids in arms/A*/logs/runs.jsonl.
- Codex's review covers the spec and the method (V30, error_analysis.md:147). Astra's 12 findings on the spec, with 4 accepted and 8 rejected, are in error_analysis.md:175 (E28) and analysis.md:116.
- V41 is a script Codex Terra wrote and ran on 30/11 (row 214). V47 starts from `answers/` and `truth/datasets.csv` (row 216). V52 is a spreadsheet dated 1/12 (row 217). All are after 26/11. The README does not say who ran V52.
- Note: V29 (Claude audit sessions on each harness build) resembles idea 9 more closely than V30. The README's "in part" and "not line by line" cover this.

**5. analysis.md:5, "sealed before the first run": HOLDS for the prediction and its refutation rule, but the phrase is a little stronger than the source for the full test.**
- predictions/ludovico.md:9 (sealed 16/11) already contains P1 and its refutation condition: "mean paired difference in squared error B − A… 95% cluster bootstrap interval excludes zero". analysis.md:44-46 and V15 support this.
- The averaging of A's three runs, the seed and the missing-answer rule are in analysis_plan/analysis_plan.md, §2-3. That plan was sealed 24/11 (V16, analysis.md:74-76, :295).
- The "In short" sentence does not separate the two, so a reader could take it as "the whole decision rule was sealed before the first run". That reading is false.

**6. error_analysis.md.**
- (a) V41 and V52: HOLDS for V52, partly for V41.
  - V52 (row 217) says outright "Both share the inputs and the definitions, so this checks the joins and the arithmetic, not the definitions".
  - V41 (row 214) says it starts from the per-dataset `estimate`, `satt` and `sd_y`, and that it does not check "that each estimate was paired with the right truth". It does not use the word "share".
  - The kind of limit matches L1/L2: the check shares its input with what it checks. Decisions file B1 states that V41 starts from `scores/<arm>/datasets.csv`, which score.py wrote.
- (b) V51 (row 245): WRONG on the Fable count.
  - The recount comes from section 1 of the decisions file, columns Astra and Fable, rows B1–B14.
  - Astra: 16 row-ids (V1, V2, V3, V5, V6, V7, A1, R4, X3, A2, A3, A4, A5, A7, A9, X1). This is correct.
  - Fable: 17 mentions but only 15 distinct rows. V-2 appears in both B1 and B3, and A-10 in both B8 and B13. It should read "15 of Fable's".
  - The other figures check out. The union across sections is 25 Astra and 42 Fable rows. There are 14 gaps flagged by both and 44 S rows flagged by one.
- (c) Seventh control session (line 401): HOLDS.
  - README lines 293-295 say the same.
  - model_calls_index.py:312 matches.
  - The transcript `9287f035` shows Fable 5.2 from 3/12 11:18Z and Opus 5.5 from 5/12 20:25Z to the last turn.

**7. README, Reproduce, "receipt `reproduce-clone` of 5/12, 22:29": HOLDS.**
- logs/verifiche/20261205-222910-878515-reproduce-clone-26893/ exists. Its ricevuta.json has start 22:29:10, exit code 0 and status "superato". log.txt names the clone "of /Users/monacelli/acic-harness-eval-final at 4c3f656", reports all three commands exit 0, and ends "clone unchanged… yes".
- That is the build preceding the current one (commit 56d70b4 says the same).

**8. arms/README.md, new paragraph: HOLDS, one clause stronger than its source.**
- data/raw holds only `.gitkeep` in A1, A2, A3, B, B-try1, C and C-all. Each arm's data/README.md says "(77 files)" and "(231 files)". FREEZE.md says 308 data files, rebuilt by `generate.R` from `seeds.json`.
- `mistakes.md` is byte-identical to `arm_template/mistakes.md` in A1, A2, A3 and B-try1 (checked with `cmp`).
- `plan.md` in A1, A2 and A3 is byte-identical to `git -C /Users/monacelli/my-analysis show b0cac67:plan.md`.
- B-try1's `plan.md` is filled (7,534 bytes, with the Idea, Question and Theory written out). The paragraph only claims A1–A3 for `plan.md`, so that is fine.
- "No step that writes them": prompts/arm_A.md never mentions `mistakes.md` or `plan.md`. For B-try1, E17 says the build and audit skills never ran, which makes the claim plausible but inferred.
- "provenance/FREEZE.md lists what each freeze covers" holds. It lists the answers, src and results tree hashes per arm, and notes B-try1 has no answers.
- Minor: `data/README.md` exists only in the seven agent arms, not in R-* or probe.

**9. logs/model_calls.csv A1/A2/A3 and model_calls_index.py: HOLDS for the facts, STRONGER THAN SOURCE for the cause.**
- Each A1, A2 and A3 transcript (arms/A*/logs/claude/*.jsonl) has a result record with `modelUsage`. The record shows claude-haiku-5-5 at inputTokens 1304, outputTokens 19, costUSD 0.00014. The assistant turns are all claude-opus-5-5 (A1 76, A2 97, A3 161; no Haiku turn). runs.jsonl lists models_used ["claude-haiku-5-5","claude-opus-5-5"].
- "One short call made by Claude Code itself… not part of the analysis" is an inference. `modelUsage` gives token totals, not the number of calls or their purpose. That is plausible given the identical 1304/19 in all three runs, but it is not stated in the source.

**report/reflection.md.**
- Words unchanged. One clause, "After the prespecified remedy failed", moved from the start of the next sentence to the front of "the agent widened the intervals…". "The" became "the" and "my" became "My".
- The new order matches error_analysis.md L1 (lines 288-290): the prespecified fallback left both cells failing, then the agent widened the intervals by a constant calibrated on the same runs.
- docs/reflection_facts.md:37-38 agrees: the first fallback was applied and the gate still failed on the same two cells, then the second fallback widened the intervals with β = 0.0193.

**10. `python3 test_report_verified.py`.**
- analysis.md: 2989 words (limit 3000).
- reflection.md: 500 words (limit 500).
- Four FAILs, all "changed since its row was written": analysis.md, error_analysis.md, reflection.md and ../README.md. These are the expected hash failures. The test prints no word count for error_analysis.md or README.

**Also seen:** the deletion in analysis.md:180 of "the RMSE intervals appear in a document here for the first time" makes no claim, so there is nothing to check.

**Holds:** 1, 2, 3, 4, 6c, 7, reflection reorder. Item 8 holds apart from its closing "no step that writes them" clause for B-try1, which is inferred.
**Holds with caveat (stronger than source):** 5 (item 5 above), 6a (V41 does not say "shares"), 9 (cause is inferred).
**Does not hold:** 6b, "17 of Fable's" (it is 15).
**Not checked:** nothing in the list. Item 8's B-try1 clause is inferred, not read from a step list.
`````
