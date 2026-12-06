#!/usr/bin/env python3
"""Index of every model call of the project: where its prompt, its response and its model name are kept.

  python3 model_calls_index.py        writes logs/model_calls.csv and prints a summary

Done criterion 4 of the spec and rule 5 of the brief: every call to a model has prompt, response and model saved.
The index has two parts:
  - rows read from the arms' own logs (Claude runs from logs/runs.jsonl, their subagents, the Codex steps);
  - rows written by hand in CONTROL_CALLS below, for the calls made outside the arms by the control sessions.
For every path it names, the script checks that the file exists. `kept` says where the record is:
  "arm"      in the arm's repository (enters the submission repository under arms/<arm>/)
  "project"  in this repository
  "outside"  only in a Claude Code or Codex session folder on Ludovico's Mac, or in the copy of the control sessions'
             transcripts kept on the same Mac, not in the project
  "no"       not kept
It reads file names, run records and manifests only: no message content, no answers, no truth.
"""

import csv
import glob
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS_ROOT = Path.home() / "acic-arms"
ARMS = ["A1", "A2", "A3", "B-try1", "B", "C", "C-all", "probe"]
OUT = HERE / "logs" / "model_calls.csv"
CLAUDE_PROJECTS = Path.home() / ".claude" / "projects"
CONTROL_DIR = CLAUDE_PROJECTS / "-Users-monacelli-Documents-acic-eval"
# From 1/12 some sessions were opened from the course folder: Claude Code keeps their transcripts in its folder for it.
COURSE_DIR = CLAUDE_PROJECTS / "-Users-monacelli-Documents-Data-Science-20595-business-analytics-individual-ai-project"
# Copy of the control sessions' transcripts, outside the repository and never published (they are not redacted).
BACKUP_DIR = Path.home() / "acic-evidence" / "control-transcripts"

