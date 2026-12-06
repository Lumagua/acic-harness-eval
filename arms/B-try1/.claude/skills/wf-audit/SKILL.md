---
name: wf-audit
description: Audit with distinct criteria per lens, independent check of doubtful findings and a report ordered by impact, on top of the existing reviewers. Launched by hand with /wf-audit on a project, a diff or the harness.
disable-model-invocation: true
---

# wf-audit

Shared modes: `~/.claude/skills/reference/wf-modes.md`.
Spec: `~/Documents/ChatGPT/Harness/docs/specs/2026-11-08-libreria-workflow-design.md`.

**Trigger:** manual only. Depending on the object, first pick the tool that already exists:
- for the harness (`~/.claude`), **propose** `/reviewer`, which launches `harness-reviewer`;
- for a diff or a PR there is `/code-review`;
- for a project's invariants there is the project's reviewer.

This skill is for when **several distinct lenses** on the same object are needed, with a single report.

**Inputs:** the object (paths, commits or diff); the lenses, i.e. distinct criteria, each with its own reference
requirement (invariants of `CLAUDE.md`, the spec, the manifest's rules, context costs); the report's language.

**Owner:** the main agent defines the lenses, checks the findings and writes the report. Reviewers: the existing ones
for their lenses (project names are not renamed); read-only `general-purpose` for a lens with no reviewer.

## Steps

1. **Fix the baseline:** commit, uncommitted changes, fingerprints of the files under review. Other work may go on:
   the audit works on the baseline and rechecks it at the end.
2. **One lens per reviewer**, at most 2 at a time, with the §2 brief of the modes. The reviewer gets the object, the
   criteria and the requirements, **not** the expected verdict.
   - **Model of each lens, chosen and checked.** Read the reviewer's `model:` line: it wins over
     `CLAUDE_CODE_SUBAGENT_MODEL` (v2.1.318), so a reviewer can run on a smaller model than expected — `revisore-corsi`
     has `model: haiku`. Decide the model the lens needs and pass it as `model` in the `Agent` call, which wins over
     both. After the run, record the model seen in the reviewer's transcript (`message.model`), or "not observed".
   - Every finding states: violated requirement, proof (file:line or command with output), impact, minimal fix.
3. **Check the findings.** The main agent rechecks the material and the doubtful ones: a claim that something is
   missing or broken needs a second method (R3). For each it records *confirmed*, *rejected (reason, false alarm)* or
   *open*. False alarms stay in the report, because they are a cost.
4. **Order by impact**, not by lens. Findings duplicated across lenses are merged and stay linked to their proof.
5. **Recheck the baseline.** If the files changed during the audit, the findings on those files are reviewed or
   marked as relative to the baseline.

## Output and completion

A report in a fixed home, written as the audit goes (it is also the partial report for a resume):
`<project>/docs/audits/YYYY-MM-DD-<object>-audit.md`; for the harness, `/reviewer`'s home `~/.claude/docs/`.
It holds the baseline, the lenses with the model each one ran on, missing lenses, cost, and **one table row per
finding**:

| # | Lens | Violated requirement | Proof | Impact | Status | Rechecked with |
|---|---|---|---|---|---|---|

Status is *confirmed*, *rejected (reason)* — false alarms stay — or *open*; rows are ordered by impact. It is
**complete** when every lens has an outcome (even "missing") and every material finding has a status. **Whoever
evaluates does not fix.** Fixes are later work, with approval.

## Errors and resume

- **Reviewer that returns nothing:** the lens is *missing* and is not declared covered.
- **Resume:** §4 of the modes. Baseline and checked findings live in the partial report.

## Native runtime (pilot only, with explicit consent)

The candidate for a comparison with the native workflow runtime: many independent units and a stable procedure. The
script `wf-audit-nativo.js` does not exist yet; it would be written only for pilot B, with a name different from this
skill, because the docs do not say how a name clash between a workflow and a skill is resolved.

Rules the script must follow:
- a `null` (agent stopped or failed) counts as a missing lens;
- no filter that makes coverage look complete;
- steps with side effects stay outside the agents;
- a result reused after a resume is rechecked if the files changed.

**Coordination cost:** one brief per lens and the check of the doubtful findings. For a single lens, use the existing
reviewer directly.
