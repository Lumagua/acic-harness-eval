# Final blind review by two models (spec decision 15, amendment N12)

- **When:** 30/11/2026, both started at 17:31:17 (local time), in parallel. Astra ended after
  98.8 s, Fable after 295.9 s. The amendment had planned the review for
  2/12; it was run on 30/11 because the four documents were complete that day.
- **Reviewers:** Astra (`gpt-6-astra`, codex-cli 0.171.0-alpha.13.2) and Fable
  (`claude-fable-5-2`, Claude Code 2.1.326 (Claude Code); Claude Code's own usage record also lists
  one small `claude-haiku-5-5` call, 19 output tokens, not made by the reviewer).
- **What each received:** the same prompt, `prompts/final_review.md`, unchanged (last committed on 25/11, before any
  score; sha256 `4b8898a43aa81cbb…`), and a working folder holding five files and nothing else: the four
  documents as committed in `9a159ea`, and `RUBRIC.md`.
- **`RUBRIC.md`** was made on 30/11 by the control session, word for word from the course's texts: the syllabus
  (section "Student Evaluation" for the individual project, and Appendix B), the opening section of the project brief
  ("The project", with its table) and the announcement of 21/11 on the submission, in full. The rest of the brief was
  not copied, and the file says so. It is the course's text and is not in this repository.
- **How each was isolated.**
  - Astra: `codex exec` with the allow-list profile of `codex_step.py` (the working folder read-only, nothing else of
    the home readable, no network), no user configuration or rules, and the separate Codex home made for arm C, which
    has no global instructions; the sessions of arm C's Codex steps are in that home and are not readable under the
    profile. The profile was tried first without a model, with `codex sandbox`, on this version of Codex: the five
    files are readable; the project folder, the truth, the arms, both Codex homes, `~/.claude`, a write in the working
    folder and the network are all refused. The rollout shows what Astra was given: Codex's own instructions, the
    description of the sandbox, the environment block (folder, shell, date) and the prompt.
  - Fable: `claude -p` launched as the arms' `./analyst` is (no user settings, no MCP server, the global `CLAUDE.md`
    excluded), with only the tools Read, Glob and Grep, and reads outside the working folder denied. Tried first with
    two `claude-haiku-5-5` probes: the model reports no instruction or memory file, a read of the project's memory
    and of the global `CLAUDE.md` is refused, a read in the working folder works; the probe's transcript and the
    reviewer's do not contain the global `CLAUDE.md`.
- **What each read**, from Codex's rollout and from Claude Code's transcript, not from the reviewers' own word:
  - Astra ran 4 commands, all `cat` on the five files. The first, on all five at once, came back truncated;
    the next three read `report/analysis.md`, `report/error_analysis.md` and the other three files again, not
    truncated. Commands and size of each output are listed below.
  - Fable made 5 tool calls, one Read per file, none refused.
- **Limits.**
  - The control session, which wrote three of the four documents, wrote the prompt (before the scores), copied the
    rubric and launched both reviewers. Neither reviewer saw anything else of it.
  - Fable is of the same family as the author of three documents (Claude); Astra is of the same lab as the author of
    the Reflection (Codex, `gpt-6.1-terra`), and was told nothing about who wrote what beyond what the documents say.
  - Claude Code gives every session the account's e-mail address as context; the Fable reviewer received it. Nothing
    else about the user or the project reached it.
  - The reviewers judged five files. What they could not judge is at the end of each review.
- **What is done with the gaps:** `logs/control_checks/2026-11-30-final-blind-review-decisions.md`.
- **Source of this file:** the launcher's outputs in a folder outside the repository; Codex's rollout (sha256
  `35189a65a68918dd…`) and Claude Code's transcript (sha256 `f386ce6b6aa6ebca…`), which are not in the
  repository. Prompt and reviews are copied unchanged by `tools/make_record_final_review.py`.

## The five files

| File | sha256 |
|---|---|
| `README.md` | `e55d5dd2b2fba1dd…` |
| `report/analysis.md` | `b53d40938a093d5f…` |
| `report/error_analysis.md` | `8ceeeb433aa0d7ea…` |
| `report/reflection.md` | `8efedc472f5ee8dc…` |
| `RUBRIC.md` | `95bd6e539d381d2c…` |

## The two commands

