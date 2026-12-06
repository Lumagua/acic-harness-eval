# Where the pushed build undersells its strengths (5/12, night)

- **When:** 2026-12-05 22:27 to 2026-12-05 22:28 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 9 Bash, 4 Read.
- **Asked:** read-only reading of the pushed build (head 8103bb0) in a fresh clone; where the documents undersell true strengths, and duplicated hedges; asked to stay true to the files.
- **What was done with it:** the control session verified the proposals it kept on the sources; Ludovico chose five (A–E), applied late on 5/12 and checked by another reader; proposals that would add analysis after the scores, rewrite the Reflection or remove a limit were not taken.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `53e01aad0d053cc5…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only reviewer with a clean context. Do not edit, create or delete files. Work in the clone at /private/tmp/claude-501/s/592274572521/scratchpad/clone_final5 (a submitted student repository for an Individual AI Project, commit 8103bb0). It will be graded by an AI agent on: Analysis 50% (appropriate to data and question, results interpreted correctly), Reflection 30% (what went wrong, why, what it implies for relying on the agent next time), Verification 20% (what was checked, how, against what; evidence the agent's output was tested rather than accepted).

Your role: the student's advocate, honest. Find where README.md, report/analysis.md and report/error_analysis.md UNDERSELL true strengths of the work: a strength stated late, buried in a long sentence, hedged more than the source requires, or not stated at all although the files prove it (for example: predictions sealed before runs, a reference arm with no agent, recomputations of the headline number, tests that make the recomputation fail on a wrong pairing, receipts, a clean-clone reproduction, a negative result reported as such). Also find hedges or self-criticism that are repeated more times than needed, where one clear statement would do (do not propose removing any limit, error row or negative result: only duplicates of the same statement in the same document).

Constraints: every proposal must stay true to the files; cite the file that proves the strength. No proposal may overstate a result, soften a limit, or remove an error or a negative finding. Do not touch report/reflection.md (the student's own text).

Report up to eight proposals ranked by likely effect on the grade: file:line, current text quoted, exact replacement in English, the evidence file, and which rubric axis it serves. Then list any duplicated hedges you found, with all their locations. Report in English, concise.
`````

## Report

