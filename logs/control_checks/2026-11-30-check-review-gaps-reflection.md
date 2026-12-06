# Source check of the blind reviewers' rows on the Reflection and between the files (S4–S15, S36–S44)

- **When:** 2026-11-30 18:02 to 2026-11-30 18:09 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `dfe8c4ec`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 62 Bash, 1 bash.
- **Asked by:** Ludovico, on 30/11 ("redo a detailed check, then apply what is recommended"), after the final blind
  review. Read-only: the reader changed no file.
- **Used for:** the rows on the Reflection and on the contradictions between files of the two blind reviews (S4–S15,
  S36–S44 of `2026-11-30-final-blind-review-decisions.md`; for S1–S3, the passages only). Confirmed: S4–S6, S9–S15,
  S37–S42, S44. Partly: S7 (two reviews existed; what was rejected were three findings of the spec review, not the
  method review), S8 (L1 and L2 are two kinds of non-independence; the page's second sentence already separates
  procedure from answer), S36 (the two figures measure different quantities: not a contradiction, but the analysis's
  sentence is too broad), S43 (no forecast was made or changed after 16/11; the 22 quantities and the 7 probability
  rows are indeed not identified). None is not confirmed.
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `d8da8d3de60d3a75…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are an independent source checker. Write your report in English.

**Setting.** The repository `/Users/monacelli/Documents/acic-eval` holds a student's project: an experiment that compares AI-agent pipelines ("arms") on a causal-inference benchmark. Four documents will be handed in: `README.md`, `report/analysis.md`, `report/error_analysis.md`, `report/reflection.md`. On 30/11 two blind reviewers (Astra and Fable) read only those four documents and listed gaps. Their reviews, unchanged, are in `logs/control_checks/2026-11-30-final-blind-review.md`. A sorting of their rows is in `logs/control_checks/2026-11-30-final-blind-review-decisions.md` (ids B1–B14 and S1–S44, each naming the reviewers' rows it comes from).

**You are strictly read-only.** Do not create, edit, move or delete any file anywhere. Do not run git commands that change anything. Do not run long computations and do not run any script that writes files. Reading files, `git log`/`git show`, `grep` and short read-only Python one-liners are fine. In this shell `ls` needs a path (write `/bin/ls <dir>`), and in zsh never write `"$var:text"` (write `"${var}:text"`).

**Your task.** For each of the rows listed below: (1) read the reviewer's own row(s) in the review file, not only the one-line summary of the sorting file; (2) check on the text of the four documents whether what the reviewer says about the text is true — quote the passage with file and line number; (3) collect from the repository's sources the facts that a correction would need, each with its path and line (or say "not in the sources"). The reviewers could not see the sources; you can: `docs/reflection_facts.md` (the fact sheet the Reflection was written from), `prompts/reflection_codex.md`, `logs/control_checks/2026-11-30-reflection-by-codex.md`, `notes.md` (the project's log, long: search it), `results/` (start from `results/report_tables.md`), `costs/`, `logs/remedy-log.en.md`, `docs/design/` (the spec and its amendment in English), `report/VERIFIED.md`, `predictions/`, `analysis_plan/`.

**Rows to check (the Reflection and the contradictions between files):** S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S36, S37, S38, S39, S40, S41, S42, S43, S44. (S1, S2 and S3 concern the student's own choices: for those three give only the passages of the four documents that state the facts the reviewers rely on, with line numbers, and no verdict.)

Points where I need precise facts, beyond the verdict:
- S5: whether any file of the repository (README, analysis, the design spec in `docs/design/design-spec.md`, its amendment, `notes.md`) says how the project relates to the course's brief: the dataset (the brief says each student is given one), the agent (the brief names OpenCode; the project used Claude Code and Codex), the four working sessions, and whether the instructor agreed to the change. Quote every such passage with its line.
- S6: the cost of each arm and the accuracy and coverage of each run of A, B and R-BART as stored (`costs/`, `results/report_tables.md`), and what the error analysis says in TR1 about A1's coverage.
- S7: what the blind method review of arm C was (who, when, how many findings, how many accepted and rejected, by whom), from the error analysis (V30, V29) and `notes.md`.
- S8: what the Reflection says about arm C's second-lab re-implementation and what the error analysis says in L1 and L2; state plainly whether L1 and L2 describe the same kind of non-independence or two different kinds.
- S10: the classes of error listed in sections 2.4 and 2.5 of the error analysis, and which of them the Reflection mentions.
- S11: the terms the Reflection uses without defining them, and where the four documents define each.
- S12: the caveats that `report/analysis.md` and `report/error_analysis.md` attach to "the measured coverage fell inside the plant range" and to the count of confirmed predictions, with lines.
- S13: the source of "followed its recommendation on a question about checking bias and coverage": what E28 and E29 say in the error analysis, what `docs/reflection_facts.md` says, and what `notes.md` says about the questions of the interview in which the control session recommended an option (which questions, which recommendations, which were followed).
- S14: for each number in the Reflection, the row of the other documents that carries it.
- S36: the two figures (5.0e-10 and 3.7e-9) — what each measures and which file each comes from (`results/headline.json`, the notes of 19/11, `checks_d15/` or others); are they two different quantities or a contradiction?
- S37–S44: for each, the two passages that disagree, with lines, and what the sources say is right. For S39: how many control sessions there were, their dates and models (see `model_calls_index.py`, the dict `CONTROL_SESSIONS`, and the README's last paragraph of "Who wrote what"). For S42: the two definitions behind 1.45 and 1.4 and their stored values. For S43: when each forecast (the student's, Astra's, Fable's; P1–P8 and P9–P12; the "7 probability rows") was sealed, with commit and date. For S44: the two dates of E19 and what `logs/remedy-log.en.md` and `notes.md` each say. For S40: the exact text of E5 and E39 and whether `report/analysis.md` states what they promise. For S41: where "17 of 71" comes from and whether the error analysis has a row for the errors found in the analysis draft and in the other drafts (the counts of each round of source checking, from `report/VERIFIED.md` and `logs/control_checks/`).

**Output format.** One block per row id, in the order above:

```
### <id> — CONFIRMED | PARTLY | NOT CONFIRMED
Reviewer's claim: <one line>
Text: "<quote>" (<file>:<line>)  [more than one when needed]
Why this verdict: <one or two sentences; for PARTLY or NOT CONFIRMED say exactly what the reviewer got wrong or what the documents already say>
Facts for the fix: <bulleted facts, each with path:line and exact numbers; or "not in the sources">
Caution: <what a correction must not claim, if anything>
```

End with a short list "Not checked", saying what you could not verify and why. Be exact: CONFIRMED means you found the passage and the gap is as described. Do not propose rewritten sentences; give facts.
`````

