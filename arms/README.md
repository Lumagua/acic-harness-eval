# arms/

One folder per way of producing the answers. Code is in `src/`; answers in `answers/`; each run's prompt and
transcript in `logs/claude/` (`prompt-*.md` is the prompt, `*.jsonl` the transcript); `../logs/model_calls.csv`
lists every prompt and response. Each arm is frozen: `../provenance/FREEZE.md` has the hashes of `answers/`,
`src/` and `results/`. `CLAUDE.md`, `TASK.md` and `analyst` are the same in every agent arm; `pilot/` is the same
in A1-A3 and in B, B-try1, C, C-all, and differs between the two groups in `exposures.py` and its test. These are
the instruments and the task sheet, not the method. In B, B-try1, C and C-all the hidden folder `.claude/skills/`
holds the four harness skills (copies of `../harness/skills/`).

| Arm | What it is | Code | Prompts (in `../prompts/`) | Answers | Logs |
|---|---|---|---|---|---|
| A1, A2, A3 | the agent alone, one prompt | `A1/src/`, `A2/src/`, `A3/src/` | `arm_A.md` | `A1/answers/` etc. | `A1/logs/` etc. |
| B | the agent inside the harness: interview, spec, build, audit; a person answers | `B/src/` (`aipw.py` estimator; `07_measure.py` writes the answers) | `arm_B_build.md`, `arm_B_fix1.md`, `arm_B_audit.md`, `arm_B_audit_fix1.md`; the interview and the spec were typed in the session (no prompt file; see `B-try1/logs/`) | `B/answers/` | `B/logs/` (`interventions.md`: the person's actions) |
| B-try1 | first attempt at B, archived, never scored, no answers; its own `README.md` says "Arm B" | `B-try1/src/` | none (interactive) | none | `B-try1/logs/` |
| C | B's spec plus Codex: spec review, re-implementation, method review | `C/src/`; Codex's code `C/codex/terra/out/code/` | `arm_C_build1.md`, `arm_C_build2.md`, `arm_C_audit.md`, `arm_C_audit_fix.md`; Codex steps `arm_C_astra_spec.md`, `arm_C_terra.md`, `arm_C_astra_method.md` | `C/answers/` | `C/logs/`; Codex calls in `C/logs/codex/<time>-<step>-<model>/` |
| C-all | as C, every Codex finding accepted, no human decision (exploratory) | `C-all/src/`; `C-all/codex/terra/out/code/` | `arm_Call_build1.md`, `arm_Call_build2.md`, `arm_Call_fix.md`, `arm_Call_fix_continue.md`, `arm_B_audit.md` (the same file as `arm_C_audit.md`); same Codex steps as C | `C-all/answers/` | `C-all/logs/`, `C-all/logs/codex/` |
| R-BART, R-BART-plain, R-OLS | reference methods run by script, no agent | `../run_R.R` | none | `R-BART/answers/` etc. | `R-BART/run_log.csv`, `session_info.txt`; freeze in `../r_freeze/` |
| probe | tests of the isolation of the arms | none (`../run_arm.py`, `../codex_step.py`) | `dryrun.md`, `arm_C_probe.md`; short test prompts in `probe/logs/claude/` | none | `probe/logs/`; Codex probes in `probe/logs/codex/<time>-probe-<model>/` |

How the arms differ: `../make_arm.py` makes an arm folder; `../setup_arm_C.py` writes C's spec (B's spec plus
`../arm_C_amendments/`); `../codex_step.py` runs a Codex step from outside the arm. `../arm_template/` holds the
files every arm starts from.

What an arm folder does not hold: the data. Each arm's `data/README.md` describes the 77 development and 231 measurement files the agent read in `data/raw/`; that folder is empty here, because the datasets are not in this repository (`generate.R` rebuilds them from `seeds.json`; `provenance/FREEZE.md` lists what each freeze covers). In A1, A2, A3 and B-try1, `mistakes.md` is the empty form every arm starts from (`../arm_template/`), and in A1, A2 and A3 `plan.md` is the analyst template's unfilled form: the A runs' prompt names neither file, and in B-try1 the harness's build and audit steps never ran (`report/error_analysis.md`, E17). The errors found in every arm are in `report/error_analysis.md`.