`````text
Review of README.md, report/analysis.md and report/error_analysis.md. Read-only; I did not touch reflection.md. Line numbers are the Read line numbers of each file. The README, analysis and error_analysis texts I read matched the clone at 8103bb0. I opened the receipt folder and the "reproduce-clone" receipt names only, not the contents of any receipt. I did not open the CSVs.

## Proposals, ranked by likely effect on the grade

**1. README l.15: the verification evidence is a trailing clause, and the strongest facts are missing.** (Axis: Verification 20%, and Analysis credibility.)
- Current: "the headline number can be recomputed from a clone with three commands ("Reproduce the headline number")."
- Replace with: "the headline number was then recomputed by three routes (a Codex script, a script that joins each arm's answers to the truth without the scorer, and a spreadsheet) and agrees with `score.py` within 1e-9; the pairing check exits 1 when two answers or two true effects are exchanged; a fresh clone reproduces it with three commands, each exiting 0 and leaving the clone unchanged."
- Evidence: error_analysis V41, V47 and V52 (rows at l.214, 216, 217). V47 states "with two answers exchanged ... exits 1 (`test_recompute_from_answers.py`, 4 of 4)". README l.129-131 gives the clone run (receipt `reproduce-clone-trial`).
- Wording is kept to "three routes", not "independent". V41 shares its input with the scorer, as error_analysis l.219 says.

**2. analysis.md l.297: a strength is filed as a limit and stated bare.** (Axis: Verification and Analysis.)
- Current: "The headline number was recomputed three times, all after the scores (V41, V47, V52)."
- Replace with: "The headline number was recomputed three times by different routes (V41, V47, V52), all after the scores, so none could have shaped the design. All three agree with `score.py` within 1e-9. V47 pairs each answer with its truth itself and fails on a wrong pairing; V41 and V52 share inputs with the scorer, which their rows say."
- Section 3 (l.152-158) never mentions any recomputation. Add after l.158: "(Recomputed three ways; see section 4 and V41, V47, V52.)"
- Evidence: error_analysis l.214-217.

**3. error_analysis l.23-26, "Where the agents' output was tested rather than accepted": it lists check types, and what they caught comes only as a pointer to 2.4.** (Axis: Verification, also Reflection.)
- Current end of paragraph: "What each kind of check caught is in 2.4."
- Replace with: "Examples of what they caught: a reader with a clean context found 3 errors and 4 missing outputs in the analysis code before any score (V39, E33); a re-run that took four seconds exposed a check that could not fail (E50); an audit found B's claim of a byte-identical rerun weaker than its evidence (E5); the evaluator's own scorer, lock and analysis code were tested before any score (V5 20 tests, V18 23, V38 81) and the opening script was rehearsed on a made-up truth (V43). What each kind of check caught is in 2.4."
- Evidence: rows V5, V18, V38, V39, V43, E5, E33, E50 in error_analysis.
- These facts sit in table cells. The README mentions the rehearsal only in the map (l.218), and analysis.md never does.

**4. README l.15 and l.150-152: V49 is not in the README, and V48 is placed late.** (Axis: Verification.)
- Add one sentence to "Reproduce the headline number", after l.139: "B's and C's answers were also re-run from outside their arm on all 231 datasets and came out byte for byte identical (V49)."
- Evidence: error_analysis V49 (l.13 of the 1.8 table) and l.25 of the head.
- A1-A3 were re-run on 3 datasets each, so write "A1-A3 on three datasets each" if the sentence covers them. Do not extend the claim to all A runs.

**5. README l.112-113: the prediction scorecard is stated as what held, with the 9 refuted left implicit.** (Axis: Analysis and Reflection.)
- Current: "Three of the twelve predictions were confirmed: that C would add nothing over B, that C-all's check would fail at least once, and that C-all would answer every dataset".
- Replace with: "Nine of the twelve predictions were refuted, among them the confirmatory one (P1) and Ludovico's own sealed forecasts of A's coverage (P2) and of which settings err most (P4); three were confirmed: that C would add nothing over B, that C-all's check would fail at least once, and that C-all would answer every dataset."
- Evidence: analysis l.241-256 and error_analysis TR4 (l.157). Rules were sealed before the runs.
- The stronger phrasing states the negative result first, as the sealed rules require.

**6. analysis.md l.152-154: the confirmatory test does not say that its decision rule was sealed before the first run.** (Axis: Analysis.)
- Current: "The rule asked for an interval entirely below zero; this one contains zero".
- Replace with: "The rule, sealed on 16/11 before the first run (V15), asked for an interval entirely below zero; this one contains zero".
- Evidence: error_analysis V15 gives the seal time, 16/11 17:29, before the A runs at 18:05. The Reflection says the same.
- The "In short" paragraph says "prediction sealed". Say once that the refutation rule was sealed too.
- Limit: the plan's rules for the verdicts were sealed on 24/11, after the arms' answers (V16). So say "the P1 rule in `predictions/ludovico.md`", not "the analysis plan". Check this before applying.

**7. analysis.md l.274 and l.263-267: the validation protocol is full of hedges and the actionable finding comes last.** (Axis: Reflection and Analysis.)
- Add one lead sentence before the table at l.269: "Result: of the five checks, only the reader (5) and the planted-data gate (1) flagged problems before the truth; none predicted which run of A covered 79.7%, so any one of them alone would have missed it."
- Evidence: this follows from the table's own "Did it flag a problem" column and TR1 (A1's own check: 17 of 18 covered).
- Do not claim the gate "worked".

**8. README l.131: the reproduction receipts are buried in a long sentence.** (Axis: Verification.)
- Current: "On 3/12 the three commands were run in a fresh clone of a trial build ... receipt `reproduce-clone` of 5/12, 22:29)."
- Split into two sentences: "In a fresh clone, the three commands each exit 0 and leave the clone unchanged (the scorer rewrites `scores/` with identical bytes). Run on 3/12 on a trial build (receipt `reproduce-clone-trial`) and again on 5/12 on the build before this one (receipt `reproduce-clone`, 22:29)."
- Evidence: `logs/verifiche/` holds `…reproduce-clone-trial-60186`, `…-70900` and `…reproduce-clone-26893` (5/12 22:29).
- Leave the hedge about "the build before this one", which is true. It is only restructured.

## Duplicated hedges (all in the same document)

**README**
- "not proof that they are equal": l.13 and l.108 (same sentence twice). Keep l.108. Shorten l.13 to "none of ... is separated from R-BART on squared error".
- "(a pipeline's interval) describes other datasets / not another run of the harness": l.87-89 and the table caption near l.105-106 ("added after the scores ... E48"). The caption is a different point.
- "sealed plan after arms' answers existed (V16)": l.15 and l.51-52. The "three days before" wording is at l.52 and l.77. Say it once in the design section and keep the table row.
- "Ludovico reports ... no written confirmation": l.31-32 and the table rows l.36-38. The table already says "nothing written".
- Hedge on the recompute's pairing: l.134-136 and l.136-139. These are two separate scripts, so keep both.

**analysis.md**
- "not proof that they are equal": l.6 and l.182. The heading at l.182 is enough; trim l.6.
- "not evidence that the harness brings no benefit": l.156 and l.264. Keep l.264 and make l.156 only the arithmetic.
- "describes other datasets for these frozen pipelines / not another run of the harness": l.157-158, l.203-204 and l.282-284. Keep l.157-158 and l.282-284.
- "one run per arm" appears twice in the single cell at l.274 ("cannot be told from one run per arm ... a description of one run per arm, not a test of the checks"), and again at l.269-270 and l.282. Keep one in l.274.
- "sealed after the arms' answers existed (V16)": l.75-76 and l.295. "Three days early (E45)": l.295 and l.301-302.

**error_analysis.md**
- The L1 "pass is in-sample, not independent": head l.19-21 (and l.38-40, l.132-133), the L1 row (l.58-66) and 2.4. In the head, one clause is enough.
- "describes one run per arm, not a test": V45 (l.204) and l.159-162 ("This is a description, not a test of the gates"). Keep the one at l.159-162.
- "written after the scores": l.173-176 (changed-on 5/12 paragraph, l.201-202) repeats the point in four places. One heading sentence, "All text added after 26/11 was written after the scores", would do.
- The 5/12 "Changed" paragraph (l.193-204) is a long change list. It is not a hedge, but it adds length that dilutes the strengths.
`````