# Calls made outside the arms. `paths` are relative to this repository and must exist.
CONTROL_CALLS = [
    {"date": "12-16/11", "who": "control (harness session 69b79743)", "call": "interview and spec of this project (/grill-me, /create-spec)",
     "model": "claude-opus-5-5", "paths": [], "kept": "outside",
     "note": "the approved spec is in the course folder; the session transcript is in the Claude Code folder of another project"},
    {"date": "16/11", "who": "control (harness session 69b79743)", "call": "blind review of the project spec",
     "model": "gpt-6-astra", "paths": [], "kept": "outside",
     "note": "through codex-bridge, whose ledger keeps the first 200 characters of the prompt; full prompt and answer only in that session's transcript and in Codex's rollout"},
    {"date": "16/11", "who": "control e836e272", "call": "forecast of the results from the design alone",
     "model": "gpt-6-astra", "paths": ["predictions/forecast_prompt.md", "predictions/astra.md"], "kept": "project",
     "note": "sealed in fb4dc4f; raw output (astra_events.jsonl, astra_answer.txt) on disk, not tracked"},
    {"date": "16/11", "who": "control e836e272", "call": "forecast of the results from the design alone",
     "model": "claude-fable-5-1 (plus one claude-haiku-5-5 call)", "paths": ["predictions/forecast_prompt.md", "predictions/fable.md"],
     "kept": "project", "note": "sealed in fb4dc4f; raw output (fable_raw.json) on disk, not tracked"},
    {"date": "16/11", "who": "control e836e272", "call": "transcription of the paper's figures (first reader)",
     "model": "gpt-6.1-sol", "paths": ["baseline/transcribe_prompt.md", "baseline/codex_sol.csv", "baseline/codex_stderr.txt"],
     "kept": "project", "note": ""},
    {"date": "16/11", "who": "control e836e272", "call": "transcription of the paper's figures (second reader, subagent)",
     "model": "claude-sonnet-5-5", "paths": ["baseline/transcribe_prompt.md", "baseline/claude_subagent.csv"], "kept": "project",
     "note": "the result is in the project; the subagent's transcript is only in the control session's folder"},
    {"date": "18/11", "who": "control e836e272", "call": "probe: can the analyst of C read Codex's folders?",
     "model": "claude-haiku-5-5", "paths": ["logs/probes/20261118-haiku-armC-codex-homes.jsonl"], "kept": "project", "note": ""},
    {"date": "18/11", "who": "control", "call": "check that the model names answer (one 'OK' each)",
     "model": "gpt-6.1-terra, gpt-6-astra", "paths": [], "kept": "no", "note": "recorded in notes.md (T11) only"},
    {"date": "24/11", "who": "control 9ef180f3", "call": "blind review of the decision rules of the analysis plan (two prompts, one session)",
     "model": "gpt-6-astra", "paths": ["analysis_plan/astra_rules_prompt.md", "analysis_plan/astra_rules_answer.md"],
     "kept": "project", "note": "sealed in 1d56e67; the rollout is in Codex's session folder"},
    {"date": "24/11", "who": "control 9ef180f3", "call": "review of analysis.py against the sealed plan (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-24-review-analysis-code.md"], "kept": "project",
     "note": "prompt and final report copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "24/11", "who": "control 9ef180f3", "call": "row-by-row check of the transcribed analysis inputs (subagent)",
     "model": "claude-haiku-5-5", "paths": ["logs/control_checks/2026-11-24-check-transcribed-inputs.md"], "kept": "project",
     "note": "as above"},
    {"date": "24/11", "who": "control 9ef180f3", "call": "source check of the error analysis draft (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-24-verify-error-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "24/11", "who": "control 9ef180f3", "call": "verification of the proposed guard rule R10 (subagent)",
     "model": "claude-opus-5-5", "paths": ["logs/control_checks/2026-11-24-guard-rule-r10.md"], "kept": "project", "note": "as above"},
    {"date": "24/11", "who": "control 9ef180f3", "call": "verification of the proposed guard rule R11 (subagent)",
     "model": "claude-opus-5-5", "paths": ["logs/control_checks/2026-11-24-guard-rule-r11.md"], "kept": "project", "note": "as above"},
    {"date": "24/11", "who": "control 9ef180f3", "call": "verification of the proposed guard rule R12 (subagent)",
     "model": "claude-opus-5-5", "paths": ["logs/control_checks/2026-11-24-guard-rule-r12.md"], "kept": "project", "note": "as above"},
    {"date": "24/11", "who": "control 4c55500b", "call": "second source check of the error analysis, then of its corrections (subagent, two turns)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-24-recheck-error-analysis.md"], "kept": "project",
     "note": "both prompts and both reports copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "25/11", "who": "control 4c55500b", "call": "English translation of the design spec and of its amendment (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-translation-of-the-spec.md",
                                             "docs/design/design-spec.md", "docs/design/design-spec-amendment-2026-11-25.md"],
     "kept": "project", "note": "prompt and final report copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "25/11", "who": "control 4c55500b", "call": "check of the translation against the Italian originals (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-translation-of-the-spec.md"], "kept": "project",
     "note": "as above"},
    {"date": "25/11", "who": "control 4c55500b", "call": "English translation of the remedy log (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-translation-of-the-remedy-log.md",
                                             "logs/remedy-log.en.md"],
     "kept": "project", "note": "prompt and final report copied unchanged from the subagent's transcript, which stays outside; in the submission repository the translation is `logs/remedy-log.md`"},
    {"date": "25/11", "who": "control 4c55500b", "call": "check of the remedy log's translation against the original (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-translation-of-the-remedy-log.md"],
     "kept": "project", "note": "as above"},    {"date": "25/11", "who": "control 4c55500b", "call": "source check of the analysis draft, sections 1 and 2, then of its corrections (subagent, two turns)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-verify-analysis-draft.md"], "kept": "project",
     "note": "both prompts and both reports copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "25/11", "who": "control 4c55500b", "call": "source check of the fact sheet for the Reflection, then of its corrections (subagent, two turns)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-verify-reflection-facts.md"], "kept": "project",
     "note": "as above"},
    {"date": "25/11", "who": "control 4c55500b", "call": "source check of the README draft and of row V43 of the error analysis (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-verify-readme-draft.md"], "kept": "project",
     "note": "prompt and final report copied unchanged from the subagent's transcript, which stays outside"},    {"date": "25/11", "who": "control 4c55500b", "call": "check that the shortening of the analysis, sections 1 and 2, changed no meaning (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-25-check-analysis-shortening.md"], "kept": "project",
     "note": "as above"},    {"date": "26/11", "who": "control 4c55500b", "call": "source check of the results written into the four documents after the scores were opened (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-26-verify-results-text.md"], "kept": "project",
     "note": "as above"},    {"date": "30/11", "who": "Ludovico, in the Codex app", "call": "checks V41 and V42: recompute_headline.py written and run, the worksheet of four claims filled in",
     "model": "gpt-6.1-terra", "paths": ["recompute_headline.py", "checks_v42/worksheet.md"], "kept": "outside",
     "note": "the results are in the project; prompt and answers only in Codex's own session file (rollout of 30/11, 14:56), started from another folder"},    {"date": "30/11", "who": "control 4c55500b, at Ludovico's request", "call": "the Reflection written by Codex, then one sentence corrected after a fact check (two turns)",
     "model": "gpt-6.1-terra", "paths": ["logs/control_checks/2026-11-30-reflection-by-codex.md"],
     "kept": "project", "note": "both prompts and both answers copied unchanged from Codex's session file, which stays outside; the prompt is in the record; the page it wrote was replaced on 3/12"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "final blind review of the four documents against the rubric (spec decision 15)",
     "model": "gpt-6-astra", "paths": ["prompts/final_review.md", "logs/control_checks/2026-11-30-final-blind-review.md"],
     "kept": "project", "note": "prompt and review copied unchanged; the rollout is in the Codex home made for arm C, outside"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "final blind review of the four documents against the rubric (spec decision 15)",
     "model": "claude-fable-5-2 (plus one claude-haiku-5-5 call of Claude Code)", "paths": ["prompts/final_review.md", "logs/control_checks/2026-11-30-final-blind-review.md"],
     "kept": "project", "note": "prompt and review copied unchanged; the transcript is in Claude Code's folder for the review's working folder, outside"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "two probes of the reviewer's isolation before the final review (what it is given, what it can read)",
     "model": "claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "prompts and answers in the review's working folder and in Claude Code's folder for it, not in the repository; outcome in logs/control_checks/2026-11-30-final-blind-review.md"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "source check of the blind reviewers' rows on verification (subagent, two turns)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-30-check-review-gaps-verification.md"], "kept": "project",
     "note": "prompts and report copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "source check of the blind reviewers' rows on the analysis (subagent, two turns)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-30-check-review-gaps-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "source check of the blind reviewers' rows on the Reflection and between the files (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-30-check-review-gaps-reflection.md"], "kept": "project",
     "note": "as above"},
    {"date": "30/11", "who": "control dfe8c4ec, at Ludovico's request", "call": "the Reflection revised by Codex after the final blind review",
     "model": "gpt-6.1-terra", "paths": ["logs/control_checks/2026-11-30-reflection-revision-by-codex.md"],
     "kept": "project", "note": "prompt and answer copied unchanged from Codex's session file, which stays outside; the prompt is in the record; the page it wrote was replaced on 3/12"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "source check of the changes of 30/11 in the error analysis (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-30-verify-changes-error-analysis.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "30/11", "who": "control dfe8c4ec", "call": "source check of the changes of 30/11 in the analysis and the README, and of the revised Reflection (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-11-30-verify-changes-analysis-readme-reflection.md"], "kept": "project",
     "note": "as above"},
    {"date": "1/12", "who": "control dfe8c4ec", "call": "source check of the removals of 1/12 in the four documents (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-01-verify-removals.md"], "kept": "project",
     "note": "as above"},
    {"date": "1/12", "who": "control 95b60250", "call": "source check of the three passages on V52 (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-01-verify-v52.md"], "kept": "project",
     "note": "summary of the report written by the control session; the subagent's transcript stays outside"},
    {"date": "3/12", "who": "control 95b60250", "call": "source check of the Reflection written by Ludovico (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-03-verify-reflection.md"], "kept": "project",
     "note": "as above"},
    {"date": "3/12", "who": "control 95b60250", "call": "English translation of the remedy log's entries of 30/11 (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/remedy-log.en.md"], "kept": "project",
     "note": "the translation is in the project; prompt and report only in the subagent's transcript, outside; in the submission repository the translation is `logs/remedy-log.md`"},
    {"date": "3/12", "who": "side session 54c04ec5", "call": "read-only check of the numbers of the analysis against the result files (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-03-readers-numbers-analysis.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "3/12", "who": "side session 54c04ec5", "call": "read-only check of the numbers and counts of the error analysis, the README and the Reflection (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-03-readers-numbers-error-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "3/12", "who": "side session 54c04ec5", "call": "read-only check of the consistency between the documents (subagent)",
     "model": "claude-opus-5-5", "paths": ["logs/control_checks/2026-12-03-readers-consistency-across-documents.md"], "kept": "project",
     "note": "as above"},
    {"date": "3/12", "who": "side session 54c04ec5", "call": "read-only inventory of the structure of the two reports (subagent)",
     "model": "claude-opus-5-5", "paths": ["logs/control_checks/2026-12-03-readers-structure-inventory.md"], "kept": "project",
     "note": "as above"},
    {"date": "3/12", "who": "control 9287f035", "call": "source check of the corrections of 3/12 in the error analysis (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-03-verify-corrections-error-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "3/12", "who": "control 9287f035", "call": "source check of the corrections of 3/12 in the analysis and the README (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-03-verify-corrections-analysis-readme.md"], "kept": "project",
     "note": "as above"},
    {"date": "4/12", "who": "side session 1bef4c07", "call": "read-only readings of the analysis for its review with Ludovico (four subagents)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "prompts and reports only in the side session's transcript, outside; what the session proposed and what Ludovico decided is kept by the evaluator outside the submission repository (notes.md, section of 5/12)"},
    {"date": "4/12", "who": "side session 6a668a92", "call": "read-only readings of the error analysis for its review with Ludovico (three subagents)",
     "model": "claude-sonnet-5-5, claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "4/12", "who": "side session 6834c055", "call": "read-only readings of the README for its review with Ludovico (three subagents)",
     "model": "claude-sonnet-5-5, claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "4/12", "who": "side session 7ac0b6b0", "call": "read-only reading of the Reflection against the sources, with no rewording asked (one subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "4-5/12", "who": "side session 8d73c769", "call": "read-only readings of the rest of the repository for its review with Ludovico (six subagents)",
     "model": "claude-sonnet-5-5, claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "check of the decided list of changes to the analysis, before applying it (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-decided-list-analysis.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "5/12", "who": "control 9287f035", "call": "check of the decided list of changes to the error analysis, before applying it (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-decided-list-error-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "check of the decided list of changes to the README, before applying it (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-decided-list-readme.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "check of the decided list of changes to the rest of the repository, before applying it (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-decided-list-rest-of-repo.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "check of three sentences of the Reflection against the sources, no rewording asked (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-reflection-three-sentences.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "check of the final text of the Reflection against the sources, no rewording asked (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-reflection-final-text.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "the decided list applied to the error analysis (subagent, wrote the file)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-apply-decided-list-error-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "the decided list applied to the README (subagent, wrote the file)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-apply-decided-list-readme.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "the decided list applied to the analysis, and the script of its figure (subagent, wrote the files)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-apply-decided-list-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "the decided list applied to the rest of the repository, first part (subagent, wrote the files)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-apply-decided-list-rest-of-repo.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the changes of 5/12 in the error analysis (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-verify-changes-error-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the changes of 5/12 in the analysis and of its figure (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-verify-changes-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the README restructured on 5/12 (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-verify-changes-readme.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "report/VERIFIED.md rewritten as dated lists and the new check of its test (subagent, wrote the files)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-apply-verified-list-form.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the corrections made to the error analysis after the reading of 5/12, and of the ids of the 28 checks of process (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-recheck-corrections-error-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the corrections made to the analysis after the reading of 5/12, and of one title (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-recheck-corrections-analysis.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the corrections made to the README after the reading of 5/12, and of what was added since (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-recheck-corrections-readme.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the sentence Ludovico added to the Reflection on the evening of 5/12 (subagent, asked not to propose wording)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-reflection-added-sentence.md"], "kept": "project",
     "note": "as above"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the changes made to the README, the analysis and the error analysis after the final review (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-final-review-changes.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the five changes of clarity chosen after the second round of the final review (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-clarity-changes.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the last round of changes, the Reflection's reordering included (subagent, asked not to propose wording for the Reflection)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-last-round.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "6/12", "who": "control 9287f035", "call": "source check of how the README puts the project's question (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-06-check-question-readme.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the changes A–E chosen after the readings of the pushed build (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-changes-a-e.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "the pushed build read as an AI grader would, criterion Analysis (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-grader-analysis.md"], "kept": "project",
     "note": "prompt and report copied from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "the pushed build read as an AI grader would, criterion Reflection (asked not to rewrite the page) (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-grader-reflection.md"], "kept": "project",
     "note": "prompt and report copied from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "the pushed build read as an AI grader would, criterion Verification, with every command and test run (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-grader-verification.md"], "kept": "project",
     "note": "prompt and report copied from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "coherence of numbers, dates, ids and names across the documents of the pushed build (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-coherence-pushed-build.md"], "kept": "project",
     "note": "prompt and report copied from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "mechanical sweep of the pushed build: links, rendering, typos, private data, junk files (subagent)",
     "model": "claude-haiku-5-5", "paths": ["logs/control_checks/2026-12-05-cleanliness-pushed-build.md"], "kept": "project",
     "note": "prompt and report copied from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "control 9287f035", "call": "where the documents of the pushed build undersell true strengths, and duplicated hedges (subagent)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-advocate-pushed-build.md"], "kept": "project",
     "note": "prompt and report copied from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "side session 54c04ec5", "call": "last round: the README's path followed as a grader would, every Reproduce command and test run in a clone of the build of 22:29 (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "read-only; prompt and report only in the subagent's transcript, which stays outside with the session's (Claude Code's folder for the course folder)"},
    {"date": "5/12", "who": "side session 54c04ec5", "call": "last round: the brief and the rubric mapped onto the build of 22:29, negative sentences sorted, contradictions sought (subagent)",
     "model": "claude-opus-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "second round: the analysis read cold, for flow and weight (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "read-only, on the build of 21:28 (head 574f7b5); prompt and report only in the subagent's transcript, which stays outside with the session's"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "second round: the structure of the error analysis (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "read-only, on the build of 21:28 (head 574f7b5); prompt and report only in the subagent's transcript, which stays outside with the session's"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "second round: the README read cold, for flow and weight (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "read-only, on the build of 21:28 (head 574f7b5); prompt and report only in the subagent's transcript, which stays outside with the session's"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "second round: inventory of the design choices and where each is explained (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "read-only, on the build of 21:28 (head 574f7b5); prompt and report only in the subagent's transcript, which stays outside with the session's"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "second round: mechanical measures of weight (words, sentence length, ids explained at first use) (subagent)",
     "model": "claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "read-only, on the build of 21:28 (head 574f7b5); prompt and report only in the subagent's transcript, which stays outside with the session's"},
    {"date": "5/12", "who": "control 9287f035", "call": "source check of the two changes Ludovico chose for the Reflection after the final review (subagent, asked not to propose wording)",
     "model": "claude-sonnet-5-5", "paths": ["logs/control_checks/2026-12-05-check-reflection-two-changes.md"], "kept": "project",
     "note": "prompt and report copied unchanged from the subagent's transcript, which stays outside; launched from the session's turns on claude-opus-5-5"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "the README and the analysis read as a grader would, criterion Analysis (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "read-only, on the build of 20:25 (head d8bfec0); prompt and report only in the subagent's transcript, which stays outside with the session's (Claude Code's folder for the course folder); the session's own report is private"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "the Reflection read as a grader would, the page alone and then with the README (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "the error analysis and VERIFIED.md read as a grader would, criterion Verification, seven pieces of evidence followed (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "the README alone, read cold (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "the numbers of the analysis, the README and the Reflection compared with their sources (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "the README's Reproduce commands followed to the letter in a fresh clone (subagent)",
     "model": "claude-sonnet-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "internal references: paths, ids, sections, receipts (subagent)",
     "model": "claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "consistency of names and abbreviations, unexplained jargon (subagent)",
     "model": "claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "word counts, typos, Markdown rendering (subagent)",
     "model": "claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
    {"date": "5/12", "who": "final review session 8a1cb7e9", "call": "inventory of the tree and scan for private data (subagent)",
     "model": "claude-haiku-5-5", "paths": [], "kept": "outside",
     "note": "as above"},
]
# The control sessions themselves (their own model calls are their transcripts).
CONTROL_SESSIONS = {
    "e836e272": ("16-18/11", "claude-opus-5-5", "first control session: evaluator, arms A and B"),
    "0b010367": ("18-23/11", "claude-opus-5-5", "second control session: arm C, C-all, checks of 23/11"),
    "38fbebbc": ("19-20/11", "claude-opus-5-5", "side session: tokens and cost per arm"),
    "9ef180f3": ("24/11", "claude-opus-5-5, then claude-fable-5-2", "third control session: analysis plan, reference arms, analysis code"),
    "d5daf79e": ("24/11", "claude-fable-5-2", "side session: structure of the submission repository"),
    "4c55500b": ("24-30/11", "claude-fable-5-2", "fourth control session: files removed by iCloud, second check of the error analysis, "
                                                  "interview and amendment of the spec, scripts that build the submission repository, first draft of the analysis; from 26/11: the results in the four documents, the checks of 30/11"),
    "63c9fb95": ("30/11", "claude-fable-5-2", "fork of the fourth control session: a prompt to another chat about a different piece of work; no file of the project changed"),
    "24dbdaa9": ("24/11", "claude-fable-5-2", "side session: why iCloud removed the project's files (read-only)"),
    "dfe8c4ec": ("30/11-1/12", "claude-fable-5-2", "fifth control session: opening checks, the final blind review, the checks and the corrections that followed it; "
                                                   "on 1/12 the guide for a recomputation in a spreadsheet and the removal of the attributions from the four documents "
                                                   "(the notes and commit messages of 1-3/12 call this second day 'the sixth session': by session id it is the same one)"),
    "9287f035": ("3-6/12", "claude-fable-5-2, then claude-opus-5-5 for its last turns, on 5/12 and 6/12", "seventh control session: the corrections that followed the four readers of 3/12 (order of the two reports, sentences left "
                                               "behind by the changes of 1/12 and 3/12, the count of the control sessions), this index, the build of 4/12; on 5/12 "
                                               "the changes Ludovico decided in the five review sessions, checked and applied through subagents, and the final build"),
    "1bef4c07": ("4/12", "claude-fable-5-2", "side session, read-only on the repository: review of report/analysis.md with Ludovico; it wrote a list of proposals and his decisions"),
    "6a668a92": ("4/12", "claude-fable-5-2", "side session, read-only on the repository: review of report/error_analysis.md with Ludovico; it wrote a list of proposals and his decisions"),
    "254ea328": ("4/12", "claude-fable-5-2", "the same review of report/error_analysis.md, continued under a second session id (it starts as a copy of 6a668a92): his account of his "
                                             "reading of V52, and the list he decided"),
    "6834c055": ("4/12", "claude-fable-5-2, with some turns on claude-opus-5-5", "side session, read-only on the repository: review of README.md with Ludovico; it wrote a list of proposals and his decisions"),
    "7ac0b6b0": ("4-5/12", "claude-fable-5-2", "side session, read-only on the repository: review of report/reflection.md with Ludovico. It pointed at passages with their sources and "
                                               "asked questions; the sentences he changed are recorded there as written by him, on his word"),
    "8d73c769": ("4-5/12", "claude-fable-5-2", "side session, read-only on the repository: review of the rest of the repository with Ludovico; it wrote a list of proposals and his decisions"),
    "87a83eed": ("5/12", "not known", "a session opened in this project's folder and deleted in the desktop app on 5/12 between 17:44 and 17:52, before any copy of its "
                                      "transcript was made: what it was opened for is not known to the session that keeps this index"),
}
# Sessions opened from the course folder (COURSE_DIR). `folder` says where Claude Code keeps the transcript.
COURSE_SESSIONS = {
    "95b60250": ("1-3/12", "claude-opus-5-5", "sixth control session (its notes and commit messages call it the seventh): V52, the headline number recomputed in a "
                                              "spreadsheet; the documents updated after Ludovico's Reflection; the trial build and the Reproduce commands in a fresh clone"),
    "1896d0a0": ("3/12", "claude-opus-5-5", "fork of the sixth control session, a few minutes on the morning of 3/12; read before it was deleted: no Edit or Write "
                                            "call on a file of the project after the fork; what it was used for is not recorded"),
    "a07c7773": ("3/12", "claude-opus-5-5", "side session: a first start of the session of the Reflection, seven minutes; it read files of the project and changed none"),
    "54c04ec5": ("3/12, 5-6/12", "claude-opus-5-5, then claude-fable-5-2", "side session: the Reflection written by Ludovico, with questions put to him block by block and the cuts and "
                                                                   "corrections he approved; then four read-only readers of the documents (above) and the brief of the "
                                                                   "corrections. It changed report/reflection.md only. On the evening of 5/12, resumed: two read-only "
                                                                   "readers of the build of 22:29 (above) and a list of 14 small changes that Ludovico chose; it changed no file"),
    "61673152": ("5/12", "claude-opus-5-5", "side session opened by Ludovico on the evening of 5/12: review of report/analysis.md, with proposals given in chat; "
                                            "no subagent; it changed no file"),
    "7160b01e": ("5/12", "claude-opus-5-5", "side session opened by Ludovico on the evening of 5/12: review of report/error_analysis.md, with proposals given in chat; "
                                            "no subagent; it changed no file. Two of its points entered the last round of 5/12 (V41 and V52 after L1 and L2; V51's counts)"),
    "924c4949": ("5/12", "claude-opus-5-5", "side session opened by Ludovico on the evening of 5/12: review of the agents' code under arms/, with proposals given in chat; "
                                            "no subagent; it changed no file. Its point on the empty data folder and forms entered the last round (arms/README.md)"),
    "28ea82a9": ("5/12", "claude-opus-5-5", "side session opened by Ludovico on the evening of 5/12: review of the structure of the repository, with proposals given in chat; "
                                            "no subagent; it changed no file. Its points on V41 and V52 and on the Reproduce receipt entered the last round"),
    "8a1cb7e9": ("5/12", "claude-fable-5-2, then claude-opus-5-5", "side session: final review with a clean context, read-only, on the build of 20:25; ten read-only readers (above); it gave "
                                             "Ludovico a list of ten proposals, of which he chose which to apply; then, on Opus 5.5, a second reading of the build of 21:28 "
                                             "for what weighs on the reader, with five read-only readers (above), and seven proposals, of which he chose five. It changed no file of the project"),
}


# In A1, A2 and A3 the run record lists Haiku: it appears only in the token totals of the result ("modelUsage"),
# never in a turn of the transcript.
HAIKU_NOTE = ("claude-haiku-5-5 appears only in the token totals of the run's result (modelUsage: 1,304 tokens in, 19 out); "
              "every turn of the transcript is claude-opus-5-5, so no step of the analysis was Haiku's; what that call was for is not recorded")


def arm_rows(arm: str) -> list[dict]:
    rows = []
    logs = ARMS_ROOT / arm / "logs"
    claude = logs / "claude"
    prompts = sorted(p.name for p in claude.glob("prompt-*.md"))
    runs_file = logs / "runs.jsonl"
    runs = [json.loads(line) for line in open(runs_file)] if runs_file.exists() else []
    seen_sessions = set()
    for i, r in enumerate(runs, 1):
        sid = r["session_id"]
        transcript = claude / f"{sid}.jsonl"
        prompt = prompts[i - 1] if len(prompts) == len(runs) else ""
        rows.append({"group": "arm run", "arm": arm, "date": r["started"][:10], "call": f"headless run {i}" + (" (resumed)" if r.get("resumed") else ""),
                     "model": ", ".join(r.get("models_used") or [r.get("model_requested") or ""]),
                     "prompt": f"logs/claude/{prompt}" if prompt else "logs/claude/prompt-*.md (not matched one to one)",
                     "response": f"logs/claude/{sid}.jsonl" if transcript.exists() else "MISSING",
                     "kept": "arm" if transcript.exists() else "no",
                     "note": HAIKU_NOTE if {"claude-haiku-5-5", "claude-opus-5-5"} <= set(r.get("models_used") or []) else ""})
        seen_sessions.add(sid)
    for t in sorted(claude.glob("*.jsonl")):  # sessions with no run record (interactive)
        if t.stem not in seen_sessions:
            rows.append({"group": "arm run", "arm": arm, "date": "", "call": "interactive session (no run record)", "model": "in the transcript",
                         "prompt": "in the transcript", "response": f"logs/claude/{t.name}", "kept": "arm", "note": ""})
    for sub_dir in sorted(claude.glob("*/subagents")):
        files = sorted(sub_dir.glob("*.jsonl"))
        models = set()
        for m in sub_dir.glob("*.meta.json"):
            models.add(json.load(open(m)).get("model") or "not named in the meta file")
        rows.append({"group": "arm subagents", "arm": arm, "date": "", "call": f"{len(files)} subagent(s) of session {sub_dir.parent.name[:8]}",
                     "model": ", ".join(sorted(models)), "prompt": "in the parent transcript", "response": f"logs/claude/{sub_dir.parent.name}/subagents/",
                     "kept": "arm" if files else "no", "note": ""})
    for d in sorted(glob.glob(str(logs / "codex" / "*" / ""))):
        name = os.path.basename(os.path.normpath(d))
        have = set(os.listdir(d))
        man = json.load(open(os.path.join(d, "manifest.json"))) if "manifest.json" in have else {}
        full = any(f.startswith("rollout-") for f in have)
        note = "" if man else "copied from arm C, where the call was made: prompt and final message only"
        if man and man.get("exit") not in (0, None):
            note = f"exit {man.get('exit')}: {str(man.get('error') or 'failed')[:60]}"
        rows.append({"group": "arm Codex step", "arm": arm, "date": name[:8], "call": man.get("step") or name, "model": man.get("model") or "see prompt.md",
                     "prompt": f"logs/codex/{name}/prompt.md" if "prompt.md" in have else "MISSING",
                     "response": f"logs/codex/{name}/last_message.md" + (" + rollout" if full else " (no rollout)"),
                     "kept": "arm", "note": note})
    return rows


def main():
    rows = []
    for arm in ARMS:
        rows += arm_rows(arm)
    for c in CONTROL_CALLS:
        missing = [p for p in c["paths"] if not (HERE / p).exists()]
        if missing:
            raise SystemExit(f"control call {c['call']!r}: missing {missing}")
        one_file = len(c["paths"]) == 1  # a single file that holds both the prompt and the report
        rows.append({"group": "control call", "arm": "", "date": c["date"], "call": f"{c['who']}: {c['call']}", "model": c["model"],
                     "prompt": c["paths"][0] if c["paths"] else "", "response": c["paths"][0] if one_file else "; ".join(c["paths"][1:]),
                     "kept": c["kept"], "note": c["note"]})
    on_disk = {p.stem[:8] for p in CONTROL_DIR.glob("*.jsonl")}
    # A session deleted in the desktop app leaves a marker in place of its transcript: {"releasedAt": …, "reason": "delete"}.
    released = {}
    for p in CONTROL_DIR.glob("*.desktop-released.json"):
        marker = json.load(open(p))
        released[p.name[:8]] = f"{marker.get('releasedAt', '')[:10]}, reason {marker.get('reason')!r}"
    if on_disk | set(released) != set(CONTROL_SESSIONS) or on_disk & set(released):
        raise SystemExit(f"control sessions on disk {sorted(on_disk)} and deleted {sorted(released)} "
                         f"differ from the list {sorted(CONTROL_SESSIONS)}")
    course_disk = {p.stem[:8] for p in COURSE_DIR.glob("*.jsonl")}
    for p in COURSE_DIR.glob("*.desktop-released.json"):
        marker = json.load(open(p))
        released[p.name[:8]] = f"{marker.get('releasedAt', '')[:10]}, reason {marker.get('reason')!r}"
    lost = [s for s in COURSE_SESSIONS if s not in course_disk and s not in released]
    if lost:
        raise SystemExit(f"sessions of the course folder neither on disk nor marked as deleted: {lost}")
    sessions = [(sid, v, "this project") for sid, v in CONTROL_SESSIONS.items()] + \
               [(sid, v, "the course folder") for sid, v in COURSE_SESSIONS.items()]
    for sid, (date, model, what), folder in sessions:
        copy = sorted(BACKUP_DIR.glob(f"{sid}*.jsonl"))
        if sid in released and copy:
            kept, note = "outside", (f"the transcript was deleted with the session in the desktop app ({released[sid]}); a copy made before that "
                                     "is kept on the same Mac, outside the repository"
                                     + (": it stops at 30/11, 22:54, so the session's work of 1/12 is only in the repository and in notes.md"
                                        if sid == "dfe8c4ec" else ""))
        elif sid in released:
            kept, note = "no", (f"the transcript was deleted with the session in the desktop app ({released[sid]}); "
                                "what the session produced is in the repository and in notes.md")
        else:
            kept, note = "outside", f"the transcript is in Claude Code's folder for {folder}, not in the repository"
        rows.append({"group": "control session", "arm": "", "date": date, "call": f"session {sid}: {what}", "model": model,
                     "prompt": "", "response": "", "kept": kept, "note": note})
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by.setdefault((r["group"], r["kept"]), []).append(r)
    for (group, kept), rs in sorted(by.items()):
        print(f"{group:16s} kept={kept:8s} {len(rs):3d} rows")
    bad = [r for r in rows if "MISSING" in (r["prompt"] + r["response"])]
    print(f"{len(rows)} rows written to {OUT.relative_to(HERE)}; rows with a missing file: {len(bad)}")
    for r in rows:
        if r["kept"] in ("outside", "no"):
            print(f"  not in the project: [{r['date']}] {r['call']} ({r['model']})")


if __name__ == "__main__":
    main()
