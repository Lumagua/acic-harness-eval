# Reader's check of the corrections to the README made after the reading of 5/12

- **When:** 2026-12-05 19:10 to 2026-12-05 19:13 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 26 Bash, 3 Read.
- **Asked to check:** the corrections made to `README.md` after the reading of 5/12
  (`2026-12-05-verify-changes-readme.md`, "What was done with it"), which nobody had checked since, and what was added
  after that reading: the dates of the seventh control session with the paragraph on who drafted and applied the
  changes of 5/12, the point on the three passages of `notes.md` left out, the sentence on the repository's name
  (written that evening) and "State of this version". Working tree, before the commit.
- **What it found:** the twelve corrections supported, with the numbers compared with the result files; the point on
  the three passages agrees with the three marks in `notes.md` and with its section of 5/12; "State of this version"
  supported; every path the README names exists here or in the built tree. Two points not supported as written,
  below.
- **What was done with it, the same evening.** Corrected with its facts: the paragraph on the changes of 5/12 says
  that one of the five side sessions had some turns on Claude Opus 5.5, and that the Reflection's text is Ludovico's
  and was copied into the page by the seventh session, not checked and applied as a list by subagents; the sentence on
  the name keeps only what the sources carry ("The *acic* of the repository's name is the Atlantic Causal Inference
  Conference, whose 2016 competition used data of this kind"): the gloss of "harness-eval", which no file gives, was
  taken out.
- **Not changed:** the paragraph of "Reproduce" names the receipts of the trial build of 3/12 and not those of the
  final builds, which are in `logs/verifiche/` (a build cannot name its own receipt); the two lines that say Ludovico
  wrote the Reflection himself, kept at his decision; `notes.md`, in its section of 3/12, gives the second session's
  dates once as 18–24/11, where the index and this README have 18–23/11 (the correction of 3/12). That "acic" stands
  for that conference is written in no file of the repository: it rests on the README's own sentence in "The design"
  and on the name of the R package, `aciccomp2016`.
- **Not checked again:** the three corrections above.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `a766728f3660c196…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are a reader with a clean context. Your job is a READ-ONLY source check of one document. Write your report in English.

Repository: /Users/monacelli/Documents/acic-eval (an experiment that compares an AI agent working alone, arm A with runs A1–A3, with the same agent inside a harness, arms B, C, C-all, and with reference computations, on 231 simulated datasets whose true effect is known). The repository's `README.md` is the front page of what will be submitted for a university course.

Document to check: `README.md` (working tree, as it is now).

Background. On 5/12 a reader checked this document; its record is `logs/control_checks/2026-12-05-verify-changes-readme.md`. The header of that record has a bullet "What was done with it" that lists the corrections (twelve points) made to the README AFTER that reading, using the reader's facts. Nobody has checked those corrections since. Four more things were added or changed after that reading and are also unchecked:
 (a) the dates of the last (seventh) control session, given as 3–5/12, and the paragraph that says who drafted and who applied the changes of 5/12 (near the table "Who wrote what" / "Written by");
 (b) in "What is not in this repository", a point that says three passages of `notes.md`, in its sections of 30/11 and 1/12, are left out of this copy at Ludovico's request on 5/12, each marked where it was;
 (c) today, at the end of the first paragraph ("What this is"): "The repository's name: *acic* is the Atlantic Causal Inference Conference, whose 2016 competition used data of this kind ("The design", below); *harness-eval*, the evaluation of the harness."
 (d) the sentence under "State of this version" (or wherever the README says which version this is).

What to do:
1. Read the header of the record (the bullets before the prompt) and the earlier reader's report inside it, to learn what each of the twelve corrections was and which source it rests on.
2. For EACH correction listed under "What was done with it", find the passage in the current README and check it against the sources themselves (not against the record): `results/*.csv`, `report/analysis.md`, `report/error_analysis.md` rows (V…, E…), `analysis_plan/`, `predictions/`, `arms/*/logs/interventions.md`, `costs/interventions.csv`, `logs/model_calls.csv`, `notes.md`, the paths the README names.
3. For (a): check the seventh session's dates and model against `logs/model_calls.csv` and `notes.md` (sections of 3/12 to 5/12), and each statement of the paragraph on the changes of 5/12 against `notes.md` (sections of 5/12) and `report/VERIFIED.md`.
4. For (b): find the three places in `notes.md` (search for "left out of this copy") and say whether the README's point describes them accurately (how many, which sections, that each is marked in place), and whether the section of `notes.md` of 5/12 on the passages left out agrees with it.
5. For (c): is it consistent with the sentence in "The design" on the 2016 Atlantic Causal Inference Conference competition and with `report/analysis.md`, section 2 ("Data")? Is anything in it stronger than those sources (for instance, does the repo use the competition's data or data of that kind generated locally)?
6. For (d): is what it says about the version supported by `notes.md` and `report/VERIFIED.md`?
7. By script: every path the README names in backticks that looks like a file or folder of this repository exists (list the ones that do not; `harness/` and `truth/units/` are created only in the built submission tree, so report them separately, not as errors).

Rules:
- Do NOT modify, create or delete any file in the repository. Scratch files only under /private/tmp/claude-501/s/592274572521/scratchpad/reader_readme/ (create it).
- Do not read `logs/control_checks/2026-12-05-check-decided-list-readme.md` or `...apply-decided-list-readme.md`, nor `docs/specs/revisione-2026-12-04/`.
- Do not use shell `grep` with `.{m,n}` quantifiers; use python for such searches.
- Do not propose new wording beyond the facts: for anything not supported, give the facts as the source has them, with file and line.

Report format (plain Markdown, at most about 1,000 words):
- one numbered item per correction, in the order of the record's bullet, then items for (a), (b), (c), (d) and the paths; each with a verdict in capitals — SUPPORTED, STRONGER THAN SOURCE, WRONG, NO SOURCE, or NOT FOUND IN THE DOCUMENT — the line number in the README and the source `path:line` you checked it against;
- then "Anything else": statements you met on the way that a source contradicts (only if you actually checked the source);
- last line: counts of each verdict.
`````

## Report

`````text
READER REPORT on README.md (working tree, 305 lines, sha256 6709036c…). Read-only. Scratch dir created at /private/tmp/claude-501/s/592274572521/scratchpad/reader_readme/ (no scripts kept). I did not open the two excluded 12-05 records or docs/specs/revisione-2026-12-04/.

**The twelve corrections (the record's bullet, in order)**

1. "Neither A (pooled), B, C nor C-all is separated from reference BART on squared error", both places. SUPPORTED. README:14 and :92. `results/comparisons.csv` rows "A vs R-BART" (CI -1.19e-4 to 1.39e-5), "B vs", "C vs", "C-all vs R-BART": all four intervals include zero. "Not proof they are equal" is in both places.
2. A1 coverage on the first screen. SUPPORTED. README:14. `results/posthoc_intervals.csv`: A1 0.7965; A2 0.9654, A3 0.9567, B 0.9567, C 0.9567, C-all 0.9827. All seven table rows (README:81-87: RMSE, coverage, interval, length) match `results/arm_summary.csv` and `posthoc_intervals.csv` after rounding.
3. "C's answers equal B's, up to rounding." SUPPORTED. README:94. `report/error_analysis.md:148` (V31) says "equal up to rounding at the 10th significant digit"; `report/analysis.md:230` gives 5.0e-10; `results/comparisons.csv` C vs B mean_diff -1.1e-13.
4. The plan sealed before any score but after the agent arms' answers existed (V15). SUPPORTED. README:49-50. `report/analysis.md:297` says the same and cites V15. `provenance/FREEZE.md` (final tree): A1-A3 frozen 16/11, B 18/11, C 19/11, C-all 22/11; plan sealed 24/11 14:49 (commit 1d56e67); R arms frozen 24/11 16:47. Small point: the V15 row (`error_analysis.md:121`) itself covers the predictions, not the plan.
5. Rows of `logs/control_checks/` and `logs/guard_proposals/`. SUPPORTED. README:226, 231. `logs/guard_proposals/README.md:1,3,19,20,37` gives R10 and R11 as rules and R12 as the root fix. The folder `logs/control_checks/` has 46 records, and `logs/README.md` describes them as subagent or blind-reviewer records. It also holds the two Codex Reflection records and translation records, so the row is narrower than the folder, not wrong.
6. E29 in the Arm B entry. SUPPORTED. README:248. `error_analysis.md:336`: asked the control session about two questions and got a recommendation for each. The README does not say he followed it. The "first of two fixes, the one it recommended" is supported by `arms/B/results/06_gate_failure.md:26-27` and `arms/B/logs/interventions.md` (one of 13 audit findings applied).
7. "May have steered the choice" in the Arm C entry. SUPPORTED. README:251-252. `error_analysis.md:335` (E28: findings 1, 3, 4, costs only, "framing may have steered the choice"). `arms/C/logs/interventions.md`: accepts 2, 9, 11, 12 and rejects 1, 3-8, 10, so four and eight.
8. The sentence on interventions. SUPPORTED. README:262. `costs/interventions.csv`: A1-A3 0, C-all 0, B 2 (8 min), C 3 (4 min). `notes.md:610` says C's 4 minutes are estimated. `arms/C-all/logs/interventions.md` has only setup rows (5). `arms/B/logs/interventions.md:19-20` says the 17/11 interview and approval are kept outside the log.
9. The table points to the paragraph on 5/12. SUPPORTED. README:266, 267, 269 ("see the paragraph below") lead to :273-280. The heading is "Who did what", with the table column "Written by".
10. The figure row moved to "Scoring and analysis". SUPPORTED. README:202, in group 4. `figure_arms.py` reads only `results/posthoc_intervals.csv` and writes `results/figure_arms.png` (it needs matplotlib).
11. Pointers to `report/VERIFIED.md` and `notes.md` for 5/12. SUPPORTED. `report/VERIFIED.md:85` is the "Changed on 5/12" entry for the README. `notes.md` has 5/12 sections at 1974, 2024, 2094, 2117 and 2134. Caveat: the VERIFIED.md head-table sha for README (`24cd55c8…`) is HEAD's README, and the working tree now differs (the (c) edit). That row and `test_report_verified.py` will not match until the row is updated.
12. `logs/model_calls.csv` for the sessions of 4-5/12. SUPPORTED. Rows 118 (session 9287f035, "3-5/12"), 122 and the neighbouring side-session rows, and the 5/12 subagent rows.

**(a) Seventh session dates, and the paragraph on 5/12**
- 13. Dates and model of the seventh session. SUPPORTED. README:276-277. `logs/model_calls.csv:118`: 3-5/12, `claude-fable-5-2`. `notes.md:1797-1799`: started 3/12, Fable 5.2. The sixth on Opus 5.5, the fourth and fifth on Fable and the third on Opus then Fable also match the CSV and notes. One discrepancy remains: `notes.md:1797` gives the second session as 18-24/11, but `model_calls.csv:110` and README:275 say 16-23/11 for the first two. VERIFIED.md:92 records that "18-23/11" was a deliberate correction.
- 14. "Drafted on 4-5/12 in five side sessions (Fable 5.2), each reviewing one part with Ludovico, who decided." SUPPORTED, with two nuances. `notes.md:1974-1983`: five sessions (1bef4c07, 6a668a92 continued as 254ea328, 7ac0b6b0, 6834c055, 8d73c769), read-only, each wrote a file of proposals and recorded his decisions. First nuance: `model_calls.csv:122` says session 6834c055 had "some turns on claude-opus-5-5". Second nuance: for the Reflection, `notes.md:2061-2063` says the sentences were written by Ludovico and the session only "pointed at passages and asked questions".
- 15. "Subagents of the seventh session (Sonnet 5.5) checked the lists against the sources and applied them." STRONGER THAN SOURCE for the Reflection only. `notes.md:2037`: "the Reflection was changed by this session, by copying Ludovico's text". For the other documents it is supported: `model_calls.csv` rows "check of the decided list" and "the decided list applied to ..." (Sonnet 5.5). The two check records for the Reflection exist.

**(b) Three passages of `notes.md` left out of this copy.** SUPPORTED. README:298-299. A search for "left out of this copy" in `notes.md` finds exactly three marks: line 1399 (a clause, in the section of 30/11, 17:22), line 1678 (two sentences, section of 1/12, 10:46) and line 1709 (two sentences, section of 1/12, 12:40). Each is an italic in-place marker. The section `notes.md:2117-2130` says the same: "three passages ... one clause in the table of 30/11 ... two sentences in each of the two sections of 1/12 ... each place carries a line in italics ... at his request ... the text as it was is in this repository's history up to 30911bb, which goes to the private history repository". That section also says a fourth passage in the draft of 18:06 was committed without it. That one has no marker in the copy, and the README does not mention it.

**(c) The name sentence.**
- 16. The 2016 competition used data of this kind, generated locally. SUPPORTED. README:54-55 and `report/analysis.md:40-41`. `report/analysis.md:80`: `generate.R` builds the datasets with the R package `aciccomp2016`. It does not claim the repository uses the competition's own data.
- 17. "*acic* is the Atlantic Causal Inference Conference; *harness-eval*, the evaluation of the harness." NO SOURCE for the glosses of the repository name. `notes.md:881` and `repo_structure.md:193,220` only record the name `acic-harness-eval` as Ludovico's choice. The expansion of "acic" is implicit in `notes.md:160` ("ACIC, Dorie, Atlantic Causal"). No file says what "harness-eval" stands for.

**(d) "State of this version" (README:301-305).** SUPPORTED in substance. The V51 reference is correct (`error_analysis.md:245`: two blind reviewers, Astra and Fable, and the documents changed on 30/11). The VERIFIED.md pointer is correct. "Final version, 5/12/2026" matches `notes.md:2117-2162` (final build of 5/12, nothing pushed). `notes.md:2161` says Ludovico's approval of the two reports as they are now, and his yes to the push, are still waiting. The README says the 4/12 approval covers "the list of what had changed" (README:259-260), which is consistent with that.

**Paths (script).** 87 backticked paths are found in the working tree. The ones that are not there:
- Only in the built tree (`~/acic-harness-eval-final`, all present there): `arms/A1`, `A2`, `A3`, `B`, `B-try1`, `C`, `C-all`, `R-BART`, `R-BART-plain`, `R-OLS`, `probe`, `arms/B/logs/interventions.md`, `arms/C/logs/interventions.md`, `provenance/FREEZE.md`, `provenance/agent_data_sha256.csv`, `provenance/redaction_log.csv`.
- `harness/` and `harness/README.md`: only in the built tree, as you said. `truth/units/` is in the working tree but not in the built tree.
- In-arm relative names (`src/`, `answers/`, `plan.md`, `mistakes.md`, `logs/`, `docs/`, `tests/`, `codex/`, `logs/codex/`): all present in B, C and C-all (`codex/` and `logs/codex/` in C and C-all only), and `plan.md`, `mistakes.md`, `src/`, `answers/`, `results/`, `logs/` in A1-A3. `data/derived` is named only as left out.
- No dangling path. The `reproduce-clone-trial` receipts exist twice in `logs/verifiche/`.

**Anything else**
- README:258 and :268: "He wrote `report/reflection.md` himself". `notes.md:1743-1748` and `model_calls.csv` (session 54c04ec5) say a Claude Code session asked him questions block by block and applied the cuts he approved. You said this was kept at his decision. `notes.md:2063-2065` also records it.
- README:113-115 cites only the 3/12 trial receipts. Receipts of the final build also exist (`logs/verifiche/20261205-190726-…-reproduce-clone-76388`, `notes.md:2134-2160`). Not wrong, only older.

Counts: SUPPORTED 17 (the twelve corrections, items 13, 14 and 16, (b) and (d)); STRONGER THAN SOURCE 1 (item 15); WRONG 0; NO SOURCE 1 (item 17); NOT FOUND IN THE DOCUMENT 0. Paths: 0 missing.
`````