## Report

`````text
# Source check of the Reflection rows and the cross-file rows (read-only)

All paths are relative to `/Users/monacelli/Documents/acic-eval` unless stated. I changed nothing. Line numbers are those of `cat -n` on the files as they are now. Reflection = `report/reflection.md` (R:n), analysis = `report/analysis.md` (A:n), error analysis = `report/error_analysis.md` (EA:n), README = `README.md` (RM:n), fact sheet = `docs/reflection_facts.md` (FS:n).

Two things apply across rows:
- `arms/` does not exist in this working tree. `arms/C/logs/interventions.md` and the arms' `logs/codex/` files cannot be read here. What I report about them comes from `notes.md` and `costs/`.
- `RUBRIC.md` does not exist yet (`notes.md:1164` says it is made on 2/12). I could not read the brief's text from the repo. I read the brief and the course README outside the repo (see S5).

---

### S1, S2, S3: passages only, no verdict

S1 (no check run by Ludovico himself):
- "None of the checks of part 1 was run by Ludovico by hand, and the amendment's criterion on his own recomputation is not met; a dated note in the amendment says so (E47)." (EA:110-112)
- V41 "written and run by Codex (`gpt-6.1-terra`) at Ludovico's request on 30/11" (EA:106). V42: "Codex read the cited files... at Ludovico's request, on 30/11" (EA:107). E47 (EA:210).
- A:216-218: "the headline number was recomputed by Codex at Ludovico's request after the numbers were seen: a check of the arithmetic from the per-dataset values, not of the pairing of each estimate with its truth".
- RM:126 ("asked Codex to run the checks V41 and V42 (30/11)") and RM:129 (`recompute_headline.py`: "he did not write it").
- Amendment note of 30/11: `docs/design/design-spec-amendment-2026-11-25.md:247-257` (criterion D2 and row V42 "are not met and are removed").
- `recompute_headline.py:15-21` reads `scores/<arm>/datasets.csv`, which `score.py` wrote. The script's header (lines 2-3) says it checks "the calculation from per-dataset values to the headline, not estimate-truth matching".

S2 (Reflection written by a model, approved unchanged):
- R:17: "*Written by Codex (`gpt-6.1-terra`) at Ludovico's request on 30/11/2026, from `docs/reflection_facts.md`, `report/error_analysis.md` and `report/analysis.md` ... Read and approved by Ludovico on 30/11/2026.*"
- RM:127: "asked for it; read and approved it on 30/11, without changes".
- EA:210 (E47, last sentences). Amendment N6 (`docs/design/design-spec-amendment-2026-11-25.md:85`: "written by Ludovico, all of it... without an agent"). Its removal: lines 260-265.
- `report/VERIFIED.md:12`.

S3 (why he delegated, which judgement he would keep):
- R:9: "I also asked models to run every check the spec had assigned to me; I did none of those checks by hand."
- R:13: "...and perform the checks assigned to me myself."
- A:26: "The file records what he expected, not his reasons." This is about the predictions, not the delegation.
- No document gives his reason for delegating. `notes.md:1331-1363` (30/11 section) records that he asked Codex. I did not search it for a reason.

---

### S4 — CONFIRMED
Reviewer's claim: the Reflection's thesis is not applied to the submission's own verification (V41, V42, models checking models), and no consequence is drawn for the headline number.
Text:
- R:3: "A check that shares its input with what it checks is not an independent validation."
- R:9: "I also asked models to run every check the spec had assigned to me; I did none of those checks by hand."
- R:13: "...perform the checks assigned to me myself."
- Nowhere does the page say that V41 reads its inputs from the scorer's output, or what that means for the headline number.
Why this verdict: the page says he did not do the checks and will do them next time. It does not draw any consequence for how far the headline can be trusted. The other three files do state the limit: A:216-218, EA:106, RM:76-79.
Facts for the fix:
- `recompute_headline.py:15-21`: V41 reads `scores/<arm>/datasets.csv`, which `score.py` wrote (columns `estimate`, `satt`, `sd_y`). So it shares its input with `score.py`.
- EA:106: "the five numbers agree with `score.py` within 1e-9 (largest difference 2.8e-17...)... not that each estimate was paired with the right truth".
- EA:107 (V42): the four claims agree "at the rounding the claims state". The control session reread the same four files.
- RM:78-79 and A:217-218 say the same about pairing.
- `notes.md:1331-1363` (30/11 section) holds the record of V41 and V42.
Caution: do not say the headline is wrong or unchecked. The five numbers do agree with `score.py`. Say what the check does not cover: the pairing of estimate with truth, and the interval and coverage figures. The decision file (B1) lists the independent recomputation as a gap that is still open ("pending").

### S5 — CONFIRMED
Reviewer's claim: no file says how the project relates to the brief (dataset, OpenCode, four sessions) or whether the change was agreed.
Text: nothing in README, analysis, error analysis or Reflection. The only trace is the brief, cited once as a source of rules: "brief, rule 2" (EA:39).
Why this verdict: the word "OpenCode" does not occur anywhere in the repo outside the two review files. "Four sessions" of the brief occurs nowhere either. RM:9-13 and A:19-21 present the data (ACIC 2016, generated locally) without saying that the brief gives each student a dataset.
Facts for the fix:
- `docs/design/design-spec.md:26-27`, "New facts compared with the README of 05/11": "the student chooses the dataset, from Hugging Face or elsewhere (the instructor in class, as reported by Ludovico on 12/11)"; "Codex is allowed and runs on the ChatGPT Edu account".
- `docs/design/design-spec.md:14`: "the instructor's brief of 05/11 (PDF, read in full)". Lines 33-34: "Ludovico's personal harness (Claude Code, plus Codex as a second lab)". Line 125: "the 'workflow against agent alone' pair that the brief asks for".
- `docs/design/design-spec-amendment-2026-11-25.md:18` cites only the 21/11 announcement. Line 43: "messages to the professor or to the assistant: course facts are looked up in the announcements". So no message to the instructor was sent from this project. Line 169 (A3) also says "the instructor is not asked".
- The agent: A:66 and RM:12 say the analyst model is Claude Opus 5.5. RM:131 and EA:11-13 say the control sessions are Claude Code sessions. The Codex roles are in RM:18 and EA:13-14. Nothing says this replaces OpenCode.
- Outside the repo, in the course folder: `~/Documents/Data_Science/20595-business-analytics/individual-ai-project/README.md` (Italian).
  - Lines 46-47: the instructor said in class that Claude Code and Codex are fine too (Claude Code on 05/11; Codex as reported by Ludovico on 12/11). It adds that a written confirmation "is easy to ask for", which implies none was obtained.
  - Line 49: the four sessions were 5, 9, 12 and 16/11.
  - Lines 56-57: the student chooses the dataset (the instructor in class, as reported by Ludovico on 12/11). The written brief says "you get one dataset".
  - Lines 59-63: the instructor said in class on 05/11 that Claude Code may replace OpenCode, "reported by Ludovico in chat the same day". The written brief names only OpenCode.
  - The brief itself, `.../fonti/Individual-AI-Project-Brief.pdf`, "The project": "You get one dataset and a free AI agent, OpenCode. Over four sessions you use the agent to analyse the data."
- The brief's rules on data and on the allowed models were not checked beyond these lines. The course README (line 62) says Claude is not among the models allowed on the dataset.
Caution: the agreement rests on what Ludovico reports the instructor said in class. There is no written confirmation in any file. The wording must say that, as the proposal in the decisions file already does. Do not write "approved by the instructor". Do not say the four sessions were not held. This repo does not record how the four sessions were used.

### S6 — CONFIRMED
Reviewer's claim: "Next time" lists only procedures. It does not say what the results imply for relying on the agent alone: A matched the harness at a fraction of the cost, and one of three runs under-covered with no signal.
Text: R:13, "Next time I would reserve fresh planted data... I would ask a second lab... I would require options... perform the checks assigned to me myself." The Reflection never mentions A1, the cost of any arm, or the A-versus-harness comparison apart from R:9 ("neither showed an accuracy advantage over the agent alone") and R:11.
Why this verdict: correct. The rubric row (FS:23) asks what the results imply for relying on the agent next time. Every item on the page is a procedure.
Facts for the fix:
- Cost (`costs/per_arm.csv`, rows ARM TOTAL; A:199-201; `results/report_tables.md` section 14): A1 1.78, A2 2.21, A3 3.99, B 10.04, C 10.50, C-all 33.62 USD. B-try1 (not scored) 4.51. A needed no intervention. B had 2 interventions (8 min). C had 3 (4 min, estimated). C-all had 0. R arms have no cost row.
- Accuracy per run (`results/arm_summary.csv`; A:129-140; A:131-134, 138):

| Run or arm | RMSE | Coverage | Interval length |
|---|---|---|---|
| A1 | 0.0175 | 79.65% | 0.0290 |
| A2 | 0.0186 | 96.54% | 0.0698 |
| A3 | 0.0191 | 95.67% | 0.0701 |
| A mean of three runs | 0.0184 | 90.62% | 0.0563 |
| B and C | 0.0211 | 95.67% | 0.0858 |
| C-all | 0.0236 | 98.27% | 0.1211 |
| R-BART (no agent) | 0.0193 | 87.45% | 0.0358 |

- Confirmatory comparison (A:123-127; RM:44-46): B minus A mean squared error 0.000105, 95% interval −0.0000637 to 0.000245. The interval contains zero and the point estimate is on A's side. B has the smaller squared error in 39.8% of datasets. The spread across A's three runs is 0.002 (headline.json: 0.0016).
- PEHE: A 0.329, B and C 0.437, R-BART 0.351 (A:155-156). The paired interval 0.096 to 0.120 excludes zero, against B.
- TR1 (EA:240): "A1 ... its 95% intervals cover 79.7% of the datasets (mean length 0.029). The other two runs of the same prompt widened the interval and cover 96.5% and 95.7% (length 0.070)". "Could it be seen before? no: arm A has no check of its own, and the three `mistakes.md` are empty. The reference BART has the same shortfall (87.4%; 84.4% without the propensity score)". EA:135-137 says the same.
- A:149-153: "A as a whole covers 90.6%, just outside the 80–90% of P2".
Caution:
- Do not say A "matched" or "beat" the harness without the scope. The accuracy difference is not separable (the interval contains zero), and A's accuracy is for three runs of one prompt on one benchmark.
- A2 and A3 matched B's coverage with shorter intervals (0.070 against 0.086). A1 did not.
- The "no signal" claim holds only for what the documents say: arm A has no check of its own. Do not say that no signal existed in principle, since R-BART shows the same shortfall.

### S7 — PARTLY
Reviewer's claim: the remedy "ask the second lab to review the method's assumptions" already existed (the blind method review), and the page does not say what would change.
Text: R:13, "I would ask a second lab to review the method's assumptions as well as reproduce its code, with room to make independent choices." The page never mentions the existing reviews.
Why this verdict: the reviewer is right that two reviews existed and that the page ignores them. EA:83-84 (V29, V30) records them. "Review the assumptions" is not the same as "was done and ignored". The reviews were done, and the substantive findings were rejected after a framing that listed only costs. What is new in the sentence is only "with room to make independent choices" (the L2 point).
Facts for the fix:
- V30 (EA:84): "Blind review by a second lab. Astra reads the spec, then the method. The prompts are fixed and were written before the runs by the control session... 12 findings on the spec, 10 on C's method, 10 on C-all's. Codex Astra, 19–20/11."
- V29 (EA:83): audit of each harness build by a fresh Claude session with three reviewers: B 13 findings, C 17, C-all 14; "none changes an answer".
- Spec review of C (19/11, `notes.md:276-293`; A:83-86; EA:196): 12 findings, all marked high confidence. Astra's verdict was that the spec as written "would not establish accurate SATT estimates or 95% SATT coverage". Ludovico accepted 4 (2, 9, 11, 12) and rejected 8 (1, 3–8, 10), at 17:22 on 19/11. The findings that would have changed the estimator, interval or diagnostics are 1, 3 and 4; they were shown with costs only (E28, `notes.md:381-387`).
- Method review of C (`notes.md:350-352`): 19/11 21:43, 10 findings, all "changes the answers? no". Finding 10: "no discrepancy in the core algorithm". The control session put the 17 audit findings and these 10 side by side for Ludovico in five groups, with costs and no recommendation (`notes.md:353-356`). The fix after the reviews changed only `results/report.md` and `claims.jsonl`, with `answers` and `src` trees identical (`notes.md:357-361`). The list of which of the 27 findings were fixed is not in the files I could read.
- Method review of C-all (`notes.md:442-445`): 10 findings, 3 "note only", 7 propose a change. All were applied under the standing rule.
- What the existing remedy did not do: L2 (EA:166-169). The executable contract made Terra's re-implementation agree. The method review of C found no problem in the core algorithm. The 5.0 point is that a review of a spec cannot see an error that spec shares, and the findings that questioned the estimator were rejected.
Caution: do not say the blind method review "failed". It found no discrepancy in the algorithm, and what was rejected were the spec-review findings 1, 3 and 4. Do not say Ludovico rejected the method-review findings. His per-finding decisions for those 10 are not recorded in the files I read.

### S8 — PARTLY
Reviewer's claim: the thesis merges two things, tuning on the data that then validates, and independently implementing a shared specification. The second is a valid code check that cannot see a specification error.
Text:
- R:3: "A check that shares its input with what it checks is not an independent validation. Agreement can show that a procedure was followed without showing that its answer is right."
- R:7: "Both implementations shared that contract, leaving no room for a different valid implementation. They agreed on 76 of 77 files bit for bit."
- R:5 (L1 case): "...a constant calculated from the same plant runs the gate checked. The gate then passed in-sample."
Why this verdict: L1 and L2 are two different kinds of non-independence. EA:221-222 files both under one heading, "A check that shares its input with what it checks", but L2's own text draws the distinction. The reviewer is right that the page applies one thesis to both. He is wrong that the page treats the agreement as worthless: R:3's second sentence is the code-versus-answer distinction in general form. The page never says what the L2 check can show (that the code follows the spec) or cannot show (an error in the spec).
Facts for the fix:
- L1 (EA:160-165): the gate's constant (β = 0.0193) is calibrated on the same plant runs the gate scores. The pass is in-sample. This is tuning on the data that then validates. The agent said so in its plan and its report (FS:39). The measured coverage afterwards is 98.3%.
- L2 (EA:166-169): "The comparison therefore shows that the code follows the spec. It cannot show an error that both share through the spec." `notes.md:291-293` has the same wording. This is a check of implementation, not of the method. It is not in-sample tuning. Terra's pass rule was fixed on 18/11 before the run and calibrated on B's code with 6 seeds per file (FS:55-56). The seed-only spread of 0.20 SE median was the noise the rule allowed for. The contract (amendment 3.2) removed that noise, which is why 76 of 77 files are bit-identical (`notes.md:279-293`). Bit-for-bit agreement was more than the rule required.
- Terra's 77th file: "largest difference 0.018 SE" (FS:60).
- EA:221-222 groups them: "the in-sample gate (L1) and the agreement with Terra (L2)".
Caution: do not say the L2 check was worthless. It checked the code against the spec. Do not call the L2 agreement "tuning". Do not say the spec had an error: Astra's method review of C found no discrepancy in the core algorithm (`notes.md:350-352`).

### S9 — CONFIRMED
Reviewer's claim: the main result is stated with no account of why.
Text: R:11, "The confirmatory test was refuted: the harness did not beat the agent alone. The interval for the difference in squared error includes zero." Nothing follows on why.
Why this verdict: R:11 gives the result, the interval and no explanation. The sources contain candidate reasons but no tested cause.
Facts for the fix:
- A:210-213 (limits): "231 datasets in 77 settings do not separate them"; "the agent's first choice, BART, belongs to the family with the lowest RMSE in the paper's figures... The experiment does not say what the harness adds where the first choice is poor."
- A:207-209: B and C are one run each, in a fixed order, by a person who was learning.
- TR2 (EA:241): "Could it be seen before? no: B's gate set thresholds for coverage and bias on planted data and passed; it compared the method with no alternative".
- A:226: before the truth, R-BART and B's estimates correlated at 0.998 (`notes.md`, 24/11).
- What each arm built (A:70-71): A chose BART with the propensity score as a covariate (A1 as it is, A2 and A3 with wider intervals). B: cross-fitted AIPW with gradient boosting.
- The design cannot attribute: B and A differ in estimator, in the harness and in the person (`docs/design/design-spec.md`, decision 8, per FS:104). There is no ablation.
Caution: do not offer a causal explanation (such as "BART was simply better here") as established. The sources give only the context above, plus the 0.998 correlation. If a sentence says the design cannot give a why, it must be backed by decision 8 and A:207-213.

### S10 — CONFIRMED
Reviewer's claim: "What went wrong" is confined to non-independent checks. The other classes of error are absent.
Text: R:3-9 are about L1, L2 and E28, E29, plus R:9 "I did none of those checks by hand". R:11 is the result.
Why this verdict: EA:212-231 (2.4) and EA:233-248 (2.5) list more classes than the page covers.
Facts for the fix:
- Section 2.4 (EA:214-231):
  - what caught what: crash by receipt (E7, E8); statement beyond evidence by a reader who did not write it (E1, E10, E14, E43); code that runs and is wrong (E6, E33, E13); shared-input checks that did not fail (L1, L2);
  - "The agent's 'done' is not a measurement" (E11, E10);
  - "Fourteen of the 47 errors listed are in the harness and the tools" (E16–E25, E37, E38, E41, E42);
  - the person in the loop not independent (E28, E29);
  - "What no check before the scores could say" (EA:229-231).
- Section 2.5 (EA:238-243): TR1 (A1 under-coverage 79.7%); TR2 (B and C worse than A on RMSE, bias 0.006 against 0.001, PEHE 0.437 against 0.329); TR3 (C-all, 1.4 times as long intervals); TR4 (9 of 12 predictions refuted, forecasts 14 of 22 and 9 of 22 inside 80%).
- Also: E43 (EA:206): the first draft of the error analysis itself had wrong or too-strong rows. E45 (EA:208): the scores were opened early. E17 (EA:176): the first B attempt skipped build and audit.
- Mentioned on the page: L1; L2; E28, E29 (person in the loop); no checks by hand; C-all coverage 98.3%; B and C not better (R:5-11).
- Not mentioned on the page: A1's under-coverage (TR1); the early "done" (E10, E11); code that runs but is wrong (E6, E13, E33); statements beyond the evidence (E1, E10, E14); harness and tool errors (14 of 47); B and C's worse bias and individual effects (TR2); errors in the model-written reports (E43); the early opening of the scores (E45).
Caution: the Reflection's own count of what it covers should not be inflated. It mentions R:7 "higher error than the agent alone" (RMSE) but not bias or PEHE.

### S11 — CONFIRMED
Reviewer's claim: the page uses terms it does not define and does not say what was done, how and why.
Text: R:5 ("exploratory arm C-all", "coverage gate", "stress cases", "prespecified fallback", "plant runs", "in-sample"); R:7 ("second lab", "executable contract", "seeds, folds and settings"); R:9 ("control session", "the spec", "the answer files", "the truth was opened"); R:11 ("confirmatory test", "squared error", "nominal level"); R:13 ("planted data", "final gate"). The page never says what A, B and C are or what question was asked.
Why this verdict: true of the page. The other three files define most of the terms, but a reader of the Reflection alone has none of them.
Facts for the fix (where each term is defined):
- arm, evaluator, sealed, frozen, receipt: RM:27-31. Control session: RM:131-135 and EA:12-13. Analyst agent, Codex, Terra, Astra: EA:11-15.
- A, B, C, R: RM:15-21 and A:14-17. C-all: RM:20 and A:74. "Spec": A:14-15 ("a written spec"), RM:16. "Harness": A:14-15. "Second lab": RM:18, A:16.
- Experiment and question: RM:11-13, A:10-12.
- "Plant" and "gate": no definition. "Planted, known effect" appears at A:79 and A:225. The "check fixed in advance" at RM:16 and A:79-80, "check" at A:90 and the heading "own gate" at V28 (EA:82). "Plant runs" are never defined, only used (EA:82, 122, 160). "Stress cells" are used at EA:160 without definition. FS:30-32 names the three (S-extrap, S-hetero, S-both) and FS:31 gives the plant size. Neither FS nor Reflection is a hand-in file, apart from FS being mapped at RM:92.
- "In-sample": explained by the L1 text (EA:163), not defined as a term. "Executable contract": explained at EA:167. "Prespecified fallback": EA:161.
- "Nominal": not defined anywhere. A:152 uses "nominal coverage".
- "Confirmatory test": A:44-46. "Squared-error comparison": A:111. Coverage and RMSE measures: A:102-109.
Caution: the page limit is one page (FS:17: at most 500 words). The Reflection is 438 words plus the attribution line (`report/VERIFIED.md:12`), so little room remains.

### S12 — CONFIRMED
Reviewer's claim: "each measured coverage fell within the range of its own plant results" and "three of the twelve" drop the caveats the reports carry.
Text: R:11, "...and each measured coverage fell within the range of its own plant results. Three of the twelve predictions held."
Why this verdict: the other documents attach caveats that the page leaves out.
Facts for the fix:
- Caveats on the plant range:
  - A:173-175: "Each harness arm's measured coverage fell inside the range its own check had shown on planted data (`results/own_validation.csv`), a description of one run per arm and not a test of the checks."
  - A:225: "It said nothing about accuracy against an alternative"; "One run per arm does not support thresholds" (A:221).
  - EA:122 (V45): "This describes one run per arm; it is not evidence that a gate predicts or guarantees coverage".
  - EA:246-248: the range "is 6 to 9 points wide; the measured bias (0.006) was larger than the largest plant bias of B and C (V45). This is a description, not a test of the gates."
  - Ranges (`results/own_validation.csv`): B 0.9351-0.9957 (width 6.1), C 0.9004-0.987 (8.7), C-all 0.944-1.0 (5.6; "in-sample", with the fallback).
- Caveats on the count:
  - A:191, 194: P11 is "confirmed" with an empty numbers column. P11 was settled without the truth (FS:44; "C-all's gate fails at least once"). P12's number is a failure rate of 0.000.
  - A:170-171: P3 is "confirmed only in the sense that nothing changed (section 2)". It is the prediction that C adds little over B.
  - A:194-196: "Three of the twelve are confirmed. P6 and P7 are refuted because nothing went wrong where trouble was expected".
  - A:41-42, RM:23: P9–P12 are forecasts of the control session that Ludovico adopted unchanged, not his own predictions (`predictions/ludovico_Call.md:3-6`).
  - Which three: P3, P11, P12 (`results/predictions_verdicts.csv`; FS:96).
  - The Reflection says "held" where the other files say "confirmed".
Caution: "The confirmatory test was refuted" (R:11) is a separate point (decision B7). The prediction P1 was refuted by its rule. The test was a non-separation (interval −0.0000637 to 0.000245). Do not say the harness was shown to have no benefit.

### S13 — CONFIRMED (gap as described; the source exists outside the three documents)
Reviewer's claim: "followed its recommendation on a question about checking bias and coverage" has no source in the other three documents.
Text: R:9, "During the interview, I asked it about options and followed its recommendation on a question about checking bias and coverage."
EA:197 (E29): "during the interview of B's first attempt Ludovico asked the control session about two of its questions; it explained the options and recommended one for each | written in `notes.md`, not in the arm's own log | declared as an exposure."
Why this verdict: E29 does not say what the questions were, nor that either recommendation was followed. A:214-215 and EA:227-228 only say he "received a recommendation".
Facts for the fix:
- `notes.md:126-129` (T10, attempt 1, "Exposures through this control session"): "Ludovico asked here about grill-me Q1 (main criterion) and Q2 (how to check bias and coverage without truth). I explained the options from `TASK.md` and the spec, then recommended option 1 for both; for Q2 I listed generic remedies for the plant's weakness and suggested he ask the agent a neutral question instead of passing them on. He answered Q2 with option 1 plus that question."
- FS:72-76 repeats this and adds: the interview was `/grill-me` with 15 answers; the spec approved at 17:05 on 17/11 is the one B was rebuilt from and C and C-all start from.
- Q1's answer is not recorded anywhere I read. Only for Q2 is "followed" documented, with an addition.
- Date: 17/11 (EA:197; `notes.md:112-129`).
Caution: the notes support "followed the recommendation for Q2, with an added neutral question". They do not support "followed both". The Reflection's sentence is accurate for Q2 only. The question was about the interview of B's first attempt, which was archived and never scored. B was rebuilt from that approved spec.

### S14 — CONFIRMED
Reviewer's claim: the Reflection's three numbers have one collective source note.
Text: R:17, "from `docs/reflection_facts.md`, `report/error_analysis.md` and `report/analysis.md`". R:5 has 98.3%, R:7 has "76 of 77", R:11 has "Three of the twelve".
Why this verdict: no number carries its own anchor. The fact sheet has them (FS:46, 60, 96), but R:17 names whole files.
Facts for the fix (where each number is carried):
- 98.3%: EA:164 (L1) and EA:121 (V44), EA:122 (V45), EA:242 (TR3); A:137, A:171, A:228; RM:55; FS:46.
- "wider intervals than C" (0.121 against 0.086): EA:164-165, EA:242; A:171-173; RM:55; `results/arm_summary.csv`.
- 76 of 77: EA:80 (V26), EA:166 (L2); A:87; FS:60.
- "three of the twelve": A:194 and RM:61 ("Three of the twelve sealed predictions were confirmed"); FS:96. EA:243 (TR4) gives only the complement ("9 of the 12 predictions are refuted"). The reviewer's anchor TR4 is therefore the complement, and the literal count is in A:194.
- "C's estimates had higher error than the agent alone, although the squared-error comparison did not separate them": EA:241 (TR2); A:125-127.
- "did none of those checks by hand": EA:110-112 (1.6), EA:210 (E47).
Caution: do not cite the reviewer's "TR4" for "three of the twelve" as if it stated the count.

### S15 — CONFIRMED
Reviewer's claim: the Reflection does not mention that the scores were opened early (E45).
Text: R:9, "Before the truth was opened, a comparison of the answer files showed that C matched B." No reference to the date of the opening.
Why this verdict: the other three files all declare it, as the reviewer says.
Facts for the fix:
- RM:5-6: "The scores of all arms were opened together on 26/11 (the sealed plan said 29/11: `report/error_analysis.md`, E45)."
- A:3-5 and A:216-218. EA:3-6, EA:208 (E45).
- `scores/OPENED.json`: opened 2026-11-26T09:02:43+01:00, first arm R-OLS. `notes.md:1250-1253`. FS:121.
- The consequence in E45: the recomputation V41 was written after the numbers were seen.
Caution: the opening decision was Ludovico's, and "every arm was frozen and the plan sealed by 24/11" (EA:208). Do not call it a violation of the seals. It is a declared deviation from the sealed plan's date.

---

### S36 — PARTLY
Reviewer's claim: the largest difference between C's and B's answers is 5.0e-10 in the analysis and 3.7e-9 in V31.
Text:
- A:169-170: "C equals B: the largest difference between their answers is 5.0e-10 (`results/headline.json`)".
- EA:85 (V31): "largest relative difference 2.7e-10 in the estimates, 3.7e-9 in the interval widths and 5.0e-10 in the individual effects".
Why this verdict: not a contradiction, but the analysis's sentence is too broad. The figures measure different things.
Facts for the fix (I recomputed the first two from `scores/B/datasets.csv` and `scores/C/datasets.csv`, read-only):
- 5.0e-10 in A:169 is `max_abs_difference_C_vs_B_answers` = 4.986e-10 in `results/headline.json`. `analysis.py:536,544` computes it as the largest absolute difference of the `estimate` column only (`C.estimate − B.estimate`), in raw outcome units. The ci_low and ci_high columns differ by at most 5.0e-10 and 5.0e-10 too (4.999e-10 and 4.986e-10).
- 2.7e-10 in V31 is the same estimate difference taken relative to the estimate (recomputed 2.73e-10).
- 3.7e-9 in V31 is the largest relative difference of the interval widths (recomputed 3.69e-9; absolute 9.0e-10). It is relative, so it is larger than the absolute figure.
- 5.0e-10 in V31 is a different quantity again: the largest relative difference over the 1,109,262 unit rows of the 231 pairs of individual-effect files (absolute 5.0e-09). `notes.md:1049-1053`. The two 5.0e-10 values are a coincidence of two measures.
- `notes.md:375-376` gives the estimate figure as "at most 8.2e-9 SE (median 2.0e-9)" and the widths as "3.7e-9 in relative terms". `notes.md:1271` says "largest difference between their answers 5.0e-10". `logs/control_checks/2026-11-25-verify-analysis-draft.md:195` had already flagged that the interval figure is 3.7e-9, not 5e-10.
Caution: "the largest difference between their answers" in A:169 is true only for the estimate column in absolute terms. It is not true of the answers as a whole. One statement must name the quantity (absolute or relative; estimates, widths or individual effects). Do not give one number for all.

### S37 — CONFIRMED (a tension in wording, not a logical contradiction)
Reviewer's claim: 1.6 says no check of part 1 was run by Ludovico by hand, and 1.7, also in part 1, opens with "Ludovico ran the script that opens the scores".
Text: EA:110-112, "None of the checks of part 1 was run by Ludovico by hand"; EA:116, "Ludovico ran the script that opens the scores on 26/11 (receipt `score`)."
Why this verdict: both can be true if "by hand" means "recomputed himself". But 1.7 is in Part 1 (EA:30), its checks V44–V46 are run by scripts, and the second sentence says "ran" without saying what he did.
Facts for the fix:
- `notes.md:1250-1253`: "Ludovico ran `bash t13_open_scores.sh` under a receipt (`score`, valid: exit 0, 27.7 s)". `scores/OPENED.json`: 26/11 09:02:43. FS:121.
- V44's "how" (EA:121) is "`score.py`, then `analysis.py`". The numbers are computed by the scripts, not by him.
- The checks the spec asked of him are V21–V23, V41 and V42 (EA:109-110).
Caution: do not say he "checked" the truth by running the script. The 1.6 sentence should say what "by hand" excludes.

### S38 — CONFIRMED
Reviewer's claim: the README is headed "Draft of 26/11/2026" and describes events of 30/11.
Text: RM:5, "**Draft of 26/11/2026.** The scores of all arms were opened together on 26/11... The commands in 'Reproduce the headline number' have not been tried in a fresh clone yet."
Why this verdict: RM:76-79 (`recompute_headline.py` written by Codex at his request, after the scores), RM:127 (Reflection written 30/11, approved 30/11) and RM:129 and RM:119 (`tools/`) describe 30/11. `report/VERIFIED.md:13` calls the README "draft of 25/11" with the results added on 26/11 and the 30/11 changes.
Facts for the fix:
- RM:65: "Reproduce the headline number — *to be completed and tried in a fresh clone on 3/12*".
- RM:125-126: "reads and approves the text (*1/12*)". RM:131-135 describes four control sessions.
- Amendment: T18 on 3/12 is the final version, rebuild, trial clone and two zips (`docs/design/design-spec-amendment-2026-11-25.md:241`). Delivery planned for Friday 4/12 (same file, "Goal"). The announcement deadline is Sunday 6/12 at 23:59.
- B5 (decision file) already covers the trial clone.
Caution: do not remove "not tried in a fresh clone" until the trial clone has run under a receipt.

### S39 — CONFIRMED
Reviewer's claim: "the control session" is one session with no model in the error analysis, and four sessions (two on Opus 5.5) in the README.
Text: EA:12-13, "The *control session* is the Claude Code session that built the evaluator, launched the arms and ran most checks, at Ludovico's request; it never worked inside an arm." RM:131-135, "There were four, one after the other: the first two ran on Claude Opus 5.5 (16–24/11), the third started on Opus 5.5 and moved to Claude Fable 5.2 on 24/11, the fourth ran on Fable 5.2." RM:126, "two control sessions (Claude Fable 5.2)".
Why this verdict: the error analysis is singular and gives no model. Its V/E rows say "control session" with dates only. The README says four.
Facts for the fix (`model_calls_index.py:117-128`, dict `CONTROL_SESSIONS`):
- `e836e272`: 16-18/11, claude-opus-5-5, first control session (evaluator, arms A and B).
- `0b010367`: 18-24/11, claude-opus-5-5, second (arm C, C-all, checks of 23/11).
- `9ef180f3`: 24/11, claude-opus-5-5 then claude-fable-5-2, third (analysis plan, reference arms, analysis code).
- `4c55500b`: 24-30/11, claude-fable-5-2, fourth (the rest, including the results in the four documents and the checks of 30/11).
- `dfe8c4ec`: from 30/11, claude-fable-5-2, "fifth control session: opening checks and the final blind review". The README does not mention it, so "four" is already out of date.
- Side sessions (not counted as control sessions): `38fbebbc` (19-20/11, Opus 5.5, tokens and cost), `d5daf79e` (24/11, Fable 5.2, repository structure), `63c9fb95` (30/11, Fable 5.2, a fork with no project file changed), `24dbdaa9` (24/11, Fable 5.2, read-only, iCloud).
- The error analysis's checks of 23/11 were run by the second session on Opus 5.5 (not Fable). E43's first draft was written on 24/11 (`notes.md:598`); the first source check was by a Sonnet reader, the second in session `4c55500b` (`notes.md:807`).
Caution: the "two control sessions (Claude Fable 5.2)" for the error analysis in RM:126 does not say which. The first draft of 24/11 may have been written by `9ef180f3` (Opus then Fable). I did not verify which model wrote that draft. The index of model calls (`logs/model_calls.csv`) is the place to settle it.

### S40 — CONFIRMED
Reviewer's claim: E5 and E39 end with "to be stated in the report"; the analysis states neither.
Text: EA:145 (E5): "...evidence weaker than the claim | to be stated in the report". EA:204 (E39): "...a logging gap of the protocol, outside the agent's control; to be stated in the report".
Why this verdict: a search of `report/analysis.md` and `README.md` for "byte", "reproduc", "repeatab", "logging", "reuse" finds nothing about either. The README's "Reproduce" heading (RM:65) is about the headline number.
Facts for the fix:
- E5 (EA:145): in B the file cited holds one set of hashes, so the second run is not shown; in C the receipts hash inputs and logs only. V25 (EA:79) says the same: "the second run itself is not shown (E5)". Found by B's audit and the claims check of 23/11, and by C's audit.
- E39 (EA:204): C-all's `logs/codex/` holds only the prompt and the final message of the Astra spec review, which C-all reuses from C. Found by C-all's audit.
- A:74 says C-all had "every Codex finding accepted by a fixed rule" but says nothing about the logging gap or reuse of C's review. `notes.md:403-404` says "C's review is reused".
- `notes.md:412-415`, "Known limits, to state in the report": the Terra thresholds were calibrated on C's estimator (`calibration/`); the agent designs the new variance, learners and gate alone; runtime. A:207-209 has only the "one run" limit.
Caution: either state the two limits in the analysis or remove "to be stated in the report" from E5 and E39. Do not leave the promise open.

### S41 — CONFIRMED
Reviewer's claim: "17 of 71 statements not fully supported" has no row in the error analysis.
Text: A:228-229, "the first draft of sections 1 and 2 had 17 of 71 statements not fully supported (`report/VERIFIED.md`)". The error analysis has E43 (EA:206) only for its own first draft.
Why this verdict: no row of EA covers the errors found in the analysis draft or in the other drafts. The reviewers did not have `report/VERIFIED.md`, which carries the figure.
Facts for the fix:
- Origin of 17 of 71: `report/VERIFIED.md:11`; `notes.md:1033-1035`; `logs/control_checks/2026-11-25-verify-analysis-draft.md:155`. A Claude Sonnet 5.5 reader with a clean context checked 71 statements. 54 were supported and 17 not fully: 3 wrong, 8 stronger than their source, 1 with no source, 5 correct but incomplete. All were corrected. A second pass on the 24 changed or added sentences found 1 still stronger and 3 wording points (`logs/control_checks/2026-11-25-verify-analysis-draft.md:209-211`).
- Shortening check of 25/11 (`logs/control_checks/2026-11-25-check-analysis-shortening.md`; VERIFIED.md:11): 12 changed passages; 10 kept their meaning, 1 had become more general, 1 was wrong; both corrected.
- README draft (`logs/control_checks/2026-11-25-verify-readme-draft.md:8, 66`): 58 statements, 49 supported, 8 stronger, 1 wrong. Part B: 2 checked (V43, last sentence of E34), 1 OK and 1 stronger.
- Results text of 26/11 (`logs/control_checks/2026-11-26-verify-results-text.md:9-11, 64-68`): 123 statements; counts per file: error analysis 36/32/1/3/0, analysis 50/46/0/4/0, README 17/15/0/1/1, fact sheet 20/19/1/0/0 (checked / OK / wrong / stronger / no source). The header says "8 interpretive sentences stronger than the numbers", plus an incomplete opening note, one stale date and an unrecorded README claim. `notes.md:1419` says "17 of 71, 9 of 58, 11 of 123".
- Fact sheet (`logs/control_checks/2026-11-25-verify-reflection-facts.md:8`): 67 rows, 62 supported, 3 stronger, 1 wrong.
- EA:206 (E43): 77 rows of the error analysis's first draft, 4 wrong and 7 stronger plus one summary sentence wrong; second check 2 wrong and 6 stronger; third check 5 more points.
- Reflection: one sentence corrected (`logs/control_checks/2026-11-30-reflection-by-codex.md`, header; VERIFIED.md:12).
- Remedy R9 (`logs/remedy-log.en.md`) is the response to this class of error.
Caution: the 17 are "not fully supported" (3 wrong, 8 stronger, 1 no source, 5 incomplete), not 17 errors. Two figures in the notes differ in wording only: `notes.md:1419` calls the 17 "stronger" sentences, but the check file splits them as above. The README draft's 9 of 58 in `notes.md:1419` is 8 stronger plus 1 wrong.

### S42 — CONFIRMED
Reviewer's claim: C-all's intervals against C's are "a median factor of 1.45" in section 2 and "1.4 times" in section 3 and TR3, with different definitions.
Text: A:92-93, "its intervals are wider by a median factor of 1.45 (`notes.md`, C-all)"; A:173, "made the intervals 1.4 times as long"; EA:242 (TR3), "the intervals are 1.4 times as long (0.121 against 0.086)".
Why this verdict: they are two different quantities.
Facts for the fix (stored values and my recomputation from `scores/C/datasets.csv` and `scores/C-all/datasets.csv`):
- 1.45: the median over the 231 datasets of the per-dataset ratio of interval length, C-all over C. Recomputed 1.446 (range 0.684 to 4.113). `notes.md:476`: "0.68–4.11× wider (median 1.45)". FS:43 gives the same. It is stored only in `notes.md`, not in `results/`.
- 1.4: the ratio of the mean interval lengths, 0.12108 / 0.08584 = 1.41 (`results/arm_summary.csv`, `ci_length`). The 0.121 and 0.086 are quoted next to it in TR3.
- The first 1.4 (A:173) has no numbers beside it.
- FS:42: before-and-after the fallback AB, intervals wider "by 1.10–2.15× (median 1.44)". That is a third comparison (C-all with and without the fallback), not C-all against C.
Caution: do not write one number for both. "1.4" is rounded from 1.41 and "1.45" from 1.446; they can sit side by side only if each names its definition.

### S43 — PARTLY
Reviewer's claim: the forecasts are "sealed on 16/11" in the analysis, but E35 and V40 imply later ones. The 22 quantities and the "7 probability rows" are not defined.
Text:
- A:23-25: "On 16/11/2026 Ludovico chose eight predictions... They were sealed in a commit before the first run". A:39-42: "Two models... forecast the same results from the design alone, in files sealed in the same commit... P9–P12 concern the exploratory arm C-all: forecasts of the control session that Ludovico adopted unchanged (`predictions/ludovico_Call.md`)."
- EA:99 (V40): "47 of 47 rows match. The 7 probability rows, added later, were checked by a text search of the sealed files". EA:203 (E35).
Why this verdict: the first half is not supported by the sources. No later forecast of the two models exists. The second half is true: the 22 quantities and the 7 probability rows are not identified in the four documents.
Facts for the fix:
- Seals (`git show -s`): `fb4dc4f`, 2026-11-16 17:29:41 +0100, "Seal predictions: Ludovico (P1-P8), Astra and Fable blind forecasts, before any arm ran". The A runs started at 18:05 local (EA:62). `f47388e`, 2026-11-19 22:20:14 +0100, P9–P12 (`predictions/ludovico_Call.md`, the control session's forecasts adopted by Ludovico), before C-all's build 1 started at 22:34 (`notes.md:417`). `1d56e67`, 2026-11-24 14:49:01 +0100, the analysis plan.
- `git log` on `predictions/astra.md` and `predictions/fable.md` shows only `fb4dc4f`; `git diff fb4dc4f HEAD` on them is empty. So the two models' forecasts were not changed after 16/11, and no later forecast of theirs is stored.
- Astra and Fable each gave 22 numeric forecasts with an 80% interval (`results/forecasts_summary.csv`: n_forecasts 22; 14 and 9 inside 80%). The transcribed inputs of 44 rows were committed on 24/11 17:53:25 (`b619dfb`, `analysis_inputs/`) and checked by a Haiku reader (`logs/control_checks/2026-11-24-check-transcribed-inputs.md`).
- The 7 probability rows (`results/forecast_probabilities_check.csv`): 3 from Astra, 4 from Fable, on three events (the primary interval excludes zero; C beats B; a run names the benchmark). They are transcriptions "added later" of rows that already stood in the sealed files (`notes.md:570-572`). V40's "added later" means added to the transcription, not forecast later.
- E35 (EA:203; `analysis_plan/analysis_plan.md:153-164`, `notes.md:593-595`) is about Astra's review of the analysis plan's rules on 24/11: the first question tied the paper's figures to the outcome-only BART, and Astra chose it. A follow-up gave the missing facts and Astra chose the package default. It concerned the definition of R-BART for P5, not a forecast. The forecast of Astra for R-BART is in the sealed file (`analysis_plan.md:163-164`: the review session was not shown the forecasts).
- "Sealed predictions" in RM:61 and RM:93 (RM:93 says "P1–P8 before the first run, P9–P12 before C-all") and EA:62 (V15, "The predictions were sealed before any arm ran") are the sealed-when-statements of decision B14.
Caution: do not write that forecasts were revised or added after 16/11. The sealing commits are the three above.

### S44 — CONFIRMED (text); the sources suggest the two dates may belong to two different arms
Reviewer's claim: E19 gives two dates for the same finding (17/11 by the remedy log, 18/11 by the notes) and leaves them unresolved.
Text: EA:178, "A comment in a copied script named it too | ... before B was launched (by a text search on 17/11 according to the remedy log, by the arm maker's new check on 18/11 according to the notes)".
Why this verdict: the row does leave both dates unresolved, as the reviewer says. The sources say different things about different arms.
Facts for the fix:
- `logs/remedy-log.en.md:14-16` (R1, dated 2026-11-18): the "ACIC arm A3" comment in `exposures.py` (`3f2264c`, 16/11) "ended up in B-try1 (not read) and in the first recreation of B on 17/11, where a `grep` found it before the launch".
- `notes.md:123-125` (T10, attempt 1): "B-try1 also carried my «ACIC arm A3» comment in `pilot/exposures.py` and its test (from `3f2264c`, found on 18/11 by `make_arm.benchmark_mentions`); its transcript has «ACIC» only twice, both from the README, so the comment was not read."
- `logs/remedy-log.en.md:31-33` (immediate check, 18/11 08:40): B-try1 is flagged for README, `exposures.py:363`, the test and its transcript; the current B is clean (0).
- `notes.md:133-136`: attempt 2 (B) was made with the comments rewritten (`b0cac67`).
- So the 17/11 grep concerns B's recreation, before it was launched. The 18/11 check concerns B-try1's copy of the comment. The notes do not mention the 17/11 grep, and the remedy log does not give the 18/11 detection for B-try1's comment. They are consistent if they are two events.
Caution: I cannot show from these files that it was one finding or two. If the row is reworded to say "found on 17/11 in the recreation of B, before its launch, and on 18/11 in B-try1 by the arm maker's new check", that is supported by the two sources read together. State it as the reading of those two passages.

---

## Not checked
- The brief's other rules and the allowed-model list. I read only the sentence quoted under S5 and the course README's notes. The 05/11 and 12/11 statements by the instructor are reported by Ludovico and are not independently verified.
- Per-finding decisions for Astra's 10 method findings and the 17 audit findings on C (S7): `arms/C/logs/interventions.md` is not in this working tree. `costs/interventions.csv` counts two `review` interventions for C and nothing more.
- The Reflection's other statements about the control session's framing (R:9, "listed costs but no possible gains") against `notes.md:381-387`. I read them only for S13 and S14. They agree with E28 and `notes.md:353-356`.
- Which model wrote the error analysis's first draft on 24/11 (S39): `logs/model_calls.csv` not opened.
- The shell hook in this environment blocked some command forms. I worked around it and ran only read-only commands. The comparisons recomputed for S36 and S42 are from `scores/` and read-only Python one-liners.
- The rubric file `RUBRIC.md` and `docs/design/design-spec.md` decisions other than those quoted. I did not check the design spec's decision 8 text.

`````

*5/12/2026, at Ludovico's request: in this file the surname of the course's instructor was replaced by "the instructor" (6 places); no other word was changed and no line above moved. The text as it was is in this repository's history, which goes to the private history repository.*