`````text
codex exec -m gpt-6-astra --skip-git-repo-check --ignore-user-config --ignore-rules -C /Users/monacelli/acic-final-review/work --json -o /Users/monacelli/acic-final-review/out/astra_last_message.md -c permissions.carm.filesystem={":minimal"="read", "/Users/monacelli/acic-final-review/work"="read", "/Users/monacelli/.local/share/uv/python"="read"} -c default_permissions="carm" -c web_search="disabled" -c skills.include_instructions=false -c skills.bundled.enabled=false --disable apps --disable browser_use --disable browser_use_external --disable computer_use --disable memories --disable image_generation --disable goals --disable plugins <prompt.md>

claude -p --model claude-fable-5-2 --setting-sources project,local --strict-mcp-config --settings /Users/monacelli/acic-final-review/reviewer_settings.json --tools Read,Glob,Grep --output-format json < prompt.md
`````

## What Astra ran

`````text
text(await tools.exec_command({cmd:"cat README.md report/analysis.md report/error_analysis.md report/reflection.md RUBRIC.md",max_output_tokens:30000}));
    -> output of 40761 characters, truncated
text(await tools.exec_command({cmd:"cat report/analysis.md",max_output_tokens:14000}));
    -> output of 19649 characters
text(await tools.exec_command({cmd:"cat report/error_analysis.md",max_output_tokens:20000}));
    -> output of 40199 characters
text(await tools.exec_command({cmd:"cat README.md report/reflection.md RUBRIC.md",max_output_tokens:10000}));
    -> output of 20176 characters
`````

## What Fable read

`````text
Read /Users/monacelli/acic-final-review/work/README.md
Read /Users/monacelli/acic-final-review/work/report/analysis.md
Read /Users/monacelli/acic-final-review/work/report/error_analysis.md
Read /Users/monacelli/acic-final-review/work/report/reflection.md
Read /Users/monacelli/acic-final-review/work/RUBRIC.md
`````

## Prompt (the same for both)

`````text
You are reviewing a student's project submission before it is handed in. Your working folder holds only five files:

- `README.md`: what the repository is and where each part is;
- `report/analysis.md`: the question, the design, the results and their limits;
- `report/error_analysis.md`: what was checked, how and against what, and the errors that were found;
- `report/reflection.md`: one page on what the student learned;
- `RUBRIC.md`: how the submission is marked, in the course's own words, and what the course asks to hand in.

You have not seen, and will not see, the conversation that produced these documents, the code, the data or any other
file of the repository. Read the five files in full. Judge the four documents against the rubric only, as the person
who marks the project would read them: someone who knows causal inference and AI agents, and knows nothing about this
project.

The rubric has three axes: Verification, Analysis and Reflection. `RUBRIC.md` gives the description and the weight of
each; use its text, not a summary of it. For each axis, list what is missing for the highest mark.

Look in particular for:
- a conclusion that the numbers shown do not support, or that is stated more strongly than they allow;
- a result that is interpreted without its uncertainty, or an exploratory result presented as confirmatory;
- a number with no source named next to it, or two places that give different values for the same quantity;
- a check described without saying what it was compared against, or who ran it;
- a limit of the design that the documents do not state and that changes how a result should be read;
- anything `RUBRIC.md` says must be handed in that a reader could not find starting from the README;
- a passage a careful reader would not understand without having been there.

Do not rewrite any passage and do not propose wording: name the gap. Do not give marks or an overall grade: model
judges are lenient, and only the gaps are used. Do not praise.

Write your review as follows:

- one table per axis, with columns `id`, `where` (file and section, with the sentence quoted when it matters), `gap`
  (what is missing for the highest mark, in one or two sentences), `what would close it` (one concrete addition,
  removal or check, not a rewritten sentence), `would it change the mark?` (yes / probably / no);
- at most 10 rows per table, most serious first; an empty table is a valid answer;
- then a short list, "Across the documents": contradictions between two of the four files, and statements one file
  makes that another should carry;
- then a short list, "Could not judge": what these five files do not let you assess.

Every row must rest on the text of these files: cite the file and the section. Do not guess what the rest of the
repository contains.

`````

## Astra's review

