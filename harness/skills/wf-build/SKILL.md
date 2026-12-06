---
name: wf-build
description: Executes an approved spec in small tasks, with the project's checks, proof bound to the version and review according to risk. Launched by hand with /wf-build after the spec's OK.
disable-model-invocation: true
---

# wf-build

Shared modes: `~/.claude/skills/reference/wf-modes.md` — read it before starting.
Spec: `~/Documents/ChatGPT/Harness/docs/specs/2026-11-08-libreria-workflow-design.md`.

**Trigger:** manual only, with an approved spec in `docs/specs/`. If it is missing, **propose** `/create-spec` (or
`/grill-me` first) and stop: the user launches those skills and they are not redone by hand (kit, R24).

**Inputs:** the path of the approved spec; the task plan (in the spec or in the project's task file); the project's
reviewer, if there is one; and the two homes the project **already** has:
- **commands:** its `build-and-verify` skill if it has one, otherwise the section of its `CLAUDE.md` that holds them
  (for example Data_Science, § «Come si misura»);
- **state:** its own files — `TASKS.md`, `DECISIONS.md`, `PROJECT_MEMORY.md` in projects born with `/create-brain`,
  or what the project uses instead (for example the `STATUS.md` files in Data_Science).

State in one line at the start which homes you use. Never create a competing state file (§4 of the modes).

**Owner:** the main agent implements and integrates. Workers only for independent tasks on disjoint files. Reviewer:
the project's (`.claude/agents/`), or `/code-review` for a diff.

## Steps

1. **Read the spec and the commands' home.** The requirements live in the spec, the commands in their home: cite
   them, do not copy them into the brief.
2. **Choose the structure for each task** (§1 of the modes). The default is sequential in the main agent; parallel
   only for tasks with no dependencies and on disjoint files.
3. **For each task:** minimal brief (§2), a test or check that fails before the change when the task allows it, the
   change, the check. A task that loads, cleans or joins tables follows `~/.claude/skills/check-data/SKILL.md`.
4. **Verify with fresh, faithful proof.** Run the project's commands without `| tail` and without losing the exit
   code: `python3 ~/.claude/skills/reference/ricevuta.py esegui --id <task> --input <task files> -- <command>`, or
   `bash -o pipefail -c '…'`.
   - A task is **verified** only if the proof concerns the current version of its inputs.
   - If a later task changes those files, the earlier verification is obsolete and is redone.
5. **Review according to risk** (§5 of the modes). Use the project's reviewer when the change touches the invariants
   or several contributions interact. The main agent rechecks the material findings.
6. **Checkpoint** after each significant task (§4 of the modes), in the state files named at the start: tick the
   task, update where we are, record new decisions — or `/save-state checkpoint`.
7. **Before saying "done":**
   - run `python3 ~/.claude/skills/reference/ricevuta.py stato --radice <repo>`: every receipt of the plan must be
     `valida`. One that is `obsoleta`, `incompleta` or `non_legata` means that check is redone, not reported;
   - then `verification-before-completion`, with the output of both quoted in the message.

## Output and completion

Code and files of the plan, recorded verifications, findings resolved or open, updated state. It is **complete** when
`stato` shows every receipt of the plan `valida` on the final version, the reviewer (if planned) has no blocking
finding open and the spec has not been contradicted. A check run without a receipt counts only with its output quoted
from this final version. A deviation from the spec is asked of the user, never decided silently.

## Errors and resume

- **Failed check:** `systematic-debugging` before fixing. Never change tests, baselines or tolerances to make it pass
  (`build-and-verify`, "Never, to make it pass").
- **A worker's task missing or half-done:** the main agent picks it up from the files. An ID does not guarantee
  recovery.
- **Resume:** §4 of the modes. Recheck the verifications with `ricevuta.py stato --radice <repo>` before going on.

**Coordination cost:** one brief and one integration per delegated task. Below two independent tasks the main agent
works alone.
