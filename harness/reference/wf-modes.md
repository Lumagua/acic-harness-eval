# Shared modes of the `wf-*` workflows

The one shared file of `wf-research`, `wf-build`, `wf-debug` and `wf-audit`: they point here and do not copy it.
Spec: `~/Documents/ChatGPT/Harness/docs/specs/2026-11-08-libreria-workflow-design.md`, decisions 3-10 (approved
2026-11-08; installed in English 2026-11-08). Reports and outputs are written in the user's language.

## 1. Choosing the structure (the main agent, during normal planning)

| Situation | Structure | Note |
|---|---|---|
| Small and clear (one change, one file, one question) | main agent, no workflow | the default |
| Dependent steps, or steps on the same files | sequential, in the main agent | delegating here costs more than waiting |
| Truly independent questions or parts | bounded parallel (§3) | at most 2 concurrent workers, a hypothesis to test |
| Delicate result (data, publication, harness rules) | independent check (§5) | in a fresh context, never a fork |
| Many units with a stable, already exercised procedure | native runtime candidate | only with explicit consent: see `wf-audit` |

No separate classifier. State the choice in one line at the start ("structure: sequential, because…").

## 2. Minimal brief for every task

```
Result: <what must exist at the end, and in what form>
Scope: <assigned files, written only by this worker> · do not touch: <the main agent's and other workers' files>
Constraints: <from the spec: a pointer to docs/specs/…#section, not a copy>
Required proof: <the command or check that proves the result; for research: sources with date and section>
Output language: <…>   Model: <only if different from the default, passed in the Agent call>
Do not delegate to other agents.
```

The spec stays the source of the requirements, the project's `build-and-verify` skill stays the home of the commands.
No contract negotiation for micro-tasks.

**Model.** If a role must run on a model other than the default, pass `model` **in the `Agent` call**: measured on
v2.1.318 (2026-11-08), the call wins over the agent's `model:` line, which wins over `CLAUDE_CODE_SUBAGENT_MODEL`; on
v2.1.29x the variable had won over the `model:` line (Data_Science R47). Record the model actually used when it is
observable (the subagent's transcript, or `modelUsage` of a headless run).

## 3. Parallel mode

1. **Truly independent parts:** none needs another's result and the assigned files are disjoint. Otherwise work in
   sequence.
2. **At most 2 concurrent workers** as the starting configuration. Each gets the §2 brief. Workers do not delegate.
3. **A worker that returns nothing, fails or stops half-way counts as *missing*.** It is not removed from the
   denominator and coverage is not declared complete. Relaunch it at most once, with the reason; then the main agent
   does the work or declares it uncovered.
4. **Integration belongs to the main agent:** it reads the outputs, resolves conflicts and writes the shared files.
5. **Declare the coordination cost:** number of tasks, subagent tokens (from the `Agent` result), main agent "not
   measured separately" when there is no measurement.

## 4. Continuity mode (long work)

**One home for each piece of information** (no new state file). The table names the files of projects born with
`/create-brain`; a project that keeps its state elsewhere (for example the `STATUS.md` files in Data_Science) uses its
own files, named in one line at the start:

| Information | Authoritative home |
|---|---|
| Goal and constraints | the spec in `docs/specs/` and `CLAUDE.md` |
| Tasks | `TASKS.md` |
| Decisions | `DECISIONS.md` |
| Results | the files and the commits |
| Verifications | the receipts in `logs/verifiche/` (`ricevuta.py`), or the output quoted in the message |
| State and next step | `PROJECT_MEMORY.md` (where we are, what is open, first step) |
| Workers' details | their assigned files; the main agent keeps only the pointer |

**Light checkpoint:**
- *When:* after a significant task, after an important decision, and before a planned compaction. For a long task,
  save partial results too, marked as partial.
- *How:* `/save-state checkpoint` (Steps 1, 2, 4, 5 and 10 only, no remedy analysis), or by hand in the same files.
- *Avoid:* starting the full `save-state`, duplicating the history.
- *Workers still running:* a result still being written is never marked done.

**Context threshold.** 75 % is a candidate threshold for *preparing* (a checkpoint), not a rule, and no workflow
compacts by itself. Compaction is the runtime's: automatic near the model's context limit unless an auto-compact window
is set (the built-in autocompact command, or `autoCompactWindow`; docs context-window and model-config, read 2026-11-11; none set here), or
`/compact` launched by the user. Before an automatic compaction the PreCompact hook `skills/reference/precompact.py`
tells the summary what to keep (state files, uncommitted files, last request and last reply already sent); it never
blocks. A manual `/compact` carries its own instructions: `/compact <what to keep>`.
- The measurement comes from the runtime: the status line's `context_window.used_percentage`, which counts input tokens
  only and is `null` at session start and after `/compact`. Shown by `skills/reference/statusline.py` since 2026-11-08.
- Without a measurement the percentage is *unknown*, not zero.
- Percentage, occupied tokens and subscription usage are different quantities.
- No forced compaction at every phase.

**Resume** (after a compaction, in the same session or in a new one):
1. reread `PROJECT_MEMORY.md`, then the spec and `TASKS.md`;
2. check `git status` and the fingerprints of the cited files;
3. check the verifications: `python3 ~/.claude/skills/reference/ricevuta.py stato --radice <repo>`. A verification
   whose inputs changed is obsolete and must be redone;
4. reconcile the tasks: a saved ID proves neither that the agent is alive nor that it can be recovered in a new
   session. Check what it actually wrote;
5. mark duplicated, incomplete or obsolete work before restarting.

Keep the three situations apart:
- **compaction:** the context is summarised, background agents may still be alive;
- **resume of the same session:** the conversation is there, the processes maybe not;
- **new session:** only the files count.

## 5. Proof and review

- **Produced, verified, obsolete.** A result is *verified* only with fresh proof bound to its version: commit and
  uncommitted changes, or the fingerprints of the inputs. If the sources or data used by the check change, the
  verification is obsolete even when the output is the same.
- **Exit code.** A verification command never goes through `| tail` or `| head`: use
  `python3 ~/.claude/skills/reference/ricevuta.py esegui --id <name> --input <path> -- <command>` or
  `bash -o pipefail -c '…'`. An exit code of 0 does not prove by itself that any test ran.
- **Receipt inputs.** Always declare the inputs with `--input`: without inputs the receipt is `non_legata` and does not
  count as a verification. Choose folders the command does not write to: a command that changes its own inputs gives
  `indeterminato`.
- **Proportionate review.** It triggers on risk, difficulty or interaction between contributions. Use the project's
  reviewers (for example `revisore-corsi` in Data_Science) or `harness-reviewer` for `~/.claude`. One reviewer per
  worker is the reinforced mode, not the default.
- **Reviewer in a fresh context.** The independent reviewer gets the spec, the result and the proof, never the expected
  verdict. Do not call it "blind" when the mechanism cannot be verified.
- **Every finding** states the violated requirement, the proof, the impact and the minimal fix. The main agent checks
  the material findings and records *accepted*, *rejected (reason)* or *open*. Whoever evaluates does not fix.
- **Failures.** Before changing an instruction, tell the cause apart: prompt, data, tools, runtime or evaluator.