`````text
### Verification — 20%

> “What you checked, how you checked it, and against what. Evidence that the agent’s output was tested rather than accepted. The method is what is marked, not whether errors happened to be found.”

| id | where | gap | what would close it | would it change the mark? |
|---|---|---|---|---|
| V1 | `report/error_analysis.md`, §1.6, V41: “not that each estimate was paired with the right truth”; §1.1, V1 and V7 | The documented checks establish truth calculation, identifier preservation and downstream arithmetic separately, but do not establish that measurement estimates were joined to the correct truth records. An incorrect pairing could survive V41. | Add an independent check of the measurement-file-to-truth mapping, including missing and duplicate identifiers. | yes |
| V2 | `report/error_analysis.md`, §1.4, V28; §2.1, L1; `report/analysis.md`, §2, “B stopped at its own check” | The central planted-data checks are not described sufficiently to assess their validity: the construction of outcomes, planted estimand, stress cells and relation to measurement settings are missing. Thresholds and pass counts alone do not establish what these gates test. | Add a compact specification of the planted-data experiment and its target quantity. | yes |
| V3 | `README.md`, “Reproduce the headline number” and “What is not in this repository” | The README expressly says that individual-effect error cannot be recomputed because per-unit truth is omitted, although PEHE supports the clearest reported separation between methods. This also leaves essential evidence outside the repository under the announcement’s “Everything must be inside the repo.” | Provide an in-repository route to reconstruct and verify the per-unit truth used for PEHE. | yes |
| V4 | `report/error_analysis.md`, §2.3, E40: “a crashed test run showed `exit=0`” | The document describes how exit-status reporting failed and how future commands changed, but does not identify which reported verification results were affected or establish that those results were recovered. | Add a reconciliation of the affected checks with valid rerun receipts or corrected statuses. | probably |
| V5 | `report/error_analysis.md`, §1.4, V25; §2.1, E5 | Repeatability claims for B and C remain unsupported by the cited artifacts: one hash set or hashes of inputs do not demonstrate two equal output sets. Declaring this weakness does not supply the missing verification. | Record a rerun comparison against the frozen output hashes for B and C. | probably |
| V6 | `README.md`, “Reproduce the headline number — to be completed and tried in a fresh clone on 3/12” | The advertised reproduction procedure remains explicitly untested in the submitted draft. Its success from the packaged repository is therefore not established. | Add the outcome and receipt of a fresh-clone execution of the documented commands. | probably |
| V7 | `report/error_analysis.md`, §1.3, V15–V20; `README.md`, “What is not in this repository” | The chronology checks depend on original histories and a private GitHub activity record that the submission excludes. Hashes in a new repository establish content identity, but alone do not establish when that content existed. | Include a dated provenance record supporting the claimed pre-run and pre-score chronology. | probably |

### Analysis — 50%

> “The analysis is appropriate to the data and to the question asked, and the results are interpreted correctly.”

| id | where | gap | what would close it | would it change the mark? |
|---|---|---|---|---|
| A1 | `report/analysis.md`, §3: “The harness did not beat the agent alone”; §4: “had no edge in accuracy”; `README.md`, “The headline result” | The interval allows both a benefit and a disadvantage for B. Failure to meet the prespecified superiority rule supports its recorded verdict, but does not establish absence of a benefit; likewise, intervals containing zero do not establish that methods are practically equivalent. | Remove inferential claims of no advantage or equivalence that go beyond the observed point estimates and superiority-test result. | yes |
| A2 | `report/analysis.md`, §3, “The second lab (exploratory)”: “C-all is worse than C by more than A's spread”; `report/error_analysis.md`, §2.5, TR3 | The analysis gives the adverse point estimate and verdict without the paired squared-error interval reported in TR3, which includes zero. The three-run spread of A is also not an uncertainty interval for this comparison. | Carry the paired interval and its metric into the C-all interpretation in the analysis. | yes |
| A3 | `report/analysis.md`, §3, “The arms differ in their intervals”: “the harness arm reached nominal coverage” | Coverage is interpreted as calibration without uncertainty across settings; 95.7% observed coverage does not establish nominal calibration. The 90.6% average for A also hides substantial variation between independently built pipelines. | Add setting-clustered uncertainty estimates for the coverage results used to make calibration claims. | yes |
| A4 | `report/error_analysis.md`, §1.7, V45 and §2.5, closing paragraph | Plant bias is expressed in SD units of \(y(0)\), whereas measurement bias uses the observed outcome’s SD. The claim that measurement bias exceeds plant bias compares quantities on different scales. | Recompute the compared biases using a common normalization. | yes |
| A5 | `report/analysis.md`, §2, “Data” and “The task”; §4, “Limits” | The report does not state which causal identification assumptions the generator satisfies or which failures the benchmark excludes. Consequently, the reader cannot tell how far accuracy here informs trust under unmeasured confounding, identification failure or different covariate populations; every dataset uses the same covariate rows. | Add an explicit account of the generator’s identification assumptions and the resulting scope of the conclusions. | yes |
| A6 | `report/analysis.md`, §2, “Measures”; §3, “Individual effects” | PEHE is reported without defining whether its truth is the realized potential-outcome difference or a conditional mean effect, or how unit-level errors are aggregated. These targets differ, and this is the outcome supporting the strongest separation. | Add the exact PEHE target and aggregation formula. | yes |
| A7 | `report/analysis.md`, §3, prediction table: P9–P12, especially “P11 \| confirmed” with an empty evidence cell | P9–P12 are counted in “three of twelve” without their propositions or decision rules being stated in the report; P11 supplies no supporting result at all. The reader cannot interpret the complete prediction tally from these documents. | Add the four propositions, their decision rules and the missing P11 evidence. | probably |
| A8 | `report/analysis.md`, §2, “Measures”: “Arm A enters as the mean of its three runs”; §3, prediction table: `pooled_rmse_A` | It is unclear whether A’s displayed RMSE is the mean of three RMSEs or the square root of mean squared error pooled across runs. These are different quantities, and the confirmatory statistic uses the latter aggregation at the squared-error level. | Add the explicit aggregation formula for each reported summary of A. | probably |
| A9 | `report/analysis.md`, §3: “None of the seven paired comparisons … among these arms”; §4: “only the comparison on individual effects” | The seven contrasts are not identified, although the surrounding paragraph also names R-OLS. The reader cannot determine the scope of the non-separation claim or whether it includes the much poorer linear reference. | Enumerate the seven contrasts covered by that statement. | probably |

### Reflection — 30%

> “A clear account of what went wrong, why it went wrong, and what it implies for relying on the agent next time.”

| id | where | gap | what would close it | would it change the mark? |
|---|---|---|---|---|
| R1 | `report/reflection.md`, opening paragraph: “A check that shares its input with what it checks is not an independent validation”; paragraph on C | This merges tuning on validation data with independently implementing a shared specification. Shared inputs and a fixed contract can support useful implementation verification; the limitation is inability to detect shared specification errors, not that agreement was inevitable. | Add a distinction between implementation verification and validation of the method or specification. | yes |
| R2 | `report/reflection.md`, “Next time…”; `report/error_analysis.md`, §1.4, V30 | The proposed remedy is to ask the second lab to review assumptions as well as reproduce code, but the project already included a blind method review. The reflection does not explain what additional review would change, particularly when substantive findings were rejected. | Identify the specific review or decision-process failure that the proposed next-time procedure would address. | probably |
| R3 | `report/reflection.md`, paragraph on personal role and “Next time…”; `report/analysis.md`, §1: “what he expected, not his reasons” | The account says the student delegated his assigned checks and will do them himself next time, but does not explain why he delegated them or which substantive judgment his own check would contribute. The causal account of his reliance on the agent remains incomplete. | Add the student’s reason for that delegation and the particular judgment he now considers necessary to retain. | probably |
| R4 | `report/reflection.md`, “The confirmatory test was refuted: the harness did not beat the agent alone” | This carries the same inferential overstatement as the headline: a prediction failed its decision rule, while the interval leaves the direction of the underlying difference unresolved. | Remove the conclusion of demonstrated absence of benefit from the lesson drawn. | yes |

### Across the documents

- **Seal chronology:** `README.md`, “What this is,” distinguishes P1–P8 from later P9–P12. `report/error_analysis.md`, V15, says “The predictions were sealed before any arm ran” without that restriction.
- **Scope of pre-score checks:** `report/error_analysis.md`, §2.4, says every check in §§1.1–1.6 concerns process, format, repeatability or agreement. V28 and `report/analysis.md`, §2, describe checks against known planted effects. The summary needs to distinguish planted truth from withheld measurement truth.
- **Missing qualification in the headline:** `report/analysis.md`, §4, and the reflection disclose single B/C runs and fixed order while the person learned. `README.md`, “The headline result,” should carry that limitation alongside its general-sounding conclusion.
- **Source traceability in the reflection:** Its numerical claims—98.3%, 76 of 77, and three of twelve—have only a collective source note at the end. The corresponding anchors are `report/error_analysis.md`, L1/L2 and TR4; these should accompany the claims.
- **Freeze scope:** `report/error_analysis.md`, “Where the evidence is,” describes logs, plans and claims as frozen; `README.md`, “Map of the repository,” explicitly identifies `src/`, `answers/` and `results/` as the frozen parts. The scope of the freeze needs reconciliation.

### Could not judge

- Whether referenced code, receipts, logs, tables and hashes exist or support the documents’ claims; only these five files were available.
- Implementation correctness, numerical results, actual isolation and the content or coverage of the tests.
- Whether the mapped agent code and other deliverables are present in the submitted GitHub repository, or whether the required repository link and ZIP are submitted on Blackboard.
- Whether the course accepted the departure from the brief’s “one dataset” and OpenCode setup; these files provide no determination.
- The student’s understanding beyond the recorded decisions and approved reflection. Model authorship or model-run verification is not itself prohibited by the supplied rubric.
`````

