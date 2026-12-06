---
name: grill-me
description: Before creating any file or code, interviews the user in depth until there is shared understanding; then summarises and proposes which skill to move on to for writing the assets.
disable-model-invocation: true
---

# grill-me

**Trigger:** user-invoked — at the start of a project or a feature, before writing any asset. It is the alternative to the "mega-prompt": instead of dumping everything into one prompt, let the agent pester you with questions.

**Why:** the real bottleneck is not writing the code, it is the *Design Concept* (Brooks) — the shared, invisible idea of what is being built. If it is missing, the agent "doesn't do what you want" because of a communication barrier, not because of inability.

## Steps

0. **Look around before you speak.** Read what is already in the folder — notes, data, README, scripts, existing code — and use it to anchor the interview. The questions must arise from what the material **leaves open**, not repeat what is already written. If the folder is empty, say so and start from the goal.
1. **Do not create anything.** No files, no code, until Step 4 is satisfied.
2. **Interview one question at a time.** Start from the goal, then drill down: input/output, assumptions, constraints, edge cases, done criteria. Prefer multiple-choice questions, and **every multiple-choice question carries a recommended option**: put it first, mark it "(Recommended)", and give the reason in one line — the user decides faster against a stated opinion than against a neutral list (asked for on 2026-10-28 after three questions without one). Keep going as long as ambiguities remain — even dozens of questions.
3. **Resolve decision dependencies branch by branch:** each answer can open new questions; close them before moving on. Do not go past an unresolved fork.
4. **Verify shared understanding:** summarise in your own words what you will build; ask for explicit confirmation. If the user corrects you, go back to Step 2.
5. **Summarise and stop.** Close the interview with a structured summary of what you have understood — goal, non-negotiable constraints, assumptions, closed decisions (with the why), done criteria, points still open. It must be readable as a mini-specification, not as a list of chat lines.
6. **Propose the next step, do not carry it out.** The natural follow-up is `/create-spec`: the summary becomes the design doc (goal, decisions with the why, edge cases, done criteria, task plan). After the spec, `/create-brain` produces the project's permanent assets. If the project is small and the spec would be overhead, you may go straight to `/create-brain`.

   They are user-invoked: **the user runs them**, not you. Propose and wait for the answer.

## Anti-patterns to avoid

- Starting to write code or files "for now" while things are still being clarified (breaks Step 1).
- Asking all the questions in a single block: one at a time, so each answer guides the next.
- A multiple-choice question with no recommended option: the user is asked to choose without knowing what the agent would choose (breaks Step 2).
- Writing the project files on your own at the end of the interview: the interview and the writing of the assets are **two separate acts**, and it is the user who decides when to move from one to the other (breaks Step 6).
