---
name: create-spec
description: Writes the design doc of a feature (goal, decisions recorded with the why, edge cases, done criteria, task plan) BEFORE touching the code, in the project's spec format.
disable-model-invocation: true
---

# create-spec

**Trigger:** user-invoked — at the start of a feature, when the goal is clear enough to
be written down but the code does not exist yet. If instead the goal is still unclear,
the step before is `/grill-me`: first the interview, then the spec.

**Why:** specs before code. The spec is the contract: it fixes the decisions once, with
the why, so that neither the agent nor the user reopens them halfway through the
implementation. The code is judged against the spec, not against the memory of a
conversation.

## Steps

1. **Do not write code.** No source files until the spec is approved by the user.
2. **The specs' home is `docs/specs/`**, created if missing, as the global `CLAUDE.md`
   requires. If the project also has `docs/superpowers/specs/`, say so in one line and
   leave the specs already there where they are. File name: `YYYY-MM-DD-<slug>-design.md`.
3. **Gather the material.** Read the project's relevant files (CLAUDE.md, memory,
   existing code, any notes or sources the user has pointed to) before writing: the spec
   must be anchored to what is there, not generic.
4. **Write the spec** with these sections (adapt them, do not force-fill them):
   - **Date / Source** — when, and from which material it arises (files, Excel, notes).
   - **Goal** — what is being built, in one paragraph. What is NOT included.
   - **Recorded decisions** — a numbered list; each decision with the why and, if
     useful, the rejected alternative.
   - **Edge cases** — the awkward inputs or scenarios and how they are to be handled.
   - **Done criteria** — how to verify that it is finished (tests, tolerances,
     observable behaviours).
   - **Task plan** — the order of implementation, small and verifiable tasks.
5. **Close the forks, do not hide them.** If ambiguities that change the design emerge
   while writing, ask the user a few targeted questions (one at a time) and record the
   answer as a decision. For deep interviews, propose `/grill-me`.
6. **Get the spec approved.** Present the spec and stop: implementation starts only
   after the explicit OK, and follows the spec's task plan.