## Fable's review

`````text
# Review of the submission against `RUBRIC.md`

All locations refer to the four documents; nothing outside the five files was read.

## Verification (20%)

| id | where | gap | what would close it | would it change the mark? |
|---|---|---|---|---|
| V-1 | `error_analysis.md` 1.6: "None of the checks of part 1 was run by Ludovico by hand, and the amendment's criterion on his own recomputation is not met"; E47 | The rubric marks "what you checked". Every check was run by a model, and the one criterion that required the student's own recomputation was removed by a dated note after the scores were seen. | One recomputation of the headline number by the student himself, from the arms' answers and `truth/datasets.csv`, recorded with its date and what it was compared against. | yes |
| V-2 | `error_analysis.md` V41; `README.md` "Reproduce the headline number"; `analysis.md` §4 last limit | The only check on the headline covers five numbers: the mean difference and four RMSEs. It does not cover the bootstrap interval quoted with the headline, any coverage figure, the PEHE interval (the only one that excludes zero), or the pairing of estimate with truth. The files do not say which file `estimate`, `satt` and `sd_y` are read from; if it is `scores/`, the check shares its input with what it checks, which is the document's own L1/L2 criterion. | A recomputation that starts from each arm's `answers/` and the truth file, joins by dataset id, and reproduces the interval and coverage; plus a statement of what checked PEHE on the real data. | yes |
| V-3 | `error_analysis.md` "Who is who" and the "By, when" column of 1.1–1.5; `README.md` "Who wrote what", last paragraph | Most rows say "control session", which also built the evaluator, launched the arms and wrote the documents. The README says the control sessions of 16–24/11 ran on Claude Opus 5.5, the analyst's own model; the error analysis never gives the checker's model per row. Many rows cite only `notes.md`, the checker's own log, and V7 says "no receipt". | A per-check entry for the model that ran it and the stored artifact that shows it (receipt or record name, or "none"). | probably |
| V-4 | `error_analysis.md` 1.4 (V21–V25), 2.1 "Arm A", E5 | No format check, claims check, audit or re-run is listed for A1–A3, the arm the confirmatory comparison rests on. V21–V23 cover B and C only. B's reproducibility rests on the analyst agent's own claim, which E5 says its cited file does not show; C's is likewise not shown. | A re-run of each frozen measurement script on a sample of datasets by someone other than the arm's agent, with hashes compared to the frozen answers. | probably |
| V-5 | `error_analysis.md` V15 ("git history"), V20, E45; `README.md` "What is not in this repository" | The evidence that seals preceded runs and scores is local commit times and the GitHub activity record of a private repository; the hand-in has a new history. V15 names no one who read it. The lock date was changed by the person it constrains, and `scores/OPENED.json` names a commit with the old date. The marker cannot verify "sealed before" from what is handed in. | The original commit log with timestamps and the exported activity record placed in `provenance/`, with a pointer from V15/V20. | probably |
| V-6 | `error_analysis.md` E43; `README.md` "Who wrote what"; `analysis.md` §4 last table row | Each round of source-checking found new errors: 12, then 8, then 5 in the error analysis, and 17 of 71 in the analysis draft. No round is reported with zero findings, and "the last rewordings… were not checked again". The four documents do not say whether the text added on 26/11 and 30/11 (1.6, 1.7, 2.5, E45–E47, the README's 30/11 rows) was checked. The student's approval of both reports is still pending ("*1/12*"). | A final clean-context pass on the final text of all four files, with its count of findings stated in the files, and the approvals recorded. | probably |
| V-7 | `README.md` header and "Reproduce the headline number — *to be completed and tried in a fresh clone on 3/12*" | The reproduction commands have not been run from a clone, and the section is marked incomplete. | The run in a fresh clone, with its receipt named in the README. | probably |
| V-8 | `analysis.md` §2 "B stopped at its own check"; `error_analysis.md` V28 | B's gate failed (69 of 77, 0.896) and passed after draws were added and pooled. A threshold "fixed in advance" was met by changing the sample after a failure, and this is recorded as a pass with no caveat of the kind L1 gives C-all. "Cell", "draw" and "pooled runs" are not defined. | A statement of what the pooled pass can and cannot show (the pass rate on the added draws alone would do), and definitions of the terms. | probably |
| V-9 | `error_analysis.md` V22, V42, V29, V30, E2, E4 | Sample sizes are given without denominators (10 claims of how many; 4 claims of which arms, drawn by the party being checked). The 44 audit findings and the 20 method-review findings have no disposition; only the 12 spec findings are accounted for. E4's 14 inline runs "were not rechecked", and E2 is "not confirmed by Ludovico". | Denominators for the samples, a disposition count for the findings, and the E4 recheck or a statement of what it leaves open for B's numbers. | probably |
| V-10 | `error_analysis.md` tables 1.6 and 1.7; V2, V10, V23, V33, V37 | Tables 1.6 and 1.7 have no "By, when" column, so V44–V46 name no one. V2 and V23 have no pass criterion. "Sol", "side session", "brief, rule 2", R3, D15 and N9 are used but never defined in these files. | The missing column, a criterion or the words "no criterion" per row, and the terms added to "Who is who". | no |

## Analysis (50%)

| id | where | gap | what would close it | would it change the mark? |
|---|---|---|---|---|
| A-1 | `analysis.md` §1 "Why this data", §2 "Data", §4 "Limits" | The documents never say whether treatment assignment in the simulated data depends only on the 58 covariates given to the agent. If it does, the experiment tests estimation with identification granted, far narrower than "how far can one trust a causal estimate". Also unstated: development and measurement data share the same rows, covariates and 77 settings, so the results generalise to new seeds only. | A limit stating the identification status of the generator and the shared design of the development and measurement data. | yes |
| A-2 | `RUBRIC.md` §1–2 ("Each student is given a dataset"; "a free AI agent, OpenCode… Over four sessions"); `README.md` "What this is" | The project uses locally generated benchmark data, Claude Code and Codex. No file says how this relates to the dataset and agent the brief assigns, or whether the change was agreed. | A statement in the README of the relation to the brief and of any agreement with the instructor. | yes |
| A-3 | `analysis.md` §3 heading "the harness did not beat the agent alone"; `README.md` "The headline result"; `reflection.md` ¶5 | The interval reflects the sampling of datasets and settings for one frozen B pipeline, not run-to-run variation of the harness (A's own spread is 0.002 against a B−A gap of 0.003). No smallest detectable difference is given. The README and the Reflection state the result about "the harness" without the scope that §4's first limit gives. | The interval expressed as a detectable difference in RMSE terms, and the one-run scope placed next to the headline in each file that states it. | probably |
| A-4 | `analysis.md` §1 prediction table (P1–P8 only), §3 table rows P9–P12 ("P11: confirmed", no numbers); `README.md`: "Three of the twelve sealed predictions were confirmed" | P9–P12 and their rules are never stated, and P11 has no number behind it. The three confirmations are P3 (C equals B, "only in the sense that nothing changed"), P11 and P12; the count is given without that. §1 says P9–P12 are forecasts of the control session that the student adopted unchanged. | The text and rule of P9–P12, the numbers for P11, and the composition of the "three" where the count is given. | probably |
| A-5 | `analysis.md` §2 arms table (B: "interview, spec, build, audit; 17–18/11"), §4 "Limits"; `error_analysis.md` E17, E19, E21, E29, V14 | B's interview and spec are those of `B-try1`, a session that read the benchmark's name (E19). The control session recommended options in that interview (E29) after A1's method had appeared on its screen (E21). The analysis presents B as one harness run, cites neither E19 nor E21, and decides P7 on scored arms only. | The spec's provenance stated in §2 and §4, plus a check of whether the approved spec or the `B-try1` transcript shows use of the name. | probably |
| A-6 | `analysis.md` §3 "The arms differ in their intervals", P2, P10, "By setting"; §4 ("the intervals then over-covered (98.3%)") | No coverage or RMSE figure has an interval, yet verdicts and wording rest on them. P2 is refuted at 90.6% against a 90% bound; "reached nominal coverage" and "over-covered" are stated on 231 clustered datasets. A's 90.6% is the mean of 79.7, 96.5 and 95.7 and describes no run. P4 is "refuted" while "none of the three pooled intervals excludes 1"; those intervals are not shown, nor what is pooled. | Setting-level bootstrap intervals for each arm's coverage and for the P4 contrasts, shown next to the verdicts. | probably |
| A-7 | `analysis.md` §3 "Individual effects" and results table; `README.md`: "B and C are worse on individual effects" | This is the only result whose interval excludes zero. It is exploratory, but the README states it without that label. No file says how the AIPW arms produce unit-level effects. C-all's PEHE (0.437) and bias (0.006) equal C's to three decimals although its nuisance learners changed, and this is not explained. A's 0.329 is driven by A2 (0.284); A1 and A3 (0.352, 0.351) sit at R-BART (0.351). A clone cannot recompute it. | Each arm's unit-effect method, an explanation of the C/C-all equality, the comparison per run of A, and the exploratory label in the README. | probably |
| A-8 | `analysis.md` §1 "One confirmatory test" ("sealed on 24/11"), §2 arms table (R-BART "fixed on 24/11") | The decision rules and the reference arm on which P5 is decided were fixed after every agent arm's answers existed and had been inspected (V31 on 19/11; the C-all against C movements; the 0.998 correlation). The "Refuted if" column does not separate what dates from 16/11 and what from 24/11. §4 does not list this. | The seal date per rule in the table, and a limit stating what was visible when the rules and the reference were fixed. | probably |
| A-9 | `analysis.md` §1 "The question", §3–§4 | The stated question is never answered in so many words. The analysis ends on limits and a protocol "shown as one case". `error_analysis.md` 2.5 marks TR1 and TR2 "Could it be seen before? no", but the analysis does not say which protocol check would have flagged anything without the truth. The predictions are recorded with "not his reasons", so the "theory" has no reasoning. | A conclusion that answers the question within the stated scope, and for each protocol row whether it detected a problem before the truth was opened. | probably |
| A-10 | `analysis.md` §3 "The second lab": "accepting the review's findings did not improve accuracy and made the intervals 1.4 times as long"; header "one clause of section 2"; "seven paired comparisons"; "14 of 22… 9 of 22" | C-all differs from C by the accepted findings, the removal of the human decision and the agent's in-sample widening (L1); the sentence attributes the outcome to the first. P9 is "refuted" while the paired interval (−7.7e-07 to 0.000283) includes zero. The seven comparisons, the 22 forecast quantities and the post-score clause of §2 are not identified. | The three components named where the C-all result is read, and the list of the seven comparisons, the 22 quantities and the clause. | no |

## Reflection (30%)

| id | where | gap | what would close it | would it change the mark? |
|---|---|---|---|---|
| R-1 | `reflection.md` footer ("Written by Codex… Read and approved by Ludovico… "); `README.md` "Who wrote what" ("without changes"); `error_analysis.md` E47 | The page the course asks for on "what you learned from the experience" is a first-person text written by a model from a fact sheet and approved unchanged. E47 says the amendment had kept it as the student's own. A marker cannot tell which lesson is the student's. | Text by the student himself, or his own additions marked as his. | yes |
| R-2 | `reflection.md` ¶6 "Next time I would…" | The implications are four procedural changes. The page does not say what the results imply for when to rely on the agent alone: A matched the harness at 1.78–3.99 USD against 10.04 (`analysis.md` §3 "Cost"), and one of three identical runs under-covered at 79.7% with no signal (TR1). | A statement of what he would and would not rely on the agent alone for, tied to those two results. | yes |
| R-3 | `reflection.md` ¶5: "The confirmatory test was refuted: the harness did not beat the agent alone." | The result is stated with no account of why. The estimator was chosen in a steered interview, and BART was already the best family on these data (`analysis.md` §4, third limit); neither is connected to the outcome. | The "why" for the main result, or a statement that the design cannot give one. | probably |
| R-4 | `reflection.md` as a whole, against `error_analysis.md` 2.4 and 2.5 | "What went wrong" is confined to non-independent checks. Absent: A1's under-coverage (TR1), the agent's early "done" (E11), B's worse bias and individual effects (TR2), the harness skipping build and audit (E17), the 14 of 47 errors in the harness and tools, and the error rate of the model-written reports (E43). | The omitted classes named, or a sentence saying what was left out and why. | probably |
| R-5 | `reflection.md` ¶1–4 | The page does not say what was done, how or why, which the announcement asks for. "Plant runs", "gate", "stress cases", "control session", "executable contract", "C-all" and "the spec" are used without definition. A reader of this page alone cannot follow it. | A short description of the experiment and the terms, on the page. | probably |
| R-6 | `error_analysis.md` Part 2 intro ("Each error has… what it was traced to"); tables 2.2 and 2.3 | Only table 2.1 has a "Cause" column. The 31 errors of the harness, tools, control session and protocol have no stated cause, so "why it went wrong" is missing or implicit for most of the record. | A cause for each row of 2.2 and 2.3, or "not traced". | probably |
| R-7 | `reflection.md` ¶5: "each measured coverage fell within the range of its own plant results. Three of the twelve predictions held." | Both statements drop the caveats the reports carry: "a description, not a test"; ranges 6 to 9 points wide; measured bias above the plant bias of B and C; the composition of the three (see A-4). "The confirmatory test was refuted" confuses the prediction with the test and reads a non-separation as a refutation of more than P1. | The caveats carried onto the page, or the two statements removed. | probably |
| R-8 | `reflection.md` ¶1 and ¶4: "I did none of those checks by hand" | The page's own thesis (a check that shares its input is not independent) is not applied to the submission's own verification: V41, V42 and the model-on-model checks of the documents. No consequence is drawn for how far the headline number can be relied on. | The implication of the unmet criterion for the headline, stated on the page. | probably |
| R-9 | `reflection.md` ¶4: "followed its recommendation on a question about checking bias and coverage" | E29 records two questions and two recommendations; it does not say what they were about or that either was followed. The detail has no source in the other three documents. | The source named, or E29 completed with the same detail. | no |

## Across the documents

- **Largest C–B difference.** `analysis.md` §3 gives 5.0e-10 as "the largest difference between their answers" (`results/headline.json`). `error_analysis.md` V31 gives 3.7e-9 for the interval widths, which are part of the answers.
- **Who ran what.** `error_analysis.md` 1.6 says no check of part 1 was run by Ludovico by hand; 1.7, also in part 1, opens with "Ludovico ran the script that opens the scores".
- **Draft date.** `README.md` is headed "Draft of 26/11/2026" and describes events of 30/11.
- **The control session.** `error_analysis.md` defines it as one session with no model named. `README.md` says there were four, the first two on Opus 5.5, and that the error analysis was written by "two control sessions (Claude Fable 5.2)".
- **Promises not kept.** E5 and E39 end "to be stated in the report". `analysis.md` states neither.
- **Bias against plant bias.** `error_analysis.md` V45 and 2.5 say the measured bias (0.006) exceeded the largest plant bias of B and C. `analysis.md` §3 and §4 report only that coverage fell inside the plant range. The two biases are in different units (SD of y(0) against outcome SD) with no comment.
- **Errors in the analysis draft.** "17 of 71 statements not fully supported" appears only in `analysis.md` §4; `error_analysis.md` has no row for it (E43 covers the error analysis only).
- **Interval ratio.** C-all against C is "a median factor of 1.45" in `analysis.md` §2 and "1.4 times" in §3 and TR3. The definitions differ and §3 does not say so.
- **Forecast timeline.** `analysis.md` §1 says the two models' forecasts were sealed in the commit of 16/11. E35 (a forecast question to Astra on 24/11, answer changed) and V40 ("7 probability rows, added later") imply later ones. Neither file reconciles this or defines the 22 quantities.
- **Exposures not carried over.** E19 (benchmark name read by `B-try1`) and E21 (A1's method seen by the control session before B was frozen) are in the error analysis and absent from the limits of `analysis.md`.
- **E19's date.** The row gives two dates for the same finding (17/11 by the remedy log, 18/11 by the notes) and leaves them unresolved.
- **"Sealed predictions".** `README.md` calls all twelve sealed predictions; `analysis.md` §1 says P9–P12 are forecasts of the control session adopted unchanged.
- **Opening date.** The Reflection does not mention the early opening of the scores (E45), which the other three files all declare.

## Could not judge

- Whether any number matches its named source: `results/`, `scores/`, `notes.md`, the receipts, `report/VERIFIED.md` and `docs/reflection_facts.md` were not available.
- Whether the "Refuted if" rules and verdicts match the sealed prediction files and the analysis plan, and what the design spec's decisions and amendment (N9) say.
- Whether the repository contains "the code of your agents" and whether the README's map is accurate.
- Whether the project fits the unquoted parts of the brief (dataset, OpenCode, four sessions, data and privacy rules); `RUBRIC.md` copies only the opening section.
- What "the reflection points in the syllabus" are beyond the rubric row.
- Whether the Reflection fits one page once rendered.
- Whether the generator satisfies the identifying assumptions by construction; the four documents do not say.
- Whether V41's per-dataset inputs were produced independently of `score.py`.
- Whether the estimators, the cluster bootstrap and the scorer are correctly implemented.
`````
