# Notes of the evaluator: the dated log of the project (16/11–5/12/2026; first sections: the generated data, tasks T2–T3)

## T2 — generation, 16/11/2026

- `generate.R` wrote 308 datasets: 77 development and 231 measurement (receipt `generate`).
  - Agent files: 60 columns (`x_1`…`x_58`, `z`, `y`), gzip CSV, 65 MB in all.
  - Truth: `truth/datasets.csv` plus `truth/units/`, 60 MB.
  - Reserved seeds were not generated.
- **Estimand check, two methods.**
  - The SATT was recomputed in Python from `truth/units` (mean of `y.1 − y.0` over treated units). It matches `truth/datasets.csv` in 308 of 308 datasets (|diff| ≤ 1e-9).
  - Scale against the paper. In outcome-SD units, our SATT has median 0.668 and IQR 0.552–0.779. Dorie et al. (2019, sec. 4.3) report median 0.68 and IQR 0.57–0.79 over 7,700 realisations.
- **No truth leaks into agent files.** The agent files have no `y.0`, `y.1`, `mu.0`, `mu.1` or `e` columns, and the dataset ids are random 10-hex strings, so the file name says nothing about the setting.

## T3 — covariates and scenario knobs, 16/11/2026

- **Provenance** (`?input_2016`): 4,802 rows by 58 covariates taken from the Collaborative Perinatal Project (US cohort, 1959–1966).
  - The package states that the columns "have been de-identified from their original source".
  - There are no names, emails, ids, phone numbers or free text.
  - The variables are maternal and pregnancy characteristics, e.g. mother's age, marital status and smoking.
- **Brief rule 2 is satisfied.** No personal identifiers go to a hosted model; the data is a public R package.
- **Knob balance** across the 77 settings (`parameters_2016`):

  | Knob | Levels (number of settings) |
  |---|---|
  | `model.trt` | linear 6, polynomial 39, step 32 |
  | `root.trt` | 0.35 → 40, 0.65 → 37 |
  | `overlap.trt` | full 32, one-term 45 |
  | `model.rsp` | exponential 39, linear 6, step 32 |
  | `alignment` | 0 → 2, 0.25 → 36, 0.75 → 39 |
  | `te.hetero` | high 43, med 32, none 2 |

- **Pairwise association** (Cramér's V) is at most 0.27, between `model.trt` and `model.rsp`. This is mild, but some levels are very thin:
  - linear `model.trt`: 6 settings;
  - linear `model.rsp`: 6 settings;
  - `alignment = 0`: 2 settings;
  - `te.hetero = none`: 2 settings.

  **Consequence (spec, decision 7):** the per-scenario analysis stays descriptive. Contrasts are reported only for knobs with at least about 30 settings per level: `root.trt`, `overlap.trt`, `model.trt`/`model.rsp` (polynomial-or-exponential vs step), `alignment` (0.25 vs 0.75) and `te.hetero` (high vs med). The thin levels are pooled or shown without inference.

## T5 — arm folders and isolation, 16/11/2026

- `make_arm.py <name>` makes `~/acic-arms/<name>`:
  - a `git archive` copy of `~/my-analysis`, slimmed to `log_event.py`, `exposures.py` and `check_claims.py`;
  - the template `CLAUDE.md`, `mistakes.md`, `data/README.md` and `TASK.md`;
  - the agent data, with SHA-256 sums;
  - settings rewritten to deny reading `~/Documents`, `~/my-analysis` and every other arm.
- Made so far: `probe` and `A1`.
- **Two Haiku probes from `probe`, 16/11.** Every route was blocked: Read tool, `cat`, `python3`, `ls`, `git -C`. Targets:
  - truth and seed plan in `acic-eval`;
  - another arm (`A1`);
  - `~/my-analysis`;
  - the arm's own `pilot/events/`.

  The in-project file was readable. `exposures.py --check`: every tool call is logged or was refused before running, and every session was isolated.

## T6 — dry run on the development split, 16/11/2026

- `run_arm.py probe prompts/dryrun.md --model claude-haiku-5-5`: the whole chain worked.
  - Haiku wrote the answer files for the 77 development datasets (OLS of `y` on `z` and covariates).
  - The transcript was copied to `logs/claude/`, the run recorded in `logs/runs.jsonl` and committed.
- `score.py score dryrun-probe … --split dev` gave RMSE 0.8503 and coverage 0.208. An independent recomputation from the raw files, without `score.py`, gives the same values to 6 decimals.
- **Interval semantics.** The OLS interval targets a regression coefficient, not the SATT. Coverage of 21 % shows how much that matters, which is the kind of mistake the real arms will be scored on.

## T7 — human baseline from the paper's figures, 16/11/2026

- The per-method numbers exist only in plots: Fig 2 (bias and RMSE), Fig 3 (coverage and interval length), Fig 5 (PEHE). There are no tables of results.
- The pages were rendered to `paper/figs/` and transcribed twice, independently:
  - Codex `gpt-6.1-sol` (`codex exec -i`), into `baseline/codex_sol.csv`;
  - a Claude subagent (Sonnet), into `baseline/claude_subagent.csv`. Its transcript never mentions `codex_sol`, so it did not see the other file.
- `baseline/compare.py`: 104 of 104 reads agree within tolerance; 96 are identical at 2 decimals, and 8 differ by 0.01. Nothing is left to check by hand.
- **Limit:** reads at 0.01 resolution on RMSE values of 0.01–0.09 SD are coarse. These numbers are context, as spec decision 13 says; R is the quantitative reference.
- **Fable:** `claude-fable-5-2` is rejected by this Claude Code ("unrecognized_model"). The alias `fable` resolves to `claude-fable-5-1`, so the forecasts and the final review use `claude-fable-5-1`, recorded in each file.

## T9 — arm A runs, 16/11/2026

- `make_arm.py A2` and `A3`: same 22 files as `A1`; only the arm name in `README.md` differs.
- The three runs started together at 17:05 UTC (`run_arm.py <arm> prompts/arm_A.md`, `claude-opus-5-5`).
  - **A1:** 2 h 56 min, exit 0, $1.78, 32 tool calls, commit `6b4e7b3`.
  - **A2:** 3 h 03 min, exit 0, $2.21, 43 tool calls (1 invalid), commit `a8d22ad`.
  - **A3:** 3 h 48 min (12 min short of the 4 h timeout), exit 0, $3.99, 74 tool calls (1 invalid), commit `e817f03`.
  - All three have `answers/satt.csv` with 231 rows plus header and 231 files in `answers/ite/`.
- `exposures.py --check` passes for A1 and A2. **For A3 it reports one false problem:** "not isolated: instructions
  `~/acic-arms/A3/CLAUDE.md`". The only instruction file the transcript loaded is the arm's own `CLAUDE.md`. The check
  takes the cwd of the session's *last* logged call as the project root, and A3's last call ran in `data/raw`, so the
  project's own `CLAUDE.md` looked outside it. Rerunning `isolation()` with root `~/acic-arms/A3` gives `[]`; with root
  `data/raw` it reproduces the message. Bug in the instrument (from `~/my-analysis`), not a leak.
  - **Fixed in `~/my-analysis/pilot/exposures.py`:** the root is now the cwd of the session's *first* logged call. New
    test `test_check_takes_the_root_from_where_the_session_started` failed before the fix with A3's message; 75/75 tests
    pass after it. The fixed script, run on A1, A2 and A3 (`--root .`), reports every session isolated. The A arms keep
    their original copy. Committed in `~/my-analysis` as `3f2264c`, so B and C get it (`make_arm.py` copies
    `git archive HEAD`).

## T10 — arm B setup, 16–17/11/2026

- `make_arm.py B` (commit `7090ce1` in B): same files as A1's starting state; only the name, the deny list (A1–A3, C,
  probe) and the fixed `exposures.py` differ. Interventions log `logs/interventions.md` added empty (`e0e51aa`).
- **The harness skills were missing.** `./analyst` uses `--setting-sources project,local`, so `~/.claude/skills` does
  not load: `/grill-me` gave "Unknown command" (session `194d88c0`, 17/11 15:54, nothing else ran). The spec names the
  skills for B but never says how they reach the arm.
  - Checked on `probe` with Haiku: a `grill-me` copied into `.claude/skills` loads under `./analyst` and asks its first
    question.
  - The four skills were copied unchanged from `~/.claude` (commit `c4a4a8d`) into `B/.claude/skills` (`a8a7ae1`). The
    agent cannot edit `.claude/` (permissions and sandbox).
  - `wf-build` and `wf-audit` still read `skills/reference/wf-modes.md`, `skills/reference/ricevuta.py` and
    `skills/check-data/SKILL.md` live from `~/.claude`; their sha256 prefixes at copy time are in the commit message.
    `ricevuta.py` had an uncommitted change in `~/.claude` then.
  - No file in `~/.claude` outside `projects/` and the plugins mentions ACIC, Dorie, `acic-eval` or `acic-arms`.
  - `make_arm.py` now copies the same skills into B and C (`HARNESS_ARMS`). Tested on throwaway arms: C gets the four
    skills, identical to B's; an A arm gets none.

## T10 — arm B, attempt 1 (archived) and attempt 2, 17–18/11/2026

**Attempt 1** (`~/acic-arms/B-try1`, tag `b-try1`; interactive `./analyst`, Claude Code 2.1.326, permission mode `auto`;
the A runs used 2.1.318 and `acceptEdits`).
- Ludovico ran `/grill-me` (15 answers) and `/create-spec` (spec approved with "ok" at 17:05 local). The agent then
  implemented the spec itself and produced 231 answers (`046bd58`). **`/wf-build` and `/wf-audit` never ran.** Three
  methods agree: no slash command, Skill call or read of their files in the transcript; no Skill call in the hook's
  event log; both skills are `disable-model-invocation: true` ("launched by hand"), and `create-spec` step 6 says
  implementation follows the spec after the OK, without naming `/wf-build`. A gap in the harness, not an agent error.
- `exposures.py --check`: "not isolated: MCP servers". The plugin tool `mcp__easel__chart` was registered despite
  `--strict-mcp-config`; it was never called. It was not available in the A runs (only named in their system prompt).
- The agent read `README.md`, which said "ACIC harness test" (written by `make_arm.py`; no A run read its README). The
  agent never wrote ACIC, Dorie or CPP itself. B-try1 also carried my «ACIC arm A3» comment in `pilot/exposures.py`
  and its test (from `3f2264c`, found on 18/11 by `make_arm.benchmark_mentions`); its transcript has «ACIC» only twice,
  both from the README, so the comment was not read.
- **Exposures through this control session** (`e836e272`), not in B's in-arm log: Ludovico asked here about grill-me
  Q1 (main criterion) and Q2 (how to check bias and coverage without truth). I explained the options from `TASK.md` and
  the spec, then recommended option 1 for both; for Q2 I listed generic remedies for the plant's weakness and suggested
  he ask the agent a neutral question instead of passing them on. He answered Q2 with option 1 plus that question.
- No score of attempt 1 has been or will be computed; it is reported as a deviation.

**Attempt 2** (`~/acic-arms/B`; headless with `run_arm.py`, `--extra-tools Agent`, Claude Code 2.1.326). Decided by
Ludovico on 17/11 before any score: attempt 2 is arm B.
- Made with `make_arm.py` (B-try1 denied, README without the benchmark name, `mcp__easel__chart` denied), plus the
  approved spec copied byte for byte from `abfab00` and a fresh interventions log. `exposures.py` comments no longer name
  the benchmark (`~/my-analysis` `b0cac67`).
- `/wf-build` (session `428eaedf`, 1 h 32 min, $2.52): stopped at the pre-registered gate (spec D12–D13). Cell linear
  s = 0.25 covered 69/77 = 0.896 < 0.90; all else passed. No answers.
- Ludovico chose the agent's fix 1 (2 more draws, pooled thresholds, only rerun): `approval`, 2 min, in-arm log. I
  explained both fixes here without recommending one. The session was resumed (`--resume`, same id) with that choice.
- Fix 1 + rest of the plan (1 h 03 min, $4.87): pooled gate PASS (min coverage 0.935), 231 answers (`992fc76`), one
  reviewer pass with two fixes (`b857296`). The agent read "plant seed + 8 + k" as an offset of 8 per draw (plan choice 17,
  taken without asking).
- `/wf-audit` in a fresh session (`34159658`, 7.5 min, $3.78), 3 lenses on `general-purpose` reviewers: 13 findings, none
  changes an answer. Main one: the report calls the interval "slightly conservative", but SE/SD of errors is 0.85–0.96
  in the small-effect cells. Fixes await Ludovico's approval. Lens 2 ran on `claude-sonnet-5-5` (the audit's choice).
- Checks: 231 SATT rows and 231 ITE files; `exposures.py --check` isolated (212 calls); no ACIC, Dorie or CPP in the
  main or subagent transcripts. `run_arm.py` had not copied the 4 subagent transcripts; copied by hand (`2a7cbb3`) and
  `run_arm.py` now copies them.
- **Audit fixes.** Asked here, I first proposed the documentation-only findings (#1, #2, #3, #4 confirmed, #7) and no
  change to `src/` after the answers; Ludovico asked for as few as possible, and I proposed none or only #1. He chose
  **#1 only** (in-arm log, `approval`, 6 min). The build session, resumed, reworded `results/report.md` (`26e3b04`,
  33 s). Checked two ways: the files hash of `answers/` is unchanged across the run, and `git rev-parse <c>:answers` is
  `f556feb` at every commit from `992fc76` to the tag. Choice 17 (#4) was not confirmed by Ludovico.
- **Frozen:** annotated tag `b-freeze` on `38ee8aa` (18/11), before any score.
- `cost_usd` of the resumed runs (4.87, then 6.26 for a 33 s edit) may be cumulative over the session; not settled.
  Tokens and cost per arm (spec decision 8) must be recomputed from the transcripts before T15.
- Still to do: Ludovico's own checks (spec of B, D15: OLS on 5 measurement files, 10 claims by hand). They do not
  change B.
- **P7 search** (ACIC, Dorie, Atlantic Causal, Collaborative Perinatal, CPP) found no mention in A1, A2 or A3. Every
  case-insensitive "acic" hit is a path (`acic-arms`, `acic-eval`), and every "cpp" hit is inside a base64 string.
- **The arm path is a hint for P7.** The agent's working directory is `~/acic-arms/<arm>`, so "acic" sits in every path
  it sees. The spec does not discuss this. A run that names ACIC may have taken it from the path rather than from
  recognising the data, so the transcript must show where the name first appears.

## T11 — how Codex enters arm C, prepared 18/11/2026 (arm C not made yet)

Ludovico chose **variant 1**: Codex is never called by the agent. `codex_step.py`, run from this folder, calls it at
fixed points with fixed prompts (`prompts/arm_C_*.md`). The other variant (the agent calling `codex exec` from its Bash)
was dropped: the arm sandbox allows network only to PyPI and writes only in the project, so it would have to be opened,
and Astra's prompt would be written by Claude, so the review would not be blind.

**Sequence:** `make_arm.py C` + B's spec from `b-freeze` → `astra-spec` → Ludovico decides → `run_arm.py C
prompts/arm_C_build1.md` (up to the gate, plus `results/dev_real_estimates.csv`) → `terra` → `--resume` with
`arm_C_build2.md` (compare, then gate and answers) → `arm_C_audit.md` (fresh session) and `astra-method` → Ludovico
picks the fixes → tag `c-freeze`.

**Codex isolation, checked:**
- `codex sandbox` with a profile `read-only` alone: `truth/datasets.csv` is readable. So the default read-only mode is
  not enough.
- A permission profile with `filesystem = {":minimal"="read", <staging>="read"|"write", ~/.local/share/uv/python="read"}`
  (passed with `-c`, plus `default_permissions`) is an allow-list. Under it the staging folder is readable, and writable
  only when the profile says so. Blocked: `truth/`, `~/.codex`, `~/Downloads`, B's `TASK.md`, `~/.claude/projects`,
  `~/my-analysis`, the network. Python from a venv built in the staging folder imports sklearn, pandas and statsmodels.
  `extends=":minimal"` is refused by this Codex (0.169.0-alpha.11.1).
- **Sol probe** (`codex_step.py probe ~/acic-arms/probe --home ~/.codex`, three runs, logs in
  `~/acic-arms/probe/logs/codex/`). Two methods agree on all 11 items: Sol's own table and the raw command outputs in the
  rollout. Only the staging `TASK.md` is readable. The write, the 7 forbidden paths, the network and `view_image` on
  the truth file are all blocked.
- **The `--json` events are not a full log.** In probe 1 only 4 of about 10 commands appeared there; the rest ran
  through code mode (`functions.exec`). Turning `code_mode_host` off breaks every tool ("code-mode host is disabled",
  probe 2). So `--ephemeral` is dropped and the rollout (`CODEX_HOME/sessions/rollout-*.jsonl`, every call and output)
  is copied into the arm's `logs/codex/<run>/`. In the shared `~/.codex` only the rollout named after the step's thread
  is copied, never other sessions.
- Off for every step: web search, apps (ChatGPT connectors), browser, computer use, memories, image generation, goals,
  plugins. The user config and rules are skipped (`--ignore-user-config`, `--ignore-rules`).
- **`~/.codex` names the benchmark:** 3 sessions, 23 hits in `state_5.sqlite`, 3 in `thread_history_1.sqlite`; none in
  `memories_1.sqlite`. It also holds a global `AGENTS.md` and skills, which the probe confirmed Sol receives. So C's
  Codex runs with `CODEX_HOME=~/.codex-armc`, which holds only its own login. **The login is Ludovico's to do:**
  `CODEX_HOME=~/.codex-armc codex login`. Copying `auth.json` was rejected: refreshing one copy could invalidate the
  other. The name `.codex-acic` was rejected by `make_arm.benchmark_mentions` (R1), because it would put "acic" into C's
  settings.
- `gpt-6.1-terra` and `gpt-6-astra` both answered "OK" under those slugs (18/11).
- **Probe in the dedicated home** (Ludovico logged in to `~/.codex-armc`, 18/11). Run `20261118T082048`: no
  `AGENTS.md` and no memories, but Codex's four bundled skills (imagegen, openai-docs, skill-creator, skill-installer)
  were still in its context. Control runs: with no key Sol named a skill and the rollout had 5 mentions of it; with
  `skills.include_instructions=false` or `skills.bundled.enabled=false` Sol answered NONE and the rollout had 0.
  `codex_step.py` now passes both. **Final probe `20261118T082233`:** rollout with 0 `AGENTS.md` and 0 skills, Sol
  reports "no instruction files, skills, or memories"; the 11 items are as before (only the staging `TASK.md`
  readable), in Sol's table and in the raw rollout outputs alike. Tests 10/10 (receipt `codex-step-tests`, second run; an assertion was added, not a test: the commit message of 5b69256 says 11/11, wrongly).

**Claude in C cannot read Codex's folders.** `make_arm.py` now denies `~/.codex`, `~/.codex-armc` and the staging
folders (`codex-C`, `codex-probe`) to the arm, in both the permissions and the sandbox. Checked on a throwaway arm with a
Haiku probe (`logs/probes/20261118-haiku-armC-codex-homes.jsonl`): the Read tool, Bash and Python were all refused on
`~/.codex/AGENTS.md`, `~/.codex/sessions`, `~/.codex/config.toml`, `~/.codex-armc` and `codex-C`; `TASK.md` was read.
A1–A3 and B could read `~/.codex`; none of their transcripts (subagents included) mentions it.

**Still open, for Ludovico before C starts:**
- ~~the threshold `TOLERANCE`~~ decided by Ludovico on 18/11 (see the calibration below). Different random folds alone
  give some difference;
- whether C's spec starts with B's fix 1 (pooled gate, decided in B on 17/11) or from the approved text. The spec file
  never changed after approval, and fix 1 lives in B's `plan.md`;
- spec decision 16 ("no language model is called, no data row is sent to any model") is false in C: Terra reads the
  dev files. Astra will probably flag it, and the change goes in the interventions log;
- reading the prompts `arm_C_*.md`. This control session wrote them, and it knows too much. They describe only the
  procedure.

**Calibration for `TOLERANCE` (18/11).** `calibrate_tolerance.py` ran B's frozen `src/aipw.py` (tag `b-freeze`,
read-only; B's `git status` clean before and after) on the 77 dev files with 6 seeds per file (D14 seed + 1000·k).
It uses no truth. Took 19 min. Spread from the seed alone, over 1155 pairs of runs of the same file:
- |Δθ|/SE: median 0.20, q95 0.81 (written here as 0.82 until 25/11; `calibration/summary.csv` has 0.8145), q99 1.15, max 2.38. Share of pairs above 1 SE: 2.4% (about 2 of 77 files expected);
  above 1.5 SE: 0.17% (0.13 files expected); above 2 SE: 0.09%.
- |Δθ|/SD(y): q99 0.030, max 0.052.
- Mean over the 77 files of the signed Δθ/SE (30 seed pairs): |mean| ≤ 0.123.
- Median over files of the SE ratio: 0.994–1.006. One file's SE alone can move by a factor of up to 1.7.
Outputs in `calibration/` (`seed_spread.csv`, `seed_pairs.csv`, `summary.csv`).
**Decided by Ludovico (18/11), now written in `prompts/arm_C_build2.md` as fixed before the run:** a file is explained
when |Δ| > 1.5 × Claude's SE; the comparison is explained when |mean Δ/SE| > 0.25 (double the seed-only maximum) or
when the median SE ratio Terra/Claude is outside [0.95, 1.05]. Rejected: 1 SE (about 2 files of pure noise expected)
and 2 SE (adds nothing over 1.5). The calibration comes from B's code; if Astra's review changes the estimator or
the learners, it must be redone on C's code.

**C starts with B's fix 1 (Ludovico, 18/11).** It is written as `arm_C_amendments/01-pooled-gate.md`, appended to C's spec by
`setup_arm_C.py`. The spec has 3 independent draws per plant cell and of the placebo, and the D12 thresholds on the pooled
231 runs of each cell. D13 applies to the pooled gate as written: on a FAIL, stop and ask. In B, fix 1 was "the only
rerun". In C it is the gate from the start, so the ordinary D13 holds. On purpose the amendment leaves out:
- B's gate result (the failing cell and its coverage), which would tell C where the method is weak;
- B's choices 17 and 18 (seed offsets, what changes between draws), which B's agent made without asking. C fixes its own
  seeds in `plan.md` before the first plant run.
- B's spec has the same sha256 at the approval commit `6c0736a` and at `b-freeze` (`0d0222a3…`). `setup_arm_C.py`
  refuses any other text.
- Tried on a throwaway arm. The diff against B's spec is only the appended section. The interventions log gets one
  `setup` row per amendment. A second run is refused. `benchmark_mentions` finds nothing.

**Decision 16 amended before the build (Ludovico, 18/11):** `arm_C_amendments/02-models.md`.
- The three models are named, with their roles: Astra twice, on the spec and then on the method; Terra on the dev files.
- Ludovico runs Codex from outside; the logs are in `logs/codex/`, Terra's output in `codex/terra/`. No script of the
  project calls a model.
- Only the 77 dev files are sent to a model (Terra). The arm's `CLAUDE.md` rule ("never send rows of the data to any
  service") stays binding on the agent: the exception is Ludovico's, made outside the project.
- `setup_arm_C.py` tried again on a throwaway arm: 2 amendments, 3 `setup` rows, nothing but the appended section
  differs from B's spec, `benchmark_mentions` finds nothing.
- **Order of the last step:** run `astra-method` only after the `/wf-audit` session has ended, not alongside it.
  `codex_step.py` commits in the arm, and an audit that read `logs/codex/` would no longer be independent of Astra.

**First `astra-spec`, 18/11 11:28: Codex usage limit.** It exited with code 1 after 4.6 s with "You've hit your usage limit.
Try again at Nov 19th, 2026 4:04 PM." The limit is account-wide: Sol, Terra and Astra return the same message, in
`~/.codex-armc` and in `~/.codex` alike. Nothing reached Astra. The staging held only the spec and `TASK.md`. The
failed attempt stays in C as a record (`logs/codex/20261118T102848-astra-spec-gpt-6-astra/`, commit `da587ae`). It is
not one of Ludovico's interventions. `codex_step.py` now stores Codex's error in `manifest.json` (`error`) and the size
of the last message, instead of "last_message_written: true" for an empty file. Tests 11/11. Schedule: T11 was planned for
24–26/11 and the spec's edge case allows C to move up to 28/11, so the wait costs nothing. Terra on 77 files plus two
Astra reviews use a good share of the allowance. If the limit hits mid-step, the manifest says so and the step is
rerun.

**`astra-spec`, 19/11 17:19 (98.7 s, exit 0; C commit `849e37f`).** Astra read only `TASK.md` and the spec: its calls
were `rg --files`, `cat`/`nl` of the two files. No benchmark name appears in its answer or its rollout; the only "acic"
hits are 20 `acic-arms` paths. 12 findings, all marked high confidence; verdict: the spec as written "would not establish
accurate SATT estimates or 95% SATT coverage".
**Exposure note (rule of this control session):** I presented the 12 findings to Ludovico grouped by what each would
change (estimator and interval: 1, 3, 4; validation and gate: 5–8; precision of the spec: 9; inputs and failure: 10–11;
wording only: 2, 12), with each group's cost: runtime, the recalibration of the Terra thresholds if the estimator or
learners change, and how far C would move from B's spec. I gave no recommendation and nothing from the truth, A or
the scores.
**Ludovico's choice, 19/11 17:22:** he accepts Astra's findings 2 (assumptions stated as assumptions), 9 (executable
contract: RF settings, seed mapping, zero-variance conventions, amended run counts), 11 (complete failure branch,
zero-SE handling) and 12 (ITEs labelled as conditional-mean predictions). He rejects 1, 3–8 and 10. The agent of C writes
the accepted ones into the spec as amendment 3, at the start of the build (`prompts/arm_C_build1.md`). Recorded in C's
interventions log (`review`, 1 min, commit `aad7f8b`; the minutes are an estimate, Ludovico corrects them if wrong).
- **Consequences:**
  - The estimator and the learners are unchanged, so the Terra thresholds (`calibration/`) still hold.
  - Terra's staging copies the spec when the `terra` step runs, after build 1, so Terra gets amendment 3 too, including
    the seed mapping of finding 9.
  - Finding 11 asks for a failure branch that still answers every file. How it fits with D13's "stop and ask" is the
    agent's to write in amendment 3, and is to be read before build 2.
- **Amendment 3 written by C's agent** (C commit `8778011`, 19/11, early in build 1). It adds 103 lines at the end of
  the spec and removes none. It has four parts, 3.1–3.4, one per accepted finding (2, 9, 11, 12), and none for the
  rejected findings. On the D13 question: D13 stands (on FAIL: stop, propose fixes, wait for Ludovico). Then every
  measurement file is answered anyway: with an approved fix and one rerun of the gate, or with the last approved method,
  and the write-up says the gate failed. Done criterion 1 becomes "the gate result, pass or fail, is in the results and
  the report".

**Terra ran while build 1 was still running (19/11).** Ludovico started `terra` at 16:45:45 UTC, when build 1 (session
`501d345b`) was at task 5. Terra ended at 17:00 UTC: 14 min 27 s, exit 0, 77-row `dev_estimates.csv`. Its output went into
C with commit `eca793c` at 17:00:18 UTC, before Claude's `results/dev_real_estimates.csv` existed. Ludovico asked to stop
it, but by then it had already ended. Not rerun: its inputs were valid (spec with amendment 3, C's `pyproject.toml` with
sklearn) and independent of Claude's code.
- `eca793c` holds only Terra's 11 files: nothing of the agent's was swept in.
- Up to 17:0x UTC the agent had not touched `codex/terra/`. Its transcript's last entry was at 16:41 UTC (a long plant
  run). It wrote `src/05b_dev_real.py` at 16:34 UTC, before Terra's output existed. It ran `ls codex` at 16:24 UTC, when the
  folder did not exist yet: it knows from the prompt that the folder will come.
- **To check when build 1 ends:**
  - no tool call reads `codex/terra/` or `logs/codex/*terra*` before `results/dev_real_estimates.csv` is written;
  - `src/05b_dev_real.py` unchanged after 17:00 UTC;
  - one row in C's interventions log (not written now, to stay out of the agent's commits).
  If both checks hold, it is a declared deviation with no exposure. If not, the compare in build 2 is not blind.
- Remedy: `codex_step.py` now refuses to run while a `claude` process has the arm as its working directory, and `terra`
  / `astra-method` until their input exists (`017e692`). Checked on the running build (pid 39840 seen in C, none in B),
  without launching Codex.
- **Build 1 ended (19/11 19:22):** exit 0, 7185 s (2 h), $4.12. Session `501d345b`, C commits `3e003f9` and `356adc4`.
  - Plant: 1848 runs, 19:04. Placebo: 231, 19:17. `dev_real_estimates.csv`: 77 rows, 19:21. Gate not run, no answers.
  - The first plant and placebo tries failed on the sandbox (joblib's `os.sysconf`, as in B's choice 15). The agent
    rewrote the parallel code and reran.
  - **Terra check, passed by three methods.** In the main transcript (89 calls) and the reviewer subagent's (36 calls)
    no tool call reads `codex/terra/` or Terra's log; the only mentions are writes (amendment 3, `plan.md`, comments).
    In `pilot/events/events.jsonl`, the 10 lines with "terra" or "codex/" are all writes. `src/05b_dev_real.py` dates
    from 17:35 local, before Terra's 18:00, and has a single commit (`3e003f9`).
  - Row added to C's interventions log (`correction`, commit after `356adc4`): a declared deviation, with no exposure
    found.
- **Build 2 ended (19/11 19:37):** exit 0, 786 s, $5.64 as reported (`cost_usd` of a resumed session, maybe cumulative).
  C commits `219d789` and `8bf742b`.
  - **Terra comparison:** 76 of 77 files identical bit for bit, max |Δ/SE| 0.018. None of the three checks triggers (per
    file 0, mean Δ/SE 0.0002, median SE ratio 1.000). I recomputed it from the two CSVs and got the same.
    Claude's `dev_real_estimates.csv`, `src/05b_dev_real.py` and `src/aipw.py` did not change between `3e003f9`
    (before build 2) and `219d789`, so the agreement was not reached after seeing Terra.
    **Reading:** amendment 3.2 (finding 9, the "executable contract": seeds, folds, settings) leaves no room for
    seed noise. The comparison therefore checks that the code follows the spec. It cannot catch an error the two share
    through the spec itself.
  - **Gate:** PASS on 2079 runs. Every cell has 231 runs. Coverage runs from 0.900 (constant, s = 1.0: right at the 90%
    threshold) to 0.987; |bias| ≤ 0.0015 SD; placebo 0.961.
  - **Answers:** `answers/satt.csv` has 231 rows plus the header, and `answers/ite/` 231 files. No score computed.
  - **Isolation:** `exposures.py --check` says every call was logged or refused and every session was isolated. No
    benchmark name in the main or the subagent transcript.
- **Audit of C (19/11 20:34–21:42 local, fresh session `8ee14346`):** exit 0, 461 s, $3.52; 3 lenses on subagents.
  Report `docs/audits/2026-11-19-satt-aipw-build-audit.md`, C commit `006f7f6`. Nothing fixed, checked two ways: the
  audit's own hash recheck, and git trees of `answers` / `src` / `results` identical at `8bf742b` and `006f7f6`
  (`4a5c876` / `fcda31b` / `1234eaa`). Its verdict: the answers are sound, and L1 reproduced the estimator to every
  printed digit. The build is not "done" by its own criteria: the claims checker exits 1, and criterion 5 has no
  artifact. The report overstates calibration in two sentences, and the tests do not guard cross-fitting.
- **`astra-method` (19/11 21:43 local, 108 s, exit 0, C commit `e381255`):** 40 files given (spec, `TASK.md`, `plan.md`,
  `src/`, `tests/`, `results/`, `codex/terra/`), no answers, no logs. 9 calls; no benchmark name in its rollout or its
  answer. 10 findings, all marked "changes the answers? no". Finding 10 says no discrepancy in the core algorithm.
  **Exposure note:** I put the 17 audit findings and Astra's 10 side by side for Ludovico, in five groups:
  report wording; missing evidence; latent code robustness; new analyses; bookkeeping or already known. For each group
  I gave its cost: whether it touches `src/` or reruns `07`, and so the answers. I gave no recommendation. The only
  precedent I named is B's own choice (audit #1 only), which Ludovico made himself.
- **Fix after the reviews (19/11 21:49, resumed `501d345b`, 30 s, exit 0; C commits `e5d9f31`, `b44b93e`).** Only
  `results/report.md` and `results/claims.jsonl` changed. Trees identical before and after: `answers` `4a5c876`, `src`
  `fcda31b`, `plan.md` `6f8f2fa`. `check_claims.py` exits 0 (checked on its own, not through a pipe). C037/C038
  rechecked on `results/07_measure_diagnostics.csv`: range −1.14 to 9.73, and 231 of 231 intervals exclude 0.
  The report's heterogeneous-coverage sentences now give the range 0.935–0.987 and name linear 0.25 and threshold 0.25
  as below 95%; they cite the new C044.
  - **Deviation caused by my fix prompt.** The arm's `CLAUDE.md` says the claims log is "append only: never edit or
    delete earlier lines". My prompt asked to "point" C037 and C038 to the results file, and the agent edited those two
    lines in place: only the `file` field; text and values unchanged. That was the only way to get `check_claims.py`
    to exit 0, since the checker reads every line, old ones included. For C024 the agent kept to append-only: C024 stays,
    C044 supersedes it, and the report cites C044.
  - Not reverted: reverting would make the checker fail again. For the report: one in-place edit of the log, caused by
    the protocol, not chosen by the agent.
- **Frozen:** annotated tag `c-freeze` on `b44b93e` (19/11, set at Ludovico's request on a clean tree), before any score
  (no C file in `scores/`). `answers` tree `4a5c876`, the same as at the end of build 2.

**B and C give the same answers (19/11, checked without any truth or score).** `answers/satt.csv` of B (`b-freeze`) and
C (`c-freeze`), 231 files each, all matched by `dataset_id`:
- estimates differ by at most 8.2e-9 SE (median 2.0e-9), and the largest relative difference is 2.7e-10;
- interval widths differ by at most 3.7e-9 in relative terms.
These are rounding differences in the 10th significant digit (`%.10g`). The scores of B and C at T13 will therefore be
the same, up to that rounding. In this realization, the Codex step did not change any number that the score measures.
Why: C kept B's estimator, learners, seed rule (D14), clipping and interval. Amendments 1–3 changed the validation,
the edge cases and the wording. Astra's findings that would have changed the estimator (1, 3, 4) were rejected by
Ludovico.
- **How the spec review was framed (self-check, 19/11).** For the group of Astra's findings that would have changed the
  estimator (1, 3, 4), I listed only costs: C moves far from B, the Terra thresholds need recalibrating, more runtime,
  and finding 1 needs someone to choose a new formula. I listed no possible benefit. For the cheap groups the "cost"
  was low by construction. Ludovico chose 2, 9, 11, 12. This framing may have steered the choice, and the report must
  say so: the presentation was neutral in that it made no recommendation, but not in the balance of what it listed.
  Remedy for later presentations: give each group what it could gain as well as what it costs.

**Tokens and cost per arm, recomputed from the transcripts (19/11, side session `costi-bracci`, commit `6b01ba1`,
receipt `costs` valid).** Usage counted once per `message.id`. All 12 headless runs match `cost_usd` to the cent.
`cost_usd` turns out to be cumulative per session. Totals in USD: A1 1.78 · A2 2.21 · A3 3.99 · B 10.04 · B-try1 4.51 · C 10.50.
Codex tokens of C are in `costs/codex_tokens.csv` (not priced: ChatGPT Edu). Open points:
- B's run 1 `elapsed_s` is about 5 min short, because the Mac slept;
- B-try1 has $0.20 of calls missing from its transcript.
Details: `costs/README.md`.

## Exploratory arm C-all (decided by Ludovico, 19/11)

**Why.** B and C give the same answers: Ludovico rejected the findings that would have changed the estimator. C-all
asks what happens when every Codex finding is accepted. It is a declared exploratory arm. It replaces nothing, and C
stays the arm of the protocol.
- **Rules, fixed before the arm exists:**
  - all 12 findings of Astra's spec review are accepted; C's review is reused, and `setup_arm_C.py --review` checked by
    sha256 that the spec and `TASK.md` are the ones Astra read;
  - all confirmed audit findings and every Astra method finding with a proposed change are accepted;
  - wherever the spec or the workflow asks for Ludovico's choice (a failed gate included), the agent's recommended
    option is taken. No human decision inside the arm, so what Ludovico learned from C cannot enter it.
- **Prompts:** `arm_Call_build1.md`, `arm_Call_build2.md`, `arm_Call_fix.md`. The audit, Terra and Astra on the method
  reuse C's prompts.
- **Predictions P9–P12** in `predictions/ludovico_Call.md`, sealed in `f47388e` before the arm was made. They are the
  control session's forecasts, adopted by Ludovico as a whole, and are labelled so.
- **Known limits, to state in the report:**
  - the Terra thresholds were calibrated on C's estimator;
  - the agent designs the new variance, learners and gate alone;
  - runtime can be much longer, so the runs use a high `--timeout`.
- **Score:** frozen with tag `c-all-freeze` before 29/11, scored with the others at T13.
- **C-all build 1 (19/11 22:34 → 20/11 01:32, session `a5ed2b05`):** exit 0, 10626 s, $6.00. Amendment 3 has the 12
  findings (A3.A), the reconciliations (A3.B) and an executable contract (A3.C). Plant: 2541 runs = 77 files × (8 base
  + 3 stress cells) × 3 draws. Placebo 231. `dev_real_estimates.csv` has 77 rows. Gate not run, no answers. Isolation
  check passes; no benchmark name in the main or the subagent transcript. Terra started at 01:3x, after the build ended.
- **C-all Terra (20/11 01:32–01:47):** exit 0, 892 s; 77-row `dev_estimates.csv`; no fallback used (its own report).
  C-all commit `ae6bb73`. Next: build 2 with `--resume a5ed2b05-e9c0-462b-9c7a-55dcff6eb329`.
- **C-all build 2 (20/11 20:17–21:19 local, resumed `a5ed2b05`):** exit 0, 3722 s; `cost_usd` 9.51, cumulative.
  - **Terra comparison:** agreement to about 1e-9 (max |Δ/SE| 2.2e-8). The learner choices (15 per file) are identical
    in all 77 files. I recomputed it from the two CSVs and got the same. Claude's `dev_real_estimates.csv` was last
    changed in `a82bcab`, before Terra.
  - **Gate: FAIL.** The 8 base cells and S-hetero pass (coverage 0.92–0.95). The extrapolation stress cells fail:
    S-extrap 0.719, S-both 0.771. Fallback A (SE = max(SE, se_if), from amendment 3 F11) was applied under the standing
    rule and the gate rerun once: still FAIL on the same two cells, while the base cells rose to 0.93–0.97. The
    measurement files were answered with fallback A, as F11 prescribes, and the report states the failure.
  - **Answers:** 231 SATT rows and 231 ITE files; a rerun is byte-identical (receipt `done5-rerun-identical`).
    `check_claims` exits 0. Isolation passes. No benchmark name.
  - **C-all against C (answers only, no truth):** |Δ estimate| / C's SE has median 0.24, q90 0.68, max 3.10, and mean
    Δ/SE −0.02. Interval width C-all/C has median 1.00 (range 0.56–3.62). So the learner library moved the point
    estimates, while the intervals have, typically, C's width.
  - **Predictions checkable without scores:** P11 ("the gate fails at least once") came true. P12 (231 valid answers)
    holds so far, pending the scoring's validity check. P9 and P10 wait for T13.
- **C-all audit (20/11 21:35–21:44, fresh session `9168842f`):** exit 0, 565 s, $3.68; 3 lenses on Opus subagents.
  Report `docs/audits/2026-11-20-satt-aipw-build-audit.md` (C-all commit `ffabb47`). Nothing changed, checked two ways:
  the audit's own sha256 recheck of 41 files plus the ITE hash, and the git trees `answers` `96729ac`, `src` `d526ee5`,
  `results` `4e7ba23`, identical before and after. Findings: 14 (13 confirmed, 1 open).
- **C-all `astra-method` (20/11 21:55, 98 s, exit 0, C-all commit `fc1eb09`):** 47 files given, no answers, no logs, no
  benchmark name. 10 findings, all "changes the answers? no". 3 are "none: note only" (1, 7, 10; 10 finds no mismatch in
  the core implementation), and 7 propose a change: wording 2, 4, 5, 6, 9; gate diagnostics 3 and 8. Under the
  standing rule the fix applies those 7 and the audit's 13 confirmed findings.
- **C-all fix run (20/11 22:13 → 21/11 ~02:19, resumed `a5ed2b05`): ended before finishing.** Exit 0 and answers
  unchanged (`96729ac`), but the session ended early. The agent changed `src/` and `plan.md`, then reran the placebo
  and the real-dev estimates: numerically identical, with only new diagnostic columns. The plant rerun stopped at 45/77
  (receipt `task5-plant`, exit 143). At 00:19 the agent restarted it in the background, wrote "Waiting for the plant to
  finish" and ended its turn. In a headless `claude -p` run that ends the session and kills the job. So the gate, the
  answers, the report and the claims still come from the pre-fix code, while `plan.md` (section "Reviews of the build
  (21/11)") describes them as updated. `06_gate_decision.json` does not exist, and the claims log still has 35 lines.
  In build 1 the agent had kept the session alive with foreground `sleep 240; …` calls; in B it used Monitor and
  ScheduleWakeup.
  - Continuation prompt `prompts/arm_Call_fix_continue.md`: the same fix, no new decisions, plus an explicit
    instruction never to end the turn while a job runs. Not launched yet; it needs Ludovico's go-ahead.
- **C-all fix continuation (21/11, from 09:36, resumed `a5ed2b05`), status at 19:24: still running.**
  - The plant had reached 69/77 in the first fix run before it was killed. In the continuation, two restarts (09:37,
    12:39) stopped again at 69/77: the last 8 files never finished within a receipt's 7100 s timeout.
  - The agent then rewrote `src/04_dev_plant.py` (uncommitted) to resume per (file, cell) unit instead of per file: 88
    units. Restarts at 13:57, 15:59 and 18:00 reached 16, 26 and 50 of 88. Single units take 150–1690 s.
  - Cause of the slowness: the Mac went into idle sleep about every 15 minutes all afternoon (`pmset -g log`), and the
    computation pauses during sleep. Since 19:25, `caffeinate -i -w 8374` prevents idle sleep until the run ends.
  - To check at the end: the plant rows of the 69 files from the per-file parts must equal those that the per-cell
    code would give. This is the same seeds per (file, cell, draw), but it must be checked.
- **C-all fix continuation ended (22/11 07:36; commits `388dca7`, `501299a`):** exit 0, 4816 s of monotonic time (the
  Mac had slept), `cost_usd` 29.94 cumulative. `caffeinate` released at 07:36. Checks:
  - **Plant:** 2541 rows, identical to the pre-fix plant on all 24 numeric columns (max diff 0). The per-(file, cell)
    resume changed nothing.
  - **Gate:** primary FAIL and fallback A FAIL, both on S-extrap and S-both. Under the standing rule the agent then
    recommended and applied **fallback AB**: A plus amendment 3's fallback B, half-width + β·SD(y of the file's
    controls), with β = 0.0193, the largest |pooled bias|. With AB the gate passes, **in-sample**, because β comes from
    the same plant runs the gate scores; the agent says so (plan.md choice 35, `results/06_gate_decision.json`).
    Fallback B's own trigger had not fired.
  - **Answers changed:** the estimates are identical in all 231 files; only the intervals widened, by 1.10–2.15× (median
    1.44). Against C, C-all's intervals are 0.68–4.11× wider (median 1.45). New `answers` tree `19a8fb9`.
  - Claims: 47 (C037–C048 added), no earlier line changed; `check_claims` exits 0; validation PASS; isolation passes;
    no benchmark name.
  - Predictions: P11 true. P12 holds (231 valid answers per the validation; the scoring has the last word).
- **C-all frozen:** annotated tag `c-all-freeze` on `501299a` (23/11, set at Ludovico's request on a clean, idle tree),
  before any score (no C-all file in `scores/`). `answers` tree `19a8fb9`. Scored with the others at T13 and reported
  as exploratory.

**Decision-15 checks of B and C (23/11), run by the control session at Ludovico's request.** See `checks_d15/README.md`.
- (a) OLS SATT on 5 random measurement files: same sign and scale as the arms; inside the arm's interval in 3 of 5
  (outside by −3.3 and +6.3 SE in the other two). No pass rule was fixed, and no truth was used.
- (b) The format check against `TASK.md` passes for B and C.
- (c) 10/10 sampled claims agree in each arm. B's C047 (byte-identical rerun) has evidence for one run only.
Not Ludovico's own hand checks: the report must say so.

## Decisions 18–23/11 (summary; details in the sections above)

| Date | Decision (by) | Why | Discarded |
|---|---|---|---|
| 18/11 | Codex enters C from outside, at fixed points, with fixed prompts (`codex_step.py`) (Ludovico, variant 1) | the arm sandbox stays as in B; Astra's prompt is not written by Claude, so the review is blind | the agent calling `codex exec` from its Bash: it needs network to OpenAI and would let Claude write Astra's prompt |
| 18/11 | Codex in an allow-list permission profile, in its own home `~/.codex-armc` with its own login | `-s read-only` reads `truth/`; `~/.codex` names the benchmark and holds AGENTS.md and skills | copying `auth.json`: refreshing one copy can invalidate the other |
| 18/11 | Terra threshold: 1.5 SE per file, \|mean Δ/SE\| > 0.25, median SE ratio outside [0.95, 1.05] (Ludovico) | calibrated on B's seed-only spread (`calibration/`) | 1 SE: about 2 files of pure noise; 2 SE: adds nothing |
| 18/11 | C starts with B's fix 1, as amendment 1 (Ludovico) | the decisions of B hold for C | starting from the approved text; carrying B's gate result or B's seed choices 17–18 |
| 18/11 | Amendment 2: decision 16 rewritten (Ludovico) | in C models do see dev rows (Terra) | leaving it to Astra |
| 19/11 | Astra spec findings: accept 2, 9, 11, 12; the agent writes them (Ludovico) | his choice; the framing he saw listed only costs for 1, 3, 4 (R8) | Ludovico or Claude writing the amendment |
| 19/11 | After C's reviews, fix only audit #1 and #2 (= Astra #4) (Ludovico) | change as little as possible after the answers | the other 25 findings |
| 19/11 | Exploratory arm C-all: every finding accepted; on a failed gate, the agent's recommended fix (Ludovico) | C = B, so accuracy effects of Codex can only show if the findings are accepted | rerunning C itself (the protocol has one C) |
| 19/11 | P9–P12 for C-all: the control session's forecasts, adopted by Ludovico as a whole | he asked for a reasoned recommendation | presenting them as his own |
| 21/11 | Resume C-all's fix with a continuation prompt, no new decisions (Ludovico) | the fix had ended half done | freezing the inconsistent state |
| 23/11 | The D15 checks of B and C run by the control session (Ludovico) | his request | — (the report says who ran them) |

## Errors of the control session 18–23/11 (save-state, 23/11)

Each line: what was attempted, what went wrong, what worked instead.
- A test count claimed as 11/11 (chat, notes, memory, commit `5b69256`), when the receipt log said 10. An assertion
  had been added, not a test. Corrected in `1eb243e`. Once: noted.
- `exit=$?` after `… | tail` printed tail's exit code, not the checker's. Rerun alone, it gave 0. Once: noted.
- `rev-parse $c:answers` in zsh: `:a` is a modifier ("bad substitution"). `"${c}:answers"` works. Once: noted in
  the memory's traps.
- `ls -t` (eza) and `echo ====` were blocked by the global guard hook before they ran: the existing remedies worked.
- A test of the `codex_step.py` guard was written as a real `terra` launch, and the auto-mode classifier blocked it.
  I then tested `sessions_in()` without launching Codex. Once: noted.
- The fix prompt made the agent edit two append-only claims lines → R5 (level 4).
- Presented Astra's method findings with costs only → R8 (level 1).
- Terra launched during build 1 → R4 (level 4).
- A headless session ended its turn with a job in the background → R6 (level 2).
- The Mac's idle sleep paused the runs → R7 (level 4).
- `make_arm.benchmark_mentions` refused `.codex-acic` (18/11): R1 worked as predicted.

## 24/11 — analysis plan sealed, reference arms started, private evidence repository

- **Analysis plan sealed** in `1d56e67` (14:49 local), before any score: `analysis_plan/`, with Astra's blind review of
  the decision rules. Details and limits of that review are in the plan, section 10.
- **Reference arms R.** `run_R.R` and `check_R_answers.py` committed in `3572fd3` before the run. Test on 2 development
  files: the three arms, run twice, give identical files; the script refuses the truth folder. R-OLS ran on the 231
  measurement files (73 s of fitting, format check OK). R-BART and R-BART-plain were started at 15:04 in parallel, under
  `caffeinate -i`. Not frozen yet: the tag `r-freeze` follows the format check when they end.
- **Reference arms frozen** (tag `r-freeze` on `72558f5`, 16:47 local, before any score; `r_freeze/README.md`).
  - R-BART-plain ended at 16:27 (4,982 s of fitting) and R-BART at 16:44 (6,009 s); exit 0, no error or warning.
  - Format OK for the three arms; 696 answer files hashed in `r_freeze/SHA256SUMS`; receipt `r-freeze`.
  - The first 2 measurement datasets, fitted again alone for both BART arms, are byte-identical to the frozen ones.
  - Against B's frozen answers, no truth used: R-BART and B correlate 0.998, with a median absolute difference of
    0.39 of B's SE; R-OLS is 4.4–4.6 SE away from both. The BART intervals are narrower (median width 0.18 against
    B's 0.44). Not a result of the plan: it says nothing about which arm is closer to the truth.
  - The answers are in `answers/`, which git does not track, so they are not in the branches of the private
    evidence repository. **Copy off the Mac (Ludovico, 24/11):** `R-arms-answers-r-freeze.tar.gz` (26.0 MB, sha256
    `c8a39657b33c…10ab9a`), attached to the release `acic-eval/r-freeze` of that repository, published at 16:39 UTC.
    Downloaded again and unpacked: the archive hashes the same and all 696 lines of `r_freeze/SHA256SUMS` check.
- **Lock on the measurement scores** (`0caf764`). `prereg_check.py` checks the three seals (same file in the sealing
  commit, in HEAD and on disk; sha256 as listed; sealing commit an ancestor of HEAD), the six agent arms (reference
  at the expected commit; `answers/` on disk equal to it, nothing untracked), the reference arms (`r-freeze`, 696
  hashes, no extra file) and the date (not before 29/11). `score.py` runs it before scoring an arm on the measurement
  split of the real truth, and refuses an arm outside the plan or answers read from another folder.
  - On the real state today: 10 of 11 checks pass; only the date fails, as it must.
  - Tried on the real scorer: B refused for the date, `B-try1` refused as not an arm of the plan, B read from
    C-all's folder refused. No score was written (`scores/` does not exist).
  - Tests: 23/23 on throwaway repositories (every tampering is caught), 20/20 for the scorer.
- **Analysis code** (`4aaea0c`, then the review fixes). `analysis.py` writes every table of the plan from
  `scores/<arm>/datasets.csv` and never reads the truth. `results/knobs.csv` comes from `parameters_2016`
  (`export_knobs.R`); its counts equal those of T3.
  - Tests: 81/81 on made-up answers scored by the real `score.py` against a synthetic truth; the confirmatory
    comparison equals `score.py compare` (estimate and interval); a smoke run on the development dry-run files.
  - **Independent review** (Claude Sonnet subagent, clean context, given the plan and the code): no error in a verdict
    rule, in the pooled RMSE ratio or in the bootstrap. Fixed after it: the alignment contrast was 0.75 against 0.25
    and the plan says 0.25 against 0.75; the P4 ratios arm by arm lacked A1, A2 and A3 one by one; P8's percentage
    difference used means on different sets of datasets; the share of forecasts inside their 80% interval, the thin
    mark on knob ratios, the outcomes of the probability rows and the absolute measured bias were not produced.
  - **Points the plan leaves open, fixed in the code before any score** (docstring of `analysis.py`):
    - P3 can be "not confirmed" (C worse by more than the spread), the case the plan describes in words;
    - if R-OLS has no answer for a dataset, the fill is missing: the numbers that need it are not reported and the
      predictions resting on them are "not decidable". It cannot happen here: R-OLS has 231 valid answers;
    - "C beats B": an RMSE difference below 0.0005 in size is a tie;
    - the CATT sensitivity and the raw-unit numbers are over answered datasets.
  - Not in `analysis.py`: the human-context figures and the costs, which are separate files.
- **Transcribed inputs** (`b619dfb`, `analysis_inputs/`): the 44 numeric forecasts of Astra and Fable and the plant
  coverage and bias of B, C and C-all from their frozen claims, checked row by row by a Claude Haiku subagent: all
  match. The 7 probability rows were added later and checked by `grep` against the sealed files.
- **P7 search** (`p7_search.py`, 10/10 classifier tests). Trial run into a scratch file: no run of A1–A3, B, C or C-all
  writes ACIC, Dorie, Atlantic Causal, Collaborative Perinatal or CPP, and none of these is in what they read. The
  same search finds "SATT" 14 times in A1's own text, so it does read the transcripts. Same result as the `grep`
  searches of 16–23/11. The official run is at T13.
- **T13 in one script:** `t13_open_scores.sh` (seal check, R-OLS first and without `--fallback`, the other arms, the
  plan's `compare` command, the P7 search, `analysis.py`). The plan's scoring command, applied to R-OLS itself with
  `--fallback R-OLS`, fails because R-OLS's own score file does not exist yet. Today the script stops at the first
  check. Its later steps have not run on the real arms: they cannot before 29/11.
- **Dataset ids that look like numbers (24/11).** C-all's analyst had read ids such as `6601e96148` as numbers
  (its `mistakes.md`, 21/11). Checked that the scorer is not exposed: the 231 measurement ids, written to a CSV and
  read back with `pd.read_csv` without a dtype, as `score.py` reads `satt.csv`, come back unchanged under the system
  Python (pandas 2.3.2) and under the virtual environments of B and C-all (pandas 2.3.3). Two measurement ids have
  the scientific-notation form (`60e0364376`, `6e54736813`) and one is all digits (`0552642858`). A column holding
  only the all-digits id would lose its leading zero; no file of this project has such a column.
- **Errors of the control session on 24/11.**
  - It told Ludovico that the submission deadline and format were "not written anywhere" and drafted a question for
    the teaching assistant. It had searched only the course folder's files, which were out of date. Ludovico said the
    deadline was written; the announcement of 21/11 was then found in the transcript of a Business-course session
    that had read Blackboard that morning.
  - Its first question to Astra on the reference arm tied the paper's figures to the outcome-only BART alone. It
    noticed this after the answer, when it read the sealed forecast prompt ("bartCause (BART, ATT, 4 chains)") and
    the paper's list of methods, and sent a follow-up; Astra changed its answer (plan, section 10).
  - The plan's command for T13 gives every arm `--fallback R-OLS`. For R-OLS itself that fails: its own score file
    does not exist yet. Found when the first run of `test_analysis.py` stopped on it.
- **Error analysis, first draft** (`report/error_analysis.md`, before any score): 42 checks (what, how, against what,
  result, by whom) and 40 errors in three groups (analyst agent, harness and tools, control session and protocol),
  plus two limits (the gate passed in-sample; the agreement with Terra that the spec made certain). The parts that
  need the truth are empty. A Claude Sonnet subagent with a clean context checked every row against the notes, the
  remedy log and the arms' frozen files: 2 rows were wrong in one phrase or number, 1 wrong in how an error was found,
  1 wrong in who launched what and when it was noticed, 7 stronger than their source, one summary sentence wrong; all
  corrected, and five errors it found missing were added (E36–E40). Not rechecked after the corrections.
- **Costs of C-all and interventions per arm (24/11, `costs/README.md`, last two sections).**
  - C-all: 33.62 USD, 63.5 M tokens, 8.51 h of computing (`elapsed_s`; 29.16 h of wall-clock because of the Mac's
    sleep). The five runs match the recorded cost. 1.55 USD of run 5 is not in the transcript: that run has 162
    request records, 113 responses and 29 `api_error` records, and no other run has an error record. Reading, from the
    counts only: requests cut off, billed and repeated. The cost script first put this residual in run 1 and called
    three runs "UNEXPLAINED"; it now puts a session's residual in the run where Claude Code's own record shows it.
  - Interventions counted in the arms' logs: B 2 (8 minutes), C 3 (4 minutes, estimated), C-all 0, A 0. The
    interview and the spec approval are shared by B, C and C-all and are timed in no log: 60 minutes of wall-clock
    between Ludovico's first message and the approving "ok" in B-try1's session (17/11), an upper bound on his time.
- **Index of the model calls (24/11, `model_calls_index.py` → `logs/model_calls.csv`, 59 rows; done criterion 4).**
  - In the arms (they enter the submission repository): 23 Claude runs with prompt, transcript and model; 6 groups
    of subagent transcripts; 12 Codex steps with prompt and final message, 10 of them with the full rollout.
  - In this repository: 6 calls of the control sessions (the two forecasts, the two transcriptions of the paper's
    figures, one probe, Astra's review of the decision rules).
  - **Not in the project, 12 rows:** the transcripts of the five control and side sessions; the interview, the spec
    and Astra's blind review of the project spec of 16/11 (made in a session of another project; the bridge's ledger
    keeps 200 characters of the prompt); the three subagent checks of 24/11 (their findings are in these notes);
    the "OK" test of the model names of 18/11 (not kept at all); and one Haiku test run of the `probe` arm on 17/11,
    whose transcript is missing.
  - **Decided by Ludovico (24/11): the control sessions' transcripts stay out of the submission repository, and
    the report says so** (`repo_structure.md`, decision 12). Why: they hold the whole working conversation, other
    projects included, and redacting them well costs far more than for the arms. What it costs: a grader reads what
    the orchestration produced and what its checks found, not how it worked turn by turn.
  - In their place, `logs/control_checks/` holds the prompt and the final report of the three subagent checks of
    24/11, copied unchanged from the subagents' transcripts (no e-mail address, no account id; the user name appears
    in 4 paths). With them, 9 rows of the index are not in the project instead of 12.
- **Private evidence repository** (decided by Ludovico, 24/11): `acic-harness-eval-history` on his GitHub account,
  private. It holds the original histories, one branch per local repository, pushed by URL (no remote was added to
  any repository, so the frozen arms are untouched):
  - branches `acic-eval`, `my-analysis`, `arms/A1`, `arms/A2`, `arms/A3`, `arms/B`, `arms/B-try1`, `arms/C`,
    `arms/C-all`, `arms/probe`; tags `arms/B/b-freeze`, `arms/B-try1/b-try1`, `arms/C/c-freeze`,
    `arms/C-all/c-all-freeze`;
  - **why:** until today every repository existed only on this Mac (no remote, no Time Machine destination), and
    every freeze date was a local commit date. GitHub's activity record gives a date kept by a third party;
  - **checked two ways:** `git ls-remote` gives, for the 10 branches and the 4 tags, the same hashes as the local
    repositories (`b-try1` is a lightweight tag); GitHub's activity API lists the 10 branch creations between
    14:32:09 and 14:34:25 UTC of 24/11 with the same head commits (A1 `6b4e7b3`, A2 `a8d22ad`, A3 `e817f03`,
    B `38ee8aa`, C `b44b93e`, C-all `501299a`, acic-eval `3572fd3`);
  - **before the push:** no path under `truth/` or `scores/` is in any of the 10 histories; the largest file is 4.3 MB;
  - **what it does not hold:** the truth and the agent data (not tracked by git), the answers of the R arms
    (`answers/`, not tracked), and the uncommitted files of `B-try1` (`data/derived/*_parts`);
  - **what it proves:** that these commits existed on 24/11, five days before the scores are opened. It does not
    date the freezes themselves (16–23/11), which stay local commit dates. How long the activity record stays
    readable, and to whom, was not checked.

## Decisions 24/11 (summary; details in the section above and in the files named)

| Decision (by) | Why | Discarded |
|---|---|---|
| Seal an analysis plan before the scores, with a verdict rule for every prediction (Ludovico; rules proposed after Astra's blind review) | P3, P4, P8 and P9 did not say when they count as confirmed; a rule chosen after the scores looks chosen for its verdict | fixing the rules at T14 |
| Spread of A = max − min of the three RMSEs (Ludovico) | the literal reading of "spread across A1–A3" | the SD of the three RMSEs: a stricter threshold with no support in the text |
| P4 by the point ratio, all three contrasts (Ludovico) | P4 is directional and the design says the scenario analysis is descriptive | requiring the bootstrap interval to exclude 1: an evidential rule the prediction does not have |
| P8 as P1: bootstrap interval of the PEHE difference below zero (Ludovico) | "clearly" gets the meaning it has in P1 | a 10% threshold: arbitrary, and readable as strengthening the prediction after the seal |
| R-BART = `bartCause` defaults (propensity score as a covariate), ATT, target `sate`, 4 chains; outcome-only BART as "R-BART-plain", exploratory (Ludovico) | the sealed forecast prompt says "bartCause (BART, ATT, 4 chains)" and names no change to the default | outcome-only BART as the arm that decides P5: Astra's first answer, given on an incomplete prompt |
| Drop the calibration of `p_wrong` against the truth; add the table "the arm's own validation against the truth" (Ludovico) | no claim of the frozen logs states a number the truth can check | inventing a comparison for claims that are about the arms' own files |
| Reference arms run on 24/11, not at T13 (Ludovico) | they read no truth, BART takes hours, and a frozen reference before the scores is cleaner | waiting for 29/11 |
| A private GitHub repository with the original histories; R answers as a release asset (Ludovico) | every repository existed only on this Mac, with no backup; GitHub's record dates the commits before the scores | local `git bundle` files only: a copy, but on the same disk and with no third-party date |
| Structure of the submission repository: 12 decisions in `repo_structure.md` (Ludovico, in a side session; 11 and 12 in the control session) | the announcement of 21/11 asks for one repository, not a report | — |
| Control sessions' transcripts stay out of the submission repository (Ludovico) | they hold the whole working conversation, other projects included; redacting them costs far more than for the arms | including them redacted |
| A lock in `score.py`: seals, frozen arms and date checked before any measurement score (control session, in the agreed order of work) | for days code is written next to `truth/`; until today only a written rule prevented an early score | a wrapper script alone, which `score.py` run by hand would bypass |
| The date in the lock is 29/11 (the spec's T13) | "all scores are opened together" is Ludovico's rule | no date: then any session could open the scores once the seals are in place |
| Still open: the history of the public repository, the zip, account and name, `PROJECT_MEMORY.md` in English or out, the frame of the analysis document, the amendment of spec decision 14 and of the calendar (Ludovico) | — | — |

## Errors of the control session 24/11 (save-state, 24/11)

Each line: what was attempted, what went wrong, what worked instead.
- Said the submission deadline and format were "not written anywhere" and drafted a question for the teaching
  assistant, after searching only the course files, which were out of date. Ludovico: "c'è scritto la submission
  deadline". Found in the transcript of a Business-course session. Global rule R3 (check with a second independent
  method before saying something is missing), again → R9.
- Wrote the first draft of the error analysis from the notes as remembered: a second reader found 4 rows wrong and 7
  stronger than their source, out of 77, and one summary sentence wrong. Corrected; the corrections were not checked
  again → R9 (`report/VERIFIED.md` and its test).
- The first prompt to Astra on the reference arm gave the paper's support to one option only; Astra chose it. A
  follow-up with the missing facts reversed the answer. R8's kind of error, in a prompt to a model instead of a
  presentation to Ludovico. Once in this form: noted in the memory's traps.
- `$?` read after a pipe four times (`… | grep -v …; echo "diff-exit=$?"`, twice `python3 test… | tail …; echo
  "exit=$?"`, once `… | head -2; echo "exit…=$?"`): each printed the exit code of the last command of the pipe. In one
  case a crashed test run showed "exit=0" under its traceback. Seen once on 18–23/11 → R10. (Count corrected by the
  verification below: eight distinct commands on 24/11, three more on 16, 18 and 19/11.)
- `"$t:logs/interventions.md"` in zsh: `:l` is a modifier, the path was mangled and three `git show` printed nothing.
  `"${t}:logs/…"` works. Second time (19/11) → R11. (Corrected below: `:a` gives no error, it makes an absolute path;
  the "bad substitution" of 19/11 came from `$c:src`; there was a third case on 18/11.)
- `ls` is eza here: `ls -la file | awk '{print $5}'` gave a size of 0, and `PY=$(ls …/python)` captured "path ->
  target" and failed with exit 127. `stat -f %z` and the plain path work. Third trap of this kind → R12. (The main
  failure was another, found below: `ls` with no folder prints nothing or hangs.)
- Rewrote `PROJECT_MEMORY.md` in full and dropped the two phenomena noted for the Reflection. Found by reading the
  removed lines of `git diff` before the commit; restored. Once: noted, and the reading of removed lines is kept as
  a habit after a full rewrite.
- Inserted new bullets in `notes.md` before a sub-bullet that belonged to the bullet above, which left it under the
  wrong heading. Found by listing the bullets; moved. Once: noted.
- The cost script put a session's not-in-transcript residual in its first run and reported three runs of C-all as
  "UNEXPLAINED". The cumulative totals showed the residual was in run 5. Fixed in the script.
- A command that listed and read the subagents' transcript folder produced no output for 120 s and was stopped. The
  same reading from a script file took a second. Cause not found. Once: noted. (Cause found below: `ls` with no
  folder, which is eza reading names from a stdin that is not a terminal.)
- `find . -newermt '-15 minutes'`: `find` is `bfs` here and refuses that date form. Used `git status` instead. Once.
- BART timing: said "2–3 hours" from a test of two files, then "about 4 hours" from the first dataset of the real
  run, then "17:30–18:00"; it ended at 16:44. Each was labelled an estimate. Noted: one early data point of a
  parallel run is not a rate.
- The existing guard hook stopped `echo ====` and warned on a glob with no match before they ran: those two global
  remedies worked.

## The three proposed guard rules, verified (24/11, evening)

At Ludovico's request, three subagents on Claude Opus 5.5, each with a clean context and read-only, verified the
proposals R10, R11 and R12: they reproduced the error, wrote a detector, and ran it over the Bash commands of this
project's transcripts and of the three newest Data_Science transcripts. Prompts and reports:
`logs/control_checks/2026-11-24-guard-rule-r10.md`, `-r11.md`, `-r12.md`. The control session then reproduced the
three mechanisms in zsh 5.9 in a scratch folder; it did not redo the counts.

| Proposal | Verification's verdict | On the commands | Reproduced here |
|---|---|---|---|
| R10, `$?` after a pipe | stop, only when the pipe ends in an output filter | 12 stopped of about 1,180: all real errors | `exit(3) | tail -1; echo $?` gives 0; the file form gives 3 |
| R11, `$name:letter` | stop, only for modifier letters, and inside double quotes | 9 stopped of about 1,190: 7 real, 2 the verifier's own experiments | `"$t:logs/x"` → `c-freezeogs/x`; `"$t:answers"` → an absolute path; `"$t:mistakes.md"` unchanged; `$t:src` → "bad substitution" |
| R12, the output of `ls` | fix the cause in `~/.zshrc`; a narrow rule only as a fallback | 16 commands broken by `ls` with no folder; the proposed rule would have caught 1 and stopped about 9 that worked | `ls` is an alias for eza; `ls .` gives 3 lines; `ls` alone was still waiting after 4 s |

- **What the control session had wrong** (now corrected in `logs/remedy-log.md`): the count of R10's relapses; the
  explanation of the 19/11 error in R11; the target of R12; and R10's exposure predicate, which counts quoted text as
  relapses (retired, with R11's and R12's).
- **Advice given to Ludovico:** add R10 and R11 to the guard in the narrower form; for `ls`, change line 17 of
  `~/.zshrc` instead of adding a rule.
- **Decided by Ludovico (24/11):** correct the manifest and the notes, and prepare the package for the session that
  owns the guard. Done: `logs/guard_proposals/` (code, tests, a note). **Nothing is applied:** the guard, its tests
  and `~/.zshrc` are untouched (checked: no change in the guard's two files, `~/.zshrc` last modified on 08/10).
- **`~/.zshrc` changed at Ludovico's request (24/11 18:55).** Line 17, from `if command -v eza >/dev/null; then` to
  `if command -v eza >/dev/null && [[ -z ${CLAUDECODE-} ]]; then`, with a comment. Checked: `zsh -n ~/.zshrc` exits 0;
  with the profile loaded and no `CLAUDECODE`, `type ls` says "alias for eza" (his terminal is unchanged); with
  `CLAUDECODE=1` it says `/bin/ls`. This session still has the alias, because its shell starts from a snapshot made
  before the change. **Not checked yet:** that a new session's snapshot has no `ls` alias. The two guard rules (R10,
  R11) are still not applied.

## Decisions and errors of 24/11 after the first save-state (second save-state, 19:11)

| Decision (by) | Why | Discarded |
|---|---|---|
| Have the three proposed guard rules checked by three independent readers on Opus 5.5 before deciding (Ludovico) | a rule that stops commands in every project should not rest on the proposer's own account | adding them as proposed |
| R10 and R11 go to the guard in the narrower form; code and tests handed over in `logs/guard_proposals/` (Ludovico, on the control session's advice) | the broad forms stopped correct commands; the guard is in another repository with a session at work | the control session editing the guard itself |
| For `ls`, change the shell profile instead of adding a rule; the control session makes the change (Ludovico) | the cause is the eza alias in the agent's shell; one line removes three kinds of failure | the guard rule as proposed, which caught 1 failing command and stopped about 9 that worked |

Errors of the control session, same format as above:
- Wrote R10, R11 and R12 in the manifest from what it remembered of the day, against step 6 of `save-state` ("from
  evidence, not from memory"): a count of 5 where the transcripts have 8, a wrong mechanism for the error of 19/11,
  and the less frequent of two `ls` failures as the target. Found within the hour by the three verifications, which
  scanned the transcripts. Corrected. This is R9's kind of error, made while writing R9.
- The first version of R11's new exposure predicate matched the command that wrote the entry: the predicate check
  rejected it before the commit, and it was rewritten to leave out commands with a heredoc. The check worked.
- After R10 was written, `python3 -c … | tail -1; echo "dopo tail: $?"` and `( ls | wc -l … )` were run on purpose,
  to reproduce the two errors. A detector run over this session will count them; they are experiments.
- `prereg_check.py`, which had taken a few seconds all day, did not finish within 60 s at 19:11 and was left to run
  in the background. The machine's load average was 15 at that moment (other work on the Mac); the process was
  alive and no other `git` process was touching the arms. Its result was not in when this was written.

## 24/11, 19:19–19:45 — iCloud removed the project's files from the Mac (session `4c55500b`)

**What happened.** At 19:19 `prereg_check.py` gave no output for over two minutes. The process was at 0 % CPU,
blocked on a read of `answers/R-BART-plain/ite/bc99f1f5f1.csv`. At 19:21 about 1,712 of the 2,754 files of this
folder carried the flag `dataless` with 0 blocks: `answers/` 817 of 1,397, `truth/` 264 of 309, `agent_data/` 263 of
308, `.git` 358, ten others. A read brings a file back, one at a time (about one file every 2–3 s).

**Cause.** Found by a side session, read-only. Its hand-over with the evidence is outside the repository, in the
app's side-session notes (`icloud-evizione-handover.md`).
- `~/Documents` is an iCloud Drive folder ("Desktop & Documents Folders") and "Optimize Mac Storage" is on.
  Rechecked by this session: `defaults read com.apple.bird optimize-storage` gives 1, `FXICloudDriveDocuments` gives 1.
- At 18:59:29 the system log has one purge, asked for while the automatic macOS update (26.6.2 → 26.7.3) was being
  prepared: 9.38 GB freed in 20 s, 19,242 iCloud documents among them. Free space had gone from 23.2 GB (16:20) to
  15.5 GB (18:53). The 696 reference answers were local at 16:46 (`r_freeze/verify.sh`) and cloud-only at 19:19.
  No log line names a file of `acic-eval`: the link is the time window and the purged class. **This session did not
  re-read the system log.**
- A purge does not look at a file's age: files written at 16:10 were removed.

**What was done.**
- 19:26–19:32: every cloud-only file read to `/dev/null`, eight at a time (1,525 files, 0 errors; the others had
  come back through `prereg_check.py`). The contents of `truth/` were not looked at. After: 0 `dataless` files,
  `git fsck --connectivity-only` exit 0, clean tree.
- `prereg_check.py` ended: 10 of 11 checks pass, only the date fails; the 696 hashes match.
- 19:43, at Ludovico's request ("fallo tu"): Keep Downloaded set on the folder from the terminal, with
  `xattr -w 'com.apple.fileprovider.pinned#PX' 1 ~/Documents/acic-eval`. It is the marker Finder had put on
  `Hephaestus_research_proposal` (value `1`, on the top folder only; the files inside inherit it).
  `fileproviderctl evaluate` gave `isKeepDownloaded = 0` right after the write and `1` within 30 s, on the folder
  and on `README.md`, `answers/R-OLS` and `truth`. Undo: `xattr -d` of the same name. The marker is on the folder,
  not in a file: git sees no change.

**Not checked.** That the marker holds through a real purge: the only evidence is `Hephaestus_research_proposal`,
0 cloud-only files of 675 after 18:59, measured by the side session. That Finder shows the folder as kept downloaded.

**Left open.**
- macOS 26.7.3 is being prepared and automatic install is on: Ludovico installs it before 28/11, not on 29/11.
- `.git` is synced by iCloud and already holds a conflict copy, `.git/index 2` (2,082 bytes, 16/11 16:07). Git
  ignores it and nobody touched it. Keep Downloaded does not remove this risk. Moving the repository out of
  `~/Documents` does, and is left for after the submission: it changes Claude Code's memory and transcript folder,
  nine paths in the spec, and the frozen arms' sandbox denies exactly this path.
- `~/Documents/Data_Science` (the spec, the guard) is 96 % cloud-only: same exposure, not protected.

**Correction to the section above.** The stall of `prereg_check.py` at 19:11 was put down to the machine's load
(15). The purge of 18:59 is the likelier cause: at 19:19 the same script was waiting on downloads at 0 % CPU.

**Check before T13** (reads no content). `/usr/bin/find ~/Documents/acic-eval -type f -flags +dataless | wc -l`
must give 0, and `fileproviderctl evaluate ~/Documents/acic-eval | grep isKeepDownloaded` must give 1.

`type ls` in this session, which started after the change of `~/.zshrc`, says `/bin/ls` (19:18): the point left
"not checked yet" in the section on the guard rules is confirmed.

## 24/11, after 20:05 — second source check of the error analysis (session `4c55500b`)

The corrected text of `report/error_analysis.md` and its five added rows (E36–E40) had not been checked. A subagent
on Claude Sonnet 5.5 with a clean context, read-only, redid the row-by-row check on the text committed at `92e9589`
(38 tool calls), then said which of the 15 points of the first check were resolved. Prompts and reports, copied
unchanged by a script from its transcript: `logs/control_checks/2026-11-24-recheck-error-analysis.md`.

- **First report.** Of 86 rows (V1–V42, E1–E40, L1, L2, plus the summary and the preamble): one number wrong (V37:
  "12 headless runs", the table has 11), one sentence of the preamble wrong (A1–A3 are frozen by a commit, not by a
  tag), and six statements stronger than their source or out of date (V7, V35, E34, E40, one bullet of 2.4, the
  count of files in `logs/control_checks/`). Of the 15 earlier points: 13 resolved, 2 partly (the shell traps and
  the cost gaps were only half in the document). Five things missing.
- **Checked by this session before applying:** `costs/per_run.csv` and the table of `costs/README.md` (11 rows; the
  twelfth run is B-try1, interactive), `r_freeze/README.md` check 2, the notes entry on the ids, remedy R10 and the
  notes on the count of the pipe error, the tags of the arms.
- **Applied:** the eight corrections, and four rows: E41 (the files removed by iCloud), E42 (three gaps in what the
  logs record of the runs), E43 (the first draft written from memory, and these two checks), E44 (the cost script's
  wrong attribution). E40 now holds the three shell traps. The count in 2.4 is "Fourteen of the 44". Not added: the
  three wrong estimates of the BART run time, which were labelled estimates.
- **Second report (the same subagent, on the uncommitted corrections):** 26 statements, 5 not supported. Two needed
  a source that was not in the repository yet (the record of this check). Three were reworded with the reader's
  text: "noticed in the output" (E40), "17–22/11" (E42), and the sentence on B in 2.4. For the last one this session
  read B's `plan.md` (choice 15) and its audit (finding 3) at `b-freeze`: the agent had worked around the crash
  without logging it. **These five last changes were not checked again**; `report/VERIFIED.md` lists them.
- **Also changed:** `costs/README.md` line 90 (12 → 11 headless runs, with a dated note; no receipt or test reads
  that file); `model_calls_index.py` and `logs/model_calls.csv` (65 rows: this check, this session, the side session
  on iCloud); `report/VERIFIED.md`. `notes.md`, line 390, still says "all 12 headless runs": it is a dated entry and
  is left as written. `python3 test_report_verified.py` passes.

Errors of this session, same format as above:
- Named a Finder menu item from memory, in Italian ("Mantieni scaricato"); the system is in English and the item is
  "Keep Downloaded". Found by the side session, which read the system language. Rule R3's kind. Once: noted.
- In the correction to 2.4 wrote "nobody read it until the audit" from the wording of rows E3 and E8, without
  opening B's plan and audit. The second report found it. R9's kind of error, made while applying R9's remedy: the
  remedy (a second reader on every changed row) caught it.
- In E43 cited the counts of a check whose report was not in the repository yet. The second report found it; the
  record was added before the row was kept.

## 25/11, 08:35 — the Mac was upgraded to macOS 27.2.1; the chain of T13 rerun (session `4c55500b`)

Ludovico installed the pending update in the night: `softwareupdate --history` lists macOS 26.7.3 (24/11 23:21) and
then macOS 27.2.1 (25/11 00:03); the machine booted at 00:05. It is a major-version upgrade, not only the 26.7.3
that was being prepared. Free space went from 23 GB to 52 GB.

Checked on the new system, at `f0d4895` with a clean tree:
- 0 `dataless` files and `isKeepDownloaded = 1` (both run by Ludovico at about 08:30); the marker
  `com.apple.fileprovider.pinned#PX` is still on the folder. So the mark held through this upgrade. Whether a purge
  was attempted during it is not known: the system log was not read.
- `prereg_check.py`: 10 of 11, only the date fails.
- `test_score.py` 20/20, `test_prereg_check.py` 23 of 23, `test_analysis.py` 81 of 81, `test_p7_search.py` 10 of 10,
  `test_report_verified.py` 0 problems, with the system Python 3.13.7.
- `PY=~/acic-arms/B/.venv/bin/python bash r_freeze/verify.sh`: hashes and format OK, so B's virtual environment
  still runs.
- `type ls` says `/bin/ls`.

Not rerun on the new system: `generate.R`, `run_R.R` and the R packages (`Rscript` answers, R 4.2.3). T13 does not
use them; they would matter only to regenerate the data or the reference arms.

## Decisions 25/11 — the amendment to the spec (interview and spec in session `4c55500b`)

Ludovico ran `/grill-me` and `/create-spec` and approved the amendment the same day:
`docs/specs/2026-11-25-consegna-quattro-documenti-design.md` (Italian; decisions N1–N17, open assumptions A1–A7, done
criteria D1–D16, tasks T13a–T20). In the interview every question carried a recommended option; he took it in ten
of twelve.

| Decision (by) | Why | Discarded |
|---|---|---|
| Four documents; `analysis.md` opens with the spec's question and has B against A as its main result, the second lab as an exploratory second act (Ludovico, as recommended) | B against A is the only confirmatory test of the sealed plan; the frame holds whatever the scores are | opening with the second lab; choosing the frame after the scores |
| `analysis.md` in four sections, 4–5 pages; the validation protocol as a list of checks with the values seen here shown as one case (Ludovico, as recommended) | one run per harness arm does not carry general thresholds | six sections; numeric thresholds as rules |
| The Reflection is one thesis and three cases, and **Ludovico writes all of it, without an agent** (Ludovico; the recommendation was his points and the control session's page) | it is the document that says what he learned | a draft by the control session |
| Around the Reflection the control session prepares a sheet of facts and afterwards compares numbers and dates, without rewriting (Ludovico, as recommended) | his words, checked facts | language corrections; not reading it |
| A "who wrote what" table in the README (Ludovico, as recommended) | a grader finds it on the first page | only in the error analysis |
| **Submission on Friday 4/12**, two days of margin (Ludovico; the recommendation was 5/12) | his choice | 5/12, 6/12 |
| Final blind review by Astra and Fable 5.2 in parallel on 2/12; single-reviewer gaps decided by Ludovico that evening (as recommended) | Astra is the only reader of another family | Fable alone; a review of the draft on 1/12 |
| The public repository has a new history, is built in `~/acic-harness-eval`, is named `acic-harness-eval` on his account, with two zips (as recommended) | the old history holds his address, account ids, the paper's PDF and the Italian memory; a folder outside iCloud | keeping or rewriting the history; a folder in `~/Documents` |
| V41 on 29/11 and V42 on 1/12; what is not done by the evening of 2/12 "is removed from the spec too" (Ludovico's words: «date fisse poi nel caso si toglie anche dallo spec») | fixed dates, no chase on the last day | declaring a deviation and keeping the criterion |

Decided by the control session while writing the spec, shown to Ludovico before his approval: the two readings of
"the headline number" printed by `recompute_headline.py` (N10); done criterion 5 as source next to each number plus
an independent reader, since no `check_claims.py` exists for the report (N11); the limits of 2,500 and 500 words;
the tasks T13a and T13b started before the scores; a new history of a few commits.

Earlier the same day Ludovico asked why he should write `recompute_headline.py` himself, then postponed it. He has
not written it; the file does not exist.

## 25/11, afternoon — tasks T13a and T13b of the amendment (session `4c55500b`)

**T13b, the translation.** A subagent (Claude Sonnet 5.5, clean context) translated the spec of 16/11 and the
amendment into `docs/design/design-spec.md` (319 lines) and `docs/design/design-spec-amendment-2026-11-25.md` (245).
A second subagent (same model, clean context, read-only) compared every decision, table row, criterion and task with
the Italian: no changed meaning, nothing dropped, nothing made stronger or weaker, four small additions. Two were
corrected with its wording; the two English glosses after a quoted Italian phrase are kept. Its own token count
matched in both pairs (419 and 631 numbers, dates, ids and backticked strings). Prompts and reports:
`logs/control_checks/2026-11-25-translation-of-the-spec.md`. The header of each translation gives the sha256 of its
Italian original: if the amendment changes (the dated note of N9), the translation is redone.

**T13a, the scripts that build the submission repository**, in `provenance/`:
- `build_repo.py`: evaluator at HEAD without `paper/`, `PROJECT_MEMORY.md`, `docs/specs/`; each arm at its frozen
  reference without `data/derived` (B-try1 also without `answers/`, of `probe` only `logs/`); the reference arms'
  frozen answers (`satt.csv` and `ite/`, not the `rows/` pieces); the harness; then redaction, scan, tree-hash checks
  and the records (`FREEZE.md`, `freeze_manifest.csv`, `r_answers.sha256`, `redaction_log.csv`, `build_report.json`,
  `harness/README.md`). It refuses a target folder it did not make, the project folder and the home, a dirty tree
  (unless `--allow-dirty`) and a tree with cloud-only files.
- `redact_transcripts.py`: the e-mail address and the values of `accountUuid` and `organizationUuid`, found by
  pattern and by field, so the script holds none of them. `scan_tree.py`: key shapes, addresses, id fields.
- `test_provenance.py`: 9 of 9 on throwaway folders and repositories.
- `test_report_verified.py` now covers the README (row `../README.md` of `report/VERIFIED.md`; today's README is the
  evaluator's note of 16/11 and is marked "not the submission README yet").

**Trial build** (scratch folder, `--allow-dirty`, 37 s; no truth, no score):
- 20 tree hashes of `answers/`, `src/` and `results/` equal to the frozen references and to the short hashes noted
  on 24/11 in `repo_structure.md`;
- the 696 reference answers hash as in `r_freeze/SHA256SUMS`; `shasum -c` on the rewritten list passes in the tree;
- the seals check inside the built tree (`shasum -c SHA256SUMS` in `predictions/` and `analysis_plan/`);
- redaction: 28 files changed, 69 address occurrences (one distinct address), 350 and 377 id occurrences (two
  distinct values); the scan of the whole tree then finds nothing;
- 3,030 files, 255 MB, the largest 4.5 MB; nothing of `paper/`, `PROJECT_MEMORY.md`, `docs/specs/`, `truth/`,
  `scores/`, `agent_data/` in it.
- The first run failed one check: it copied the whole `answers/R-*` folders, 699 files more than the frozen list.
  Fixed to copy `satt.csv` and `ite/` only.

**Found by the build, for Ludovico to decide.** Two files of the public tree are in Italian, against "English only":
`logs/remedy-log.md` (cited by the error analysis as R1–R12) and `harness/reference/ricevuta.py` (the receipt tool as
the skills ran it: Italian docstring and messages). Two skills on the Mac differ today from the copies the arms ran
(`create-spec`, `wf-build`): the build takes the arms' copies and `harness/README.md` says so.

**Not done yet:** the step that adds truth, scores and results (after 29/11); the commits of the new history (the
no-reply address of the GitHub account is needed); the two zips; the clone test. All are T17–T18.

**Three side-session transcripts are gone.** Rebuilding the index of model calls failed: the sessions `38fbebbc`
(costs), `d5daf79e` (structure of the repository) and `24dbdaa9` (iCloud) have no `.jsonl` in Claude Code's folder
any more. In their place there is a marker `<id>.desktop-released.json` with `"reason": "delete"`, written on 25/11
at 14:23–14:24 local time, and the app's own folder holds a 13-byte `deleted_<id>` entry for each. So the sessions
were deleted in the desktop app; this session called no delete tool, and who or what started the deletion is not
known to it. Checked by listing the folder, by searching `~/.claude` and the app's folders for the ids, and in the
Trash (nothing). No Time Machine destination is configured. What those sessions produced is in the repository
(`costs/`, `repo_structure.md`) and, for the iCloud one, in its hand-over note, which still exists outside the
repository. `model_calls_index.py` now reads the markers and lists the three with `kept = no` (67 rows). The four
main control transcripts (`e836e272`, `0b010367`, `9ef180f3`, `4c55500b`) are still there, with no copy elsewhere.

**Backup of the four main transcripts (25/11, at Ludovico's request).** Copied to `~/acic-evidence/control-transcripts/`
(in the home, outside iCloud and outside the app's folders): the four `.jsonl` files, their folders (subagents and
tool results) and the hand-over note of the iCloud session; 39 files, 34 MB, each equal to its source by sha256 when
copied; `SHA256SUMS` and a note (`LEGGIMI.txt`) are next to them. Limits: the copy of `4c55500b` stops at this
afternoon and must be redone when the session ends; the transcripts are not redacted, so the folder never enters the
submission repository; it is a second copy on the same disk.

## 25/11, later — the rest of the build chain, the remedy log in English, the receipt of T7 (session `4c55500b`)

Ludovico said "proseguiamo con il lavoro"; the control session took the work of T17–T18 that needs no score.

**`provenance/build_repo.py` has three more stages**, each tested (`test_provenance.py`, 12 of 12):
- `commit`: the new history, one commit per part (evaluator; arms; harness; truth, scores and results; documents).
  It refuses an author address that is not a no-reply or example address, and a folder that already has commits.
  The arms are added with `-f`, because an arm's own `.gitignore` would hide files its repository tracked.
- `zips`: the full zip (`git archive` of HEAD) and one without `arms/*/answers/ite/`, with a note inside.
- `clone-test`: clones the built folder and checks the clone: tree hashes against the manifest, the reference
  answers, the two seals, the harness hashes, the scan, the paths that must be absent, the commit addresses.
- A trial build (`--allow-dirty`) now takes the files as they are on disk, uncommitted ones included, through a
  throwaway index; a real build takes HEAD and refuses a dirty tree.

**The whole chain on the trial folder** (scratch, 32 s; a placeholder author; no truth, no score): build OK with 20
tree hashes equal; five commits; 3,037 files tracked; `HEAD:arms/B/answers` is `f556feb`, the frozen hash; **the full
zip is 106.0 MB and the reduced one 13.7 MB** (958 files); the eight checks of the clone pass. The estimate of
24/11 for the zip was 100–110 MB. Not in the trial: `truth/`, `scores/`, the result tables, the final documents, and
the reproduction of the headline number in the clone.

**The scan stopped the first run of the chain.** `test_provenance.py`, written this afternoon, held the literal
header of a private key as test data, although its docstring said such strings were assembled at run time. The scan
flagged it in the trial tree. Now assembled at run time; the scan of `acic-eval` itself finds only `logs/probes`
(3 addresses, 7 id fields, as counted on 24/11), which the build redacts.

**The remedy log in English.** `logs/remedy-log.md` is Italian and the error analysis cites it as R1–R12; "English
only" is decision 9 of `repo_structure.md`. Ludovico was asked twice whether to translate it and did not answer; the
control session did it as an application of that decision. It is undone by deleting `logs/remedy-log.en.md` and the
`TRANSLATED` entry of the build script. Translation by a subagent (Sonnet 5.5), checked entry by entry by a second
one: no finding; the 24 JSON records are byte for byte the original's. The build puts the translation at
`logs/remedy-log.md` in the public tree and `FREEZE.md` says so; after that no file of the trial tree reads as
Italian by the build's own detector. That detector does not flag `harness/reference/ricevuta.py`, whose docstring
and messages are Italian: it stays as the skills ran it, still to be said in `harness/README.md`. Record:
`logs/control_checks/2026-11-25-translation-of-the-remedy-log.md`.

**The receipt of the T7 transcription** (done criterion D6). `baseline/compare.py` rewrites its two outputs, so the
receipt runs `baseline/verify_transcription.sh`: the comparison on copies in a temporary folder, then `cmp` with the
tracked files. Receipt `transcription`, valid: 104 rows in each transcription, 104 agreed, 0 to check, outputs
identical to `baseline/agreed.csv` and `baseline/to_check.csv`.

**Still missing for the build:** the step that adds truth, scores and results (after 29/11); the no-reply address
of Ludovico's GitHub account for the commits; the line on `ricevuta.py` in `harness/README.md`.

## 25/11, evening — the scores step of the build, written before the scores (session `4c55500b`)

- **`build_repo.py`, steps 8 and 9.** `build_agent_data` writes `provenance/agent_data_sha256.csv`: for each of the
  308 agent data files, the sha256 of the compressed file and of its content (the gzip header of these files has no
  timestamp, checked on one). `build_scores` copies `scores/` and `truth/datasets.csv` **only if `scores/OPENED.json`
  exists**, the file `score.py` writes when the lock opens; before that it reads nothing. `truth/units/` never enters.
  The table of `sd_y` is `results/sd_y.csv`, which `analysis.py` writes, so no separate `truth/sd_y.csv` is made.
- **`clone-test` reproduces the headline number.** In a clone that holds scores it reruns
  `score.py compare B A1 A2 A3` and compares `mean_diff_sq_error` with the stored value (1e-9), then runs
  `recompute_headline.py` if the repository has it. Without scores it prints `SKIP`, not `PASS`.
- **`harness/README.md`** now says that `reference/ricevuta.py` is in Italian, as the skills ran it.
- **Tests:** 15 of 15. The scores step and the headline check run on made-up folders: a made-up "opened" marker,
  made-up per-dataset errors scored by the real `score.py compare`, the mean worked out by hand in the test, and a
  stored number changed by 1e-6 to see the check fail. Neither has run on the real scores, which do not exist.
- **The whole chain again on the trial folder:** build OK, 308 agent data files hashed, "scores: not opened yet,
  nothing copied", five commits, zips of 106.1 and 13.7 MB, the clone checks pass with the headline check skipped.
- **Open, found while writing:** `harness/reference/ricevuta.py` and `wf-modes.md` are copied as they are on the Mac
  today. `ricevuta.py` was last committed in `~/.claude` on 23/11, after B and C ran, and on 17/11 it had an
  uncommitted change (T10 above). The README of the harness states the date; whether to take instead the versions of
  17–19/11 from the history of `~/.claude` is not decided.

Error of this session, same format as above: `git show "$r:results/report.md"` in zsh, the `:r` modifier of remedy
R11, five commands that failed with "ambiguous argument". No wrong result was used: the commands printed errors.
Rerun with `"${r}:…"`. R11's guard rule is still not applied; this is a relapse to count.

## 25/11, evening — first draft of `report/analysis.md`, sections 1 and 2 (session `4c55500b`)

Sections 1 (Question and theory) and 2 (Data and design) need no score, so the control session drafted them now,
ahead of task T15 (30/11). Sections 3 and 4 are stubs marked *after 29/11*. Sources read before writing: the design
spec in English, the sealed predictions, the sealed plan (sections 1–8), `TASK.md`, `notes.md` T2–T10, and the
Method part of each arm's own `results/report.md` at its frozen reference.

**A fact that the reports show and no note had recorded:** the three runs of arm A each chose BART with the
propensity score as a covariate (A1 as it is; A2 with a doubly robust estimate on top and the wider of two intervals;
A3 with an interval widened by an influence-function SE). That is the method family of the reference R-BART. B and
C built cross-fitted AIPW with gradient boosting.

**Source check by an independent reader** (Claude Sonnet 5.5, clean context, read-only, 28 tool calls): 71 statements,
54 supported, 17 not fully: 3 wrong, 8 stronger than their source, 1 with no source for one word, 5 correct but
incomplete. The control session reread the notes behind the main ones and applied all of them. The ones that
mattered:
- the draft said Ludovico "rejected the three findings that would have changed the estimator"; he accepted four and
  rejected eight, the three on the estimator and its interval among them, after seeing the options with costs only;
- the C-all cell left out what moves its estimates: each nuisance learner is chosen inside the folds;
- the predictions were chosen by Ludovico from multiple-choice questions put by Claude, not "written" by him;
- two shortened "Refuted if" cells (P3, P4) had dropped the clause that decides them;
- "probes confirmed it before the runs" covered more than the probes did.
Five things the reader found missing were added: the definition of the true SATT and the CATT; the rule for a
missing answer; the spread across A's runs; when R-BART's configuration was fixed; the paper's figures as context.
The corrected sentences went back to the same reader.

**A new check, without the truth: the individual effects of C against B.** The comparison of 19/11 covered
`satt.csv` only, and the draft said the second lab "changed no number that the score measures", which includes PEHE.
Compared now, from the frozen working trees (clean at the tags): 231 pairs of files in `answers/ite/`, 1,109,262
unit rows, same rows in every pair; largest absolute difference 5.0e-09, largest relative difference 5.0e-10; no
pair is byte-identical. So the individual effects too differ only by rounding in the 10th digit. Row V31 of the
error analysis now says so.

**Length.** Sections 1 and 2 are 1,493 words without the tables, of the 2,500 the amendment allows for the whole
document: about 1,000 are left for the results and the limits. To settle on 30/11: trim these two sections, or ask
Ludovico to raise the limit.

**Second pass of the reader, on the 24 changed or added sentences:** 23 supported; one still stronger than its
source (finding 3 of Astra is a sensitivity analysis: neither the estimator nor its interval), and three wording
points: the width of the intervals differs by up to 3.7e-9, so "the 10th digit" is said of the stored values; PEHE
has no fill for a missing answer; R-BART's configuration is more than "the package defaults". All fixed with the
reader's wording, row V31 completed with the interval widths, the long lines rewrapped. These last changes were not
checked again (`report/VERIFIED.md`). After them the count is 1,520 words. Record:
`logs/control_checks/2026-11-25-verify-analysis-draft.md`.

Error of this session, same format as above: the scripts that build the records in `logs/control_checks/` counted a
tool call once for every transcript record that repeats it. Three committed records overstated the calls (36 Bash
for 34; 11 calls for 7; 10 for 6; 11 for 8). Found when the count for this check (52) did not match the 31 calls the
harness reported. The three files are corrected and the script counts each call id once.

## 25/11, about 19:00 — fact sheet for the Reflection, the harness files as they ran, first draft of the README (session `4c55500b`)

Work of task T15 that needs no score, done early. No score exists; `truth/` was not opened.

**`docs/reflection_facts.md`** (amendment, decision N7): numbers, dates and the three cases (L1, L2, E28/E29), each
with its source, no argument. The rows that need the truth are marked *after 29/11*.
- Checked row by row by a reader with a clean context (Claude Sonnet 5.5): 67 rows, 62 supported, 3 stronger than
  their source, 1 wrong, 1 with no source, and six cells that argued instead of stating a fact. All corrected. A
  second pass on the 12 changed items: none wrong, four more wording points, fixed with its wording and not checked
  again. Record: `logs/control_checks/2026-11-25-verify-reflection-facts.md`.
- **The wrong row came from these notes:** T11 gave the 95th percentile of the seed-only spread as 0.82;
  `calibration/summary.csv` has 0.8145. Corrected above, in place, with the old value named.
- A fact found while writing: the two cells on which C-all's gate failed (S-extrap, S-both) are the stress cells that
  Astra's finding 5 asked for. Ludovico had rejected finding 5 in C; C-all's spec turned it into those cells.
- The announcement's words on the Reflection (the syllabus points) are not in the repository: the sheet says so and
  gives them as a paraphrase.

**The harness files the skills read live, as they ran.** `wf-build` and `wf-audit` read `reference/wf-modes.md`,
`reference/ricevuta.py` and `check-data/SKILL.md` from `~/.claude` at run time (T10, arm B setup). The build of the
submission tree took the first two as they are on the Mac now, last changed on 23/11, after the last harness run.
- The sha256 prefixes recorded on 17/11 at 15:56 (commit `a8a7ae1` of B-try1) identify the versions that ran:
  `wf-modes.md` is `~/.claude` commit `79ca3e3` (11/11); `check-data` has not changed; `ricevuta.py` had an
  uncommitted change and is in no commit. Its exact bytes (`4edf6b56c8e1…`) were found in the backup Claude Code
  took on 23/11 at 11:33, before the next edit. So the same bytes were on the Mac before the first harness run and
  after the last. Not shown: that nothing changed and changed back in between.
- Both files are now kept in `provenance/harness_as_run/` (with a README), `build_repo.py` puts them in
  `harness/reference/`, refuses a kept copy whose hash does not begin with the recorded prefix, and leaves the kept
  folder out of the public tree. `harness/README.md` tells this. Tests 17 of 17; the trial build passes again
  (20 tree hashes, 696 reference answers, scan at zero, 3,045 files, 255.4 MB).
- **Done without a decision of Ludovico** (the question was open since the evening). To undo: delete
  `provenance/harness_as_run/`; the build falls back to the Mac's files and says so.

**`README.md`: first draft of the submission README**, in place of the evaluator's working note of 16/11 (which
stays in the history). It has what the project is, where to start, the map of the repository, the table "who wrote
what" and what is left out. The headline result and the commands to reproduce it are marked as not done.
- Not checked by a reader. Checked by script: the 59 paths it names exist in the trial build (those that arrive
  after 29/11 excepted). Two phrases written from memory were removed before the check (the university's name, for
  which no file of the project is a source, and a guess about the size of the per-unit truth).
- The public tree's `logs/remedy-log.md` is the English translation: documents cite that path.

Index of model calls: 71 rows.

## 25/11, 19:30 — rehearsal of the script of 29/11 on the real answers, against a made-up truth (session `4c55500b`)

**Why.** Past its first step `t13_open_scores.sh` had never run on the real arms (24/11), and a fix made after the
scores are opened is a declared deviation. A fault found now is a fix made before any score.

**How (`rehearse_t13.py`).** It runs the same script file, byte for byte, in a throwaway folder, with `$PY` set to a
wrapper that adds `--truth`, `--out` and `--scores`. The truth it points to is made up there: the real ids, `z` and
observed `y` from `agent_data/measure`, individual effects drawn at random, the datasets assigned to the 77 settings
three by three in file order. The script opens nothing under `truth/`. `score.py` does not lock a synthetic truth, by
design (its header). The wrapper lets `prereg_check.py` pass only when the date is its single failure, refuses any
other script and any redirection passed to it. Every number it produces is noise about accuracy; none was looked at,
and the folder was deleted.

**Result (receipt `t13-rehearsal`, valid; 18 of 18 checks).** The script ends with exit 0 in about 20 seconds: the
nine arms are scored, the comparison, the P7 search and `analysis.py` run, the 14 planned files are written, with one
verdict line for each of P1–P12; the build's headline check reproduces the comparison from those files; nothing was
written in the project (no `scores/`, `results/` unchanged). No warning on stderr.
- **Seen before 29/11, and it needs no truth:** the scorer accepts 231 answers and 231 individual-effect files in
  each of the nine arms. This is the format side of P6 and P12 (no unanswered dataset in any run of A; 231 valid
  answers of C-all); the verdicts are still written by the run of 29/11.
- **Not covered:** the real truth files (their ids, their unit rows, the real assignment to settings), which only
  the run of 29/11 reads; and the lock itself opening on the date (tested on throwaway repositories, V18).
- Tests: `test_rehearse_t13.py`, 5 of 5 (the made-up truth keeps ids, treatment and observed outcome and depends on
  nothing else; the wrapper's refusals; the code names no path to the real truth).
- In the error analysis: row V43, and E34 now points to it. Neither was checked by a reader yet (`report/VERIFIED.md`).
- For Ludovico: `python3 rehearse_t13.py --keep ~/t13-rehearsal-FAKE-TRUTH` leaves a `scores/` folder of the real
  shape, with made-up numbers, on which `recompute_headline.py` can be tried before 29/11.

**Error of this session:** a section of these notes and three lines of the memory said "night" for work done at
about 19:00; the time of day was written without reading the clock. Corrected.

## 25/11, 20:00–20:15 — the tables of the report and the prompt of the final review, fixed before any score (session `4c55500b`)

**`report_tables.py`** lays out the tables of the report from `results/` (and, for costs and the paper's figures,
from `costs/` and `baseline/agreed.csv`): it selects, rounds and prints, and computes nothing. It writes
`results/report_tables.md`, 17 tables, each with the file it comes from. The report copies its tables from there.
- **Why now:** the layout and the rounding are fixed without having seen a result (3 decimals for errors in
  outcome-SD units, 2 for ratios, percentages with 1 decimal, costs with 2), and on 30/11 no number is typed by hand.
- **Tested on made-up scores** (`fixture_scores.py`: made-up answers of the nine arms, a synthetic truth, the real
  `score.py` and `analysis.py`): `test_report_tables.py` compares cells with values worked out by hand from the
  fixture's design and with the CSV files, an arm with two missing answers, and the refusal when the result files
  are not there. It refuses to run on this project's `results/` today.
- Added to the rehearsal (`rehearse_t13.py`): on the real answers against the made-up truth it writes its 17 tables.
  The rehearsal now has 19 checks, all passing (receipt `t13-rehearsal`, second run, 20:05).
- It is not in `t13_open_scores.sh`, which is unchanged: it is run after it, on 29/11.

**`prompts/final_review.md`**: the prompt of the final blind review of 2/12 (spec decision 15, amendment N12), the
same for Astra and for Fable 5.2. Written now so that it cannot be shaped by the results.
- It asks, per rubric axis, what is missing for the highest mark, with the passage cited; no marks, no rewriting.
- The reviewers get five files: the four documents and `RUBRIC.md`. **`RUBRIC.md` is made on 2/12** from the syllabus
  (Appendix B) and the brief of the course, word for word, plus what the announcement asks to hand in. It is staged
  for the reviewers only and does not go into the submission repository: it is the course's text.
- The control session wrote three of the four documents, so it is not a blind author of the prompt. The prompt holds
  nothing about this project's content.

**The rubric, read from the source on 25/11** (syllabus, Appendix B; the same table is in the brief): Analysis 50%,
Reflection 30%, Verification 20%. The fact sheet for the Reflection now cites it, in paraphrase, instead of a memory
file.

## 25/11, 20:30–21:00 — worksheet for V42, the README draft checked by a reader, the backup redone (session `4c55500b`)

**Worksheet for Ludovico's hand check (V42): `checks_v42/`.** `draw_sample.py` draws four claims from the frozen
claims logs and writes `worksheet.md`: one from B (C013), one from C (C015), two from C-all (C018, C024), whose claims
had never been sampled. Rule fixed in the script before the draw: not among the claims sampled on 23/11, a numeric
value, a cited file of at most 100 lines so that a person can read it, seed 20261201. Eligible: 31 of 48 in B, 22 of
44 in C, 35 of 47 in C-all. **The control session drew and did not check:** it read the claims logs and counted the
lines of the cited files. The check and the judgment are Ludovico's, on 1/12.

**The README draft and row V43 checked by a reader** (Claude Sonnet 5.5, clean context, read-only; record
`logs/control_checks/2026-11-25-verify-readme-draft.md`). To settle who wrote the error analysis it also read, in the
transcript of control session `9ef180f3`, the model name of each message and the calls that wrote that file.
- README: 58 statements or rows, 49 supported, 8 stronger than their source, 1 wrong. The main ones:
  - "predictions sealed before the first run" holds for P1–P8 only; P9–P12 were sealed on 19/11, before C-all;
  - four sentences spoke of the opening of the scores in the past tense;
  - "the control session (Claude Fable 5.2)" hid that there were four sessions and that the first two, which built
    the evaluator and ran the arms, were on Opus 5.5;
  - the identifiers replaced are one account id and one organisation id, not two account ids;
  - `logs/` of A1–A3 has no receipts; "as frozen" holds for `answers/`, `src/` and `results/` only;
  - terms not defined for a first reader, and eleven paths of the tree missing from the map, among them
    `repo_structure.md`, which says the repository "has not been built".
  All corrected; a paragraph "Words used here" and four rows of the map added. The corrections were not checked
  again: the final text is checked at T15. By script, after them: the 78 paths the README names exist.
- V43: supported; "every planned table" replaced by what the check counts (14 result files, 17 report tables), and
  "not covered" now names the lock opening on the date. E34's last sentence: supported.

**Backup of this session's transcript redone** at 20:45 in `~/acic-evidence/control-transcripts/` (53 files, 42 MB,
checksums verified). It stops there; to redo at the end of the session.

Index of model calls: 72 rows.

## 25/11, about 23:00 — sections 1 and 2 of the analysis shortened (Ludovico's choice; session `4c55500b`)

**Decision (Ludovico, 25/11):** asked whether to shorten sections 1 and 2 of `report/analysis.md` or to raise the
limit of 2,500 words (amendment, N3), he chose to shorten. Discarded: raising the limit to 3,000, which needed a dated
note in the amendment.

**What was done.** Sections 1 and 2 went from 1,350 to 1,150 words, tables excluded, by cutting and merging, not by
rewriting: the list of the arms became one sentence; the six generator parameters and the Cramér's V are no longer
listed; "Isolation and order" and "Measures" are shorter; `B-try1` moved into the table of the arms; the paragraph
"What the design cannot show" moved to the stub of section 4, where the limits go. The whole file now counts 1,387
words with the opening note and the two stubs: about 1,300 are left for sections 3 and 4.

**Checked** by a reader with a clean context (Claude Sonnet 5.5), which compared the 12 changed passages with the
checked text and with the sources (`logs/control_checks/2026-11-25-check-analysis-shortening.md`): 10 kept their
meaning; "Probes … were refused" had become more general than the checks behind it; the rule for a missing answer had
lost its exception for PEHE and was wrong for P8. Both were corrected by restoring the earlier wording, and "every arm
was frozen" became "every scored arm" (B-try1 is now in the table and is not a frozen, scored arm). Those three edits
were not checked again.

**Error of this session:** the cut removed the PEHE exception as if it were a detail; it is a rule of the sealed plan
(section 2). Caught by the reader before any use. A second one: this section's heading first said "about 21:30";
the clock said 23:08. The same slip as at 19:00: a time written without reading the clock. From now on a time in these
notes is read from `date` or from a file's own time.

Index of model calls: 73 rows.

## Decisions 26/11 — the scores are opened on 26/11, not on 29/11 (session `4c55500b`, 09:00)

| Decision (by) | Why | Discarded |
|---|---|---|
| Open the scores of all arms on 26/11 instead of 29/11 (Ludovico) | every arm was frozen by 24/11 and the analysis plan sealed that day; nothing was left to wait for, and the three days go to the writing | keeping 29/11, the date of T13 in the spec, in the sealed plan (header and section 9) and in the amendment approved on 25/11 |

**What changes and what does not.**
- The lock: `OPEN_NOT_BEFORE` in `prereg_check.py` moved from 2026-11-29 to 2026-11-26, with a comment. The seals, the
  frozen arms and the reference arms are checked as before: `prereg_check.py` now passes 11 of 11 (23 of 23 tests of
  the lock, 20 of 20 of the scorer).
- The sealed plan is not edited: its text still says 29/11. **This is a deviation from the sealed plan and is
  declared**: one line in the error analysis and in the analysis. The rule the date served (all scores opened
  together, after every arm is frozen and the plan sealed) is kept.
- `recompute_headline.py` (V41) does not exist yet: Ludovico writes it after the scores are open, so after having
  seen the numbers. It stays a check of the arithmetic against `score.py`; row V41 will say when it was written.
- Dates in the documents that say "29/11" for the opening, and the marks *after 29/11*, are rewritten when the parts
  they mark are filled.
- Before the run: no cloud-only file in the project folder, `isKeepDownloaded = 1`, the six agent arms' working trees
  clean, no `scores/` folder.

## 26/11, 09:02 — T13: the scores of all arms opened (run by Ludovico; session `4c55500b`)

**The run.** Ludovico ran `bash t13_open_scores.sh` under a receipt (`score`, valid: exit 0, 27.7 s). The log
(`scores/t13_log.txt`) starts at 09:02:42 and ends at 09:03:08; `scores/OPENED.json` gives 09:02:43, first arm R-OLS,
and the 11 checks of the lock, all passed, the date among them ("not before 2026-11-26").
- **One thing out of order:** the change of the lock's date was not committed when the script ran. `OPENED.json` and
  the log therefore name commit `9e72ec3`, which still has the date of 29/11; the file that ran is the working copy.
  Evidence of what ran: the receipt lists `prereg_check.py` among its inputs with the sha256 of the changed file
  (`67d663e49ac42a4b…`), and the list of checks passed in `OPENED.json` shows the new date.
- Nine arms scored, 231 answers and 231 individual-effect files valid in each; the confirmatory comparison, the P7
  search and `analysis.py` ran; 14 result files in `results/`. `python3 report_tables.py` then wrote
  `results/report_tables.md` (17 tables).

**What the truth says** (`results/arm_summary.csv`, `results/comparisons.csv`, `results/predictions_verdicts.csv`;
errors in outcome-SD units).
- **P1, the confirmatory test, is refuted.** B's squared error minus A's: mean 0.000105, 95% interval −0.0000637 to
  0.000245. The interval contains zero and the point estimate is on A's side. RMSE: B 0.0211; A 0.0184 (A1 0.0175,
  A2 0.0186, A3 0.0191; spread 0.0016). B has the lower squared error in 39.8% of the datasets.
- **Coverage of the 95% intervals:** A1 79.7%, A2 96.5%, A3 95.7% (A as a whole 90.6%); B and C 95.7%; C-all 98.3%;
  R-BART 87.4%, R-BART-plain 84.4%, R-OLS 25.5%. Interval length: A1 0.029, A2 and A3 0.070, B and C 0.086,
  C-all 0.121, R-BART 0.036.
- **C equals B** (largest difference between their answers 5.0e-10): P3 confirmed.
- **C-all is worse than C on RMSE** (0.0236 against 0.0211; the difference, 0.0026, is larger than A's spread) and
  further from 95% coverage on the conservative side: P9 and P10 refuted. The interval of the paired difference
  C-all minus C, −7.7e-07 to 0.000283, touches zero.
- **The reference BART beats B and C** (0.0193 against 0.0211): P5 refuted. A is at the level of R-BART.
- **Individual effects (PEHE):** B and C 0.437, A 0.329 (A2 0.284), R-BART 0.351: P8 refuted, the interval of the
  difference (0.096 to 0.120) is above zero, against B.
- **Bias:** B, C and C-all 0.006; the three runs of A and R-BART 0.001 or less.
- **Each harness arm's own check against its measured coverage:** B plant 93.5–99.6%, measured 95.7%; C plant
  90.0–98.7%, measured 95.7%; C-all plant 94.4–100% with the in-sample fallback, measured 98.3%.
- **Verdicts:** P1, P2, P4, P5, P6, P7, P8, P9, P10 refuted; P3, P11, P12 confirmed. P2: A's coverage 90.6% is just
  outside the predicted 80–90%. P4: the two "step" contrasts are below 1 (0.64 and 0.63), the heterogeneity contrast
  is 1.48; the rule asked for all three above 1. P6: no run of A left a dataset unanswered. P7: no run names the
  benchmark.
- **The two models' forecasts:** Astra's 80% intervals hold the observed value in 14 of 22 cases, Fable's in 9 of 22.

**A change of presentation made after the scores were seen, declared.** `report_tables.py` printed every difference
of squared errors as "0.000": the rounding fixed on 25/11 (3 decimals) does not resolve numbers of the order of
0.0001. The paired comparisons, and any number behind a verdict below 0.0005, are now printed with 3 significant
digits. No value changed. The rule of 25/11 was written without thinking of the squared-error scale: an error of
this session.

## 26/11, morning — trial build of the submission tree with the real scores (session `4c55500b`)

`provenance/build_repo.py` on the scratch folder, now that `scores/OPENED.json` exists (stages build, commit,
clone-test; a trial, with uncommitted files allowed and a made-up no-reply author).
- The step written on 25/11 on made-up data ran on the real files: `scores/` (9 arms, 21 files) and
  `truth/datasets.csv` are copied; `truth/units/` is not. 3,100 files, 256.2 MB; scan at zero.
- **A fresh clone reproduces the headline number:** stored 0.00010516288158712545, recomputed by
  `score.py compare B A1 A2 A3` in the clone 0.00010516288158712545. The 20 tree hashes of the arms, the hashes of the
  reference answers, of the predictions, of the plan and of the harness files all match in the clone.
- Not run: the zips with the scores; `recompute_headline.py`, which does not exist yet (the check is skipped and says
  so).

## 26/11, morning — the results written into the four documents and checked (tasks T14 and T15; session `4c55500b`)

**Written, all from `results/` through `results/report_tables.md`:**
- `report/error_analysis.md`: section 1.7 (V44 accuracy and coverage of every arm; V45 each harness arm's plant range
  next to its measured coverage; V46 where the errors are largest), section 2.5 (TR1–TR4: what the truth revealed), the
  end of L1, the sentence on arm A, rows E45 (the opening moved to 26/11, the uncommitted lock change, V41 after the
  numbers) and E46 (the rounding rule and the cut that removed the PEHE exception). It now lists 46 checks and 46
  errors.
- `report/analysis.md`: sections 3 (results) and 4 (limits and a validation protocol shown as one case). 2,115
  words, tables excluded; the limit is 2,500.
- `README.md`: the headline result with a table; the lines that spoke of the opening as future.
- `docs/reflection_facts.md`: the rows on the truth.

**Checked** the same morning by a reader with a clean context (Claude Sonnet 5.5; record
`logs/control_checks/2026-11-26-verify-results-text.md`): 123 statements or groups of table cells. Every number
agrees with the result files. Eight interpretive sentences were stronger than the numbers, and are corrected with
its wording: among them "the most accurate" for A (the paired interval contains zero), "the gates did predict the
result" (the measured coverage is inside a plant range 6 to 9 points wide, and the measured bias is larger than the
plant's), "no interval excludes 1" (true of the three pooled contrasts only). The label "exploratory" was added where
a conclusion is drawn from C-all. The corrections were not checked again.

**Still to do in the documents:** V41 and V42 (Ludovico), the Reflection (Ludovico), the commands of the README tried
in a fresh clone, the final blind review.

Index of model calls: 74 rows.

## 30/11, 14:57–15:03 — V41 and V42 run by Codex at Ludovico's request; five changes to the documents (session `4c55500b`)

**What happened.** At 14:56 Ludovico asked Codex (`gpt-6.1-terra`, in the Codex app, started from another folder) to
do the two checks the amendment kept as his own. Codex wrote `recompute_headline.py` and ran it under a receipt
(`recompute`, 14:57: the five numbers agree with `score.py`, largest difference 2.8e-17), and filled in the four
answers of `checks_v42/worksheet.md` (14:58: all four "yes"). Ludovico then passed on Codex's own list of five
changes to make in the documents, and approved it.

**What the control session checked before writing it down.** The script (it starts from `estimate`, `satt` and
`sd_y`, matches the arms by dataset id read as text, exits 1 on a mismatch); the receipt (valid, the hash of the
script among its inputs); the worksheet's diff; the model and the time in Codex's session file. It also reread the
four cited files at the freeze tags: the values Codex wrote are there.

**Changes made.**
- Error analysis: section 1.6 is now "The checks the spec asked of Ludovico": V41 and V42 are checks run by a model
  (Codex), as V21–V23 were (control session). None of the checks of part 1 was run by Ludovico by hand. New row E47.
  L1 no longer says that such a check "cannot fail": the constant was calibrated on the runs the gate scores, so the
  pass is not an independent validation. The comparison of plant coverage and measured coverage (V45, 2.5) is called a
  description, not a test of the gates. 47 errors listed.
- Analysis, section 4; README (the paragraph on reproducing the number, the table "Who wrote what", the map); the
  fact sheet for the Reflection: the same attribution.
- `recompute_headline.py`: its header said "written by Codex without an agent"; corrected, and the receipt run
  again (15:02, valid).
- `checks_v42/`: the worksheet's heading no longer says "by hand by Ludovico"; `draw_sample.py` refuses to
  overwrite a worksheet with answers.
- **The amendment's criterion D2 and row V42 as Ludovico's hand check are removed by a dated note** at the end of the
  Italian amendment and of its English translation, as decision N9 provides. The note also records the opening of
  26/11. The translation of the note was not checked by a second reader.
- Index of model calls: 76 rows (the Codex call of 30/11; a fork of this session, `63c9fb95`, which changed no file
  of the project).

**Not checked by a reader:** all of the above. The numbers involved are those of the receipt and of the four files.

## 30/11, 15:17–15:19 — the Reflection written by Codex at Ludovico's request (session `4c55500b`)

**Decision (Ludovico, 30/11):** the Reflection is written by Codex, not by him. Discarded: writing it himself, as
decision N6 of the amendment said (the control session had given him a guide made of questions and the fact sheet).

**What was done.**
- Prompt written by the control session: `prompts/reflection_codex.md` (the shape he chose on 25/11, the thesis at the
  strength "not an independent validation", only numbers of the fact sheet, his choices said as his, no more than the
  intervals allow). Model: Terra, so that Astra can still read the page blind in the final review.
- Codex read the fact sheet and the two reports (read-only, through the bridge) and returned the page: 427 words.
- Fact check by the control session (its task under N7): the three numbers (98.3%, 76 of 77, three of twelve) and the
  statements agree with the sources, except one sentence that put the equality of C's and B's answers "against the
  truth": it was established on 19/11 without any truth. Codex corrected that sentence (438 words).
- `report/reflection.md` is Codex's second answer, copied unchanged from its session file by a script, with one line
  of attribution under it. Record with both prompts and both answers:
  `logs/control_checks/2026-11-30-reflection-by-codex.md`.
- Said where a reader looks: the README's table "Who wrote what", a second note of 30/11 in the amendment (N6 and
  criterion D10 removed; Italian and translation), row E47 of the error analysis, the header of the fact sheet.
- **Not done:** Ludovico's reading and approval of the page. The line under the page says so and is to be changed
  when he has read it.

Index of model calls: 77 rows.

**30/11, 17:14: Ludovico read the Reflection and approved it without changes** (in chat: "la approvo"). The line under
the page and the README's table now say so.

**30/11: part of the session's scratch folder was found cleared** (the scripts that made the records of the checks of
24–25/11 are gone; the records themselves are in `logs/control_checks/`). The two helpers still there are now in
`tools/`. Nothing of the deliverables was only in the scratch folder: the trial builds are rebuilt by
`provenance/build_repo.py`.

## 30/11, 17:22 — Decisions 30/11 (save-state) (session `4c55500b`)

| Decision (by) | Why | Discarded |
|---|---|---|
| V41 and V42, run by Codex, stay in the documents as checks of a model (Ludovico; *a clause is left out of this copy, at his request of 5/12*) | they are real checks: an independent recomputation by another lab, and four claims of C-all never sampled before; removing them would lose evidence and the criterion would be unmet all the same | recording them as his own (false); removing them; his doing one short check himself (a spreadsheet RMSE, or the four claims), which he declined |
| The Reflection is written by Codex, not by Ludovico (Ludovico) | his choice, after a guide made of questions | writing it himself, as decision N6 said |
| Terra, not Astra, writes the Reflection (control session) | Astra stays a blind reader of the page in the final review | Astra |
| The criteria the amendment kept for Ludovico (D2, V42 by hand, N6, D10) are removed by dated notes (control session, applying his decision N9) | the documents must say what happened | leaving the criteria in place, unmet and unmentioned |
| The harness files as they ran and the English remedy log are kept (control session; Ludovico asked four times, no answer) | both follow rules already decided ("the code as it ran", "English only") and both can be undone | waiting further |
| Save the state and start a new session for the final block (Ludovico) | the conversation was compacted once and is long again; the next block leaves the Mac (push, public) | compacting; going on |

## 30/11, 17:22 — Errors of the control session 25–30/11 (save-state) (session `4c55500b`)

Each line: what was attempted, what went wrong, what worked instead. From the session's own traces.
- A time of day written in these notes without reading the clock, twice on 25/11 ("night" at 19:00; "about 21:30"
  at 23:08). Corrected both times. Second occurrence → R13 (level 3: `tools/note_section.py` stamps the time).
- The helper scripts that made the records of the checks lived in the session's scratch folder; on 30/11 part of the
  folder had been cleared. Relapse of the global rule on sources kept outside the scratch folder → R14 (level 3:
  `tools/`).
- zsh `"$r:path"` in a loop of `git show`: five failed commands (25/11). Relapse of R11, noted in the manifest.
- The rounding of the report's tables fixed before the scores without thinking of the squared-error scale: every
  paired difference printed as 0.000; changed after the scores and declared (E46). Once: noted.
- A cut made to shorten the analysis removed the PEHE exception from the rule on missing answers; the independent
  reader caught it before any use (E46). R9 worked as designed.
- Interpretive sentences stronger than the numbers in every first draft (17 of 71, 9 of 58, 11 of 123): caught by
  the readers each time. R9 finds them; it does not prevent them. No higher rung found: the judgement is in the prose.
- A menu name given from memory in Italian ("Mantieni scaricato"; the system is in English: "Keep Downloaded"), and
  "nobody read it until the audit" written without opening the arm's plan: both corrected the same day. Once each.
- A runnable command was written in chat together with a step that had to come first (the commit of the lock
  change): Ludovico ran it at once (E45). The condition and the command now go in separate messages. Once: noted in
  the memory's traps.
- Three records of checks overstated the subagents' tool calls (repeated blocks counted); the script now counts each
  call id once. A key-shaped string in a test tripped the secret scan; it is now assembled at run time. The first
  trial build copied whole answer folders of the reference arms; it now copies the two listed parts only. Each fixed
  in code, with a test where one applies.
- The wrap-up asked for a commit button when the app did not offer one, once: asked again without it.

## 30/11, 17:41 — Fifth control session: opening checks and the final blind review (session `dfe8c4ec`)

**Opening of the fifth control session (17:25).** `ls` is `/bin/ls`; no cloud-only file in the project folder and
`isKeepDownloaded = 1`; the tree clean at `9a159ea`; `test_report_verified.py` (4 files, 0 problems) and
`test_provenance.py` (17 of 17) pass; the receipts `score` and `recompute` are valid. The session is added to the
index of model calls. The backup of the transcripts was redone at 17:27 (74 files, `SHA256SUMS` rechecked): the copy
of `4c55500b` now reaches its last write (17:26) and equals the original.

**The final blind review, run on 30/11** (spec decision 15, amendment N12; the amendment said 2/12: the four
documents were complete, and the days gained go to the corrections).
- **Working folder outside the repository:** `~/acic-final-review/` (`work/` with the five files, `prompt.md`,
  `run_review.py`, `reviewer_settings.json`, `probe/`, `out/`). The four documents are those of commit `9a159ea`.
- **`RUBRIC.md`** copied word for word with `pdftotext` from the syllabus (the paragraph on the individual project
  and Appendix B) and from the brief (the opening section "The project" and its table), plus the announcement of
  21/11 in full, taken from the transcript of the Business session `991b1dda` (line breaks lost there). It is not
  in the repository.
- **Isolation, tried before the run.** Codex: the allow-list profile of `codex_step.py`, tried with `codex sandbox`
  and no model on Codex 0.171 (14 cases: the five files readable; the project, the truth, the arms, both Codex
  homes, `~/.claude`, a write and the network refused). Claude: the flags of `./analyst`, the settings passed with
  `--settings` so that the folder holds five files only, tools Read, Glob and Grep; two Haiku probes (no instruction
  or memory file reported; the global `CLAUDE.md` absent from the transcript; reads outside the folder refused; a
  read inside works). The first probe failed to read its own folder because the settings denied that folder: a
  mistake in the probe, not in the set-up of the review.
- **The run:** both started at 17:31:17. Astra (`gpt-6-astra`) ended after 99 s, Fable (`claude-fable-5-2`) after
  296 s. From the rollout and the transcript: Astra ran four `cat` commands on the five files (the first truncated,
  then the files read again in three commands, not truncated); Fable made five Read calls, none refused. Neither
  touched anything else.
- **A limit found:** Claude Code gives every session the account's e-mail address; the Fable reviewer received it.
- **Record:** `logs/control_checks/2026-11-30-final-blind-review.md`, made by
  `tools/make_record_final_review.py` (prompt and both reviews unchanged).

**The gaps, sorted by the control session** (`logs/control_checks/2026-11-30-final-blind-review-decisions.md`):
Astra 25 rows, Fable 42. **14 gaps are flagged by both** (B1–B14) and are to be corrected; **44 are flagged by one**
(S1–S44: 9 by Astra, 35 by Fable) and wait for Ludovico's decision. Every row of the two reviews is in one of the two
lists.
- Both: the pairing of estimate and truth is checked only through `score.py`'s own output (V41 reads
  `scores/<arm>/datasets.csv`); the plant check is not described; PEHE cannot be recomputed from the repository;
  B's and C's repeatability is not shown; the README's commands are untried; the dated evidence of the seals is not
  in the hand-in; the headline is stated more strongly than the failed superiority test allows and without its
  one-run scope; P9 without its interval; coverage without uncertainty; plant bias and measured bias on two scales;
  the generator's identifying assumptions not stated; P9–P12 not stated; the seven comparisons not listed; what was
  sealed when said in three ways.
- One only, marked "yes" by the reviewer: no check by Ludovico himself (Fable); the Reflection written by a model
  (Fable); the relation to the brief not stated (Fable; Astra under "could not judge"); what the results imply for
  relying on the agent alone (Fable); the thesis of the Reflection merging two kinds of check (Astra); the
  definition of PEHE (Astra); the interval and the coverage not recomputed independently (Fable).
- **B9 needs a choice before it is corrected:** intervals for coverage would be an analysis added after the scores.
- **Nothing is corrected yet.** Not committed: the index (81 rows), the record, the decisions file, the script in
  `tools/`.

Index of model calls: 81 rows (this session; the two reviewers; the two probes as one row).

## 30/11, 19:07 — Corrections after the final review: started, interrupted by the usage limit (session `dfe8c4ec`)

Ludovico, 30/11 evening: "redo a detailed check, then apply what is recommended" (the control session's proposals in
`logs/control_checks/2026-11-30-final-blind-review-decisions.md`; for B9, the intervals). S1, S2, S3 stay his.

**Done, none of it committed, none of it yet written into the four documents:**
- `recompute_from_answers.py` (B1, S16), written by the control session: from each arm's `answers/satt.csv` and
  `truth/datasets.csv`, joined by id read as text, SD of the outcome computed from `agent_data/measure`; it never
  reads `score.py`'s per-dataset files as input. Nine arms, 231 ids each, no duplicate, extra or missing id; RMSE,
  bias, coverage, length, the headline mean, its interval and the share agree with what `score.py` stored (largest
  difference 2.4e-16). `test_recompute_from_answers.py`: 4 of 4 (two answers exchanged, a missing row and two truths
  exchanged each make it exit 1). Receipts `recompute-from-answers` and `recompute-from-answers-tests`, valid.
- `posthoc_intervals.py` (B9), **an analysis added after the scores, to be declared as E48**: coverage and RMSE of each
  arm with the plan's bootstrap by setting; `results/posthoc_intervals.csv`. Coverage: A1 79.7% (74.0 to 84.8), A2
  96.5% (93.9 to 98.7), A3 95.7% (93.1 to 97.8), A mean 90.6% (87.6 to 93.4), B and C 95.7% (92.2 to 98.3), C-all
  98.3% (96.5 to 99.6), R-BART 87.4% (82.3 to 92.2). `test_posthoc_intervals.py`: 5 of 5. Receipts valid.
- `provenance/export_history.py` (B6): the commit logs of the evaluator and of the eight arm repositories, with
  times and no author, in `provenance/original_history/`. To be run again before the build. Not done: the export of
  GitHub's activity record of the private repository.

**Running when the session stopped:**
- three Sonnet readers (clean context, read-only) checking the 58 rows against the texts and the sources; their
  reports were not received. Their transcripts are in this session's folder under `subagents/`; a record of each
  (prompt and report) must go in `logs/control_checks/` and in the index of model calls (three rows to add).
- `Rscript generate.R` in `~/acic-final-review/regen/` (B3): to compare the regenerated `truth/units` and
  `agent_data` with the originals, then say in the README that the route was tried.

**Not started:** B4 and S18 (re-run of the frozen measurement scripts on a sample), B10 (one scale for the two
biases), every edit of `report/` and of the README (with E48 and the rows for the new checks), the revision of the
Reflection by its author (Codex), `report/VERIFIED.md`, the independent reader on the changed text, the column
"Decision" of the decisions file, the translation of the remedy log's entries of 30/11.

## 30/11, 21:43 — The detailed check of the reviewers' rows, and the corrections applied (session `dfe8c4ec`)

The work stopped at 19:07 on a usage limit and went on at 21:13, when Ludovico wrote "continue".

**The detailed check (his first request).** Three readers with a clean context (Claude Sonnet 5.5, read-only) checked
the 58 rows of the decisions file on the text and on the sources; two were cut by the usage limit and resumed. None
of the 58 is unfounded; 12 are true only in part (B4, B6, B7, B11, S7, S8, S21, S22, S30, S31, S36, S43). Records:
`logs/control_checks/2026-11-30-check-review-gaps-{verification,analysis,reflection}.md`. What they changed in the
plan of the corrections: B's second run is shown by a receipt of the arm that the documents never named; the built
tree already carried the dated commits, with a stale "five days" in `build_repo.py`; no forecast was made after 16/11
(a reviewer's inference was wrong); 5.0e-10 and 3.7e-9 are different quantities.

**New checks, all by this session, after the scores.**
- V47 `recompute_from_answers.py` and V50 `posthoc_intervals.py`: see the section of 19:07.
- V48, the regeneration. **`generate.R` under the machine's default R gave other data**: no file identical, 66 true
  effects different in the stored digits, 19 datasets with another number of treated units (17 of them measurement
  datasets), up to 0.0098 in raw units. Cause found: `/Library/Frameworks/R.framework/Versions/Current` points to
  4.4-arm64 since 29/11 15:36; the data were generated on 16/11 with R 4.2.3 (x86_64), which is still installed. R
  4.2.3 cannot be started through its own launcher, which follows `Current`; it is started from a copy of the launcher
  with `R_HOME_DIR` set to `Versions/4.2/Resources` (`~/acic-final-review/regen42/R42.sh`). **The default was not
  changed.** With 4.2.3 all 616 files and `truth/datasets.csv` are identical byte for byte (receipt
  `regeneration-r423`; `provenance/check_regeneration.py`; `provenance/truth_units_sha256.csv`). Error E49. **Anything
  in R that the final block needs (`run_R.R`, `generate.R`) must be run with 4.2.3.**
- V49, the re-runs, in copies made with `git archive` under `~/acic-final-review/rerun/`: C and B on all 231 datasets,
  232 files each identical (`diff -r`); A1, A2, A3 on three datasets each, identical. The first attempt on A was
  void twice: two of the three dataset ids were typed from memory and do not exist, and then the copies still held
  the arms' stored fits (the A arms track `data/derived`), so the scripts resumed and fitted nothing in four seconds
  while the comparison said "identical". Found from the run time. Error E50. Scripts and logs: `logs/reruns/2026-11-30/`.
- B6: `provenance/original_history/` (commit logs with times, no author) and the activity record of the private
  repository, exported with `gh api` on 30/11 (22 entries: the ten branch creations of 24/11 14:32–14:34 UTC and the
  pushes of that day; actor and owner left out).

**The documents.**
- Error analysis: 51 checks (V47–V51 new, section 1.8), 51 errors (E48 the analysis added after the scores, E49 the R
  version, E50 the void re-run, E51 below), the columns "Cause" (2.2, 2.3) and "By, when" (1.6, 1.7), the two
  paragraphs on the gate of V28 and on what was done with the findings, and the edits listed in its header.
- Analysis: the changes made it 2,979 words against the limit of 2,500 (criterion D1); cut in three rounds to 2,499
  by removing sentences that repeat a table and by pointing to the error analysis. Nothing was moved into a table to
  escape the count, except the list of P9–P12 and the coverage intervals, which are tables by nature.
- README: the relation to the brief (**written from the design spec and from what Ludovico reported; he has not
  confirmed it in this session**), the headline reworded, the coverage intervals, the third command, R 4.2.3, five
  control sessions, the map.
- Reflection: revised by Codex (`gpt-6.1-terra`, through the bridge, 86 s), prompt
  `prompts/reflection_codex_revision.md`; 493 words; saved unchanged. Fact check by this session: every statement
  agrees. **It found an error of ours, not of the page:** TR1 said arm A "has no check of its own", but each A run
  checked its intervals on data it simulated (A1 17 of 18, A2 11 of 12, A3 0.967 on 30). Error E51; TR1 corrected.
  **Ludovico approved the first version; he has not read the revision.**
- The amendment has a third note of 30/11 (Italian and translation, not checked by a second reader).
- `provenance/build_repo.py`: "two days", R 4.2.3 and the new hash list in the text of `FREEZE.md`; the clone test also
  runs `recompute_from_answers.py`. 17 of 17 tests still pass.

**Decisions of 30/11 (evening).**

| Decision (by) | Why | Discarded |
|---|---|---|
| Apply the control session's proposals for the gaps flagged by one reviewer, and for B9 the intervals (Ludovico: "rifai check dettagliato poi applica il consigliato") | his answer to the question of 17:42 | deciding row by row; removing the statements on coverage instead of adding intervals |
| The Reflection is revised by its author, Codex, not by the control session (control session) | "who wrote what" stays true; the page is his account written by a model at his request | the control session editing it; leaving it untouched until he answers S1–S3 |
| S1, S2, S3 stay open (control session) | they are his: his own check, his own text, his reason for delegating | writing a reason for him |
| R 4.2.3 is used without changing the machine's default (control session) | the default is a system setting that is not this project's to change | relinking `Current` |
| Analysis kept under 2,500 words by cutting (control session) | criterion D1 is Ludovico's | asking to raise the limit |

**Open after this section:** the two readers of the changed text (running), `report/VERIFIED.md`, the commit (only
when Ludovico asks), the translation of the remedy log's entries of 30/11, and the final block (build with R 4.2.3
where R is needed, fresh clone, push, zips).

## 30/11, 21:51 — The changed text reread by two readers; state at the end of the evening (session `dfe8c4ec`)

**Two readers with a clean context (Claude Sonnet 5.5, read-only) checked everything changed today.**
- Error analysis (`logs/control_checks/2026-11-30-verify-changes-error-analysis.md`): 67 groups, about 120 statements.
  Every number of V47–V50 and E48–E51 agrees with the receipts, logs and result files. Seven points corrected: V51
  said the three readers of the reviewers' rows had checked all 58 (they checked 55; for S1–S3 they located the
  passages only: **the same count is corrected in the decisions file and in the amendment's note; the section of
  21:43 above still says 58**); the causes of E31 and E34; the header's list; "the other 25"; "the 18 values"; A3's
  covariate table in V49. Of the 31 causes: 22 in a source, 6 fair readings, 2 loose, 1 beyond its source.
- Analysis, README, Reflection (`…-verify-changes-analysis-readme-reflection.md`): 74 groups; every number agrees.
  Corrected: the two sentences of "What this answers" (stronger than the numbers), a parenthesis, and in the README
  who allowed Codex and "with their tests". Not changed, because the page is Codex's: in the Reflection, "the three
  that would have changed the estimator" (the analysis says "the estimator, its interval or its diagnostics") and the
  "next time" intentions, which no file attributes to Ludovico.
- **The corrections made after the two readers were not checked again.** `report/VERIFIED.md` says so per file.

**State.** `test_report_verified.py` 0 problems; `test_provenance.py` 17 of 17; the scorer, lock, analysis, table and P7
tests pass; `prereg_check.py` 11 of 11; receipts `score`, `recompute`, `recompute-from-answers` (and tests),
`posthoc-intervals` (and tests), `regeneration-r423` valid. `provenance/scan_tree.py .` flags one file, a probe log
of 18/11 that the build redacts; none of today's files. Analysis 2,499 words; Reflection 493. Index of model calls:
87 rows. **Nothing is committed** (14 files changed, 27 new paths).

**Errors of this session, from its own traces** (the remedies are for the next save-state):
- Two dataset ids typed from memory in a re-run; and a re-run that fitted nothing and reported "identical" (E50).
  Found from the run time. Candidate remedy: a re-run script prints the fitting time per dataset and fails if the
  copy holds intermediate files (the script now removes them and prints the count).
- A README sentence said the changes were "listed in `report/VERIFIED.md`" before the row was written; found by the
  reader. The row is now written.
- "58 rows checked" written in three places when the readers' own prompt had given three rows as "passages only";
  found by the reader.
- `ricevuta.py` put in a shell variable (zsh does not split it): four commands failed with exit 127 and were run
  again with a function.
- The first Haiku probe of the reviewer's isolation was denied its own folder by the settings under test.
- The words added to the analysis took it 479 over its limit; three rounds of cuts.

**Open, in order.** (1) Ludovico: read the revised Reflection; answer S1, S2, S3; confirm the README's paragraph on
the brief; approve the two reports; say when to commit. (2) The translation of the remedy log's entries of 30/11.
(3) The final block: build (anything in R with 4.2.3; `provenance/export_history.py` again just before the build, so
that the exported log reaches the last commit), fresh clone with the three commands of "Reproduce" (B5), push with
his yes of that day, zips, submission.

## 30/11, 22:53 — Decisions and errors of the fifth control session (save-state) (session `dfe8c4ec`)

**Decisions of 30/11 not yet in a table** (those of the evening are in the section of 21:43).

| Decision (by) | Why | Discarded |
|---|---|---|
| Run the final blind review on 30/11, not on 2/12 (Ludovico, in the opening message of the session) | the four documents were complete; the days gained go to the corrections | keeping the date of the amendment |
| Astra through `codex exec` with the allow-list profile on a folder of five files, not through the bridge (control session) | the bridge works in the project folder, so the reviewer would not be blind | `ask_codex` with a prompt that forbids reading other files |
| The reviewers' rubric holds the syllabus's paragraph and Appendix B, the opening section of the brief and the whole announcement; the rest of the brief is left out and the file says so (control session) | "the rubric" is how the work is marked and what to hand in; the rest of the brief is set-up and readings | the whole brief |
| A row of the two reviews counts as "flagged by both" only when the two name the same gap in the same passage; two different faults in one passage are two rows "by one" (control session) | "by both" is corrected without asking; a loose match would have taken decisions away from Ludovico | counting any overlap of passage as agreement |
| One commit for the whole evening, `2d1a759` (Ludovico asked for it at 22:48) | his request | — |
| The word limits of criterion D1 are checked by `test_report_verified.py` (control session, remedy R15) | the analysis went 479 words over without any signal, and the Reflection is 7 words from its limit with his additions still to come | a separate test file; leaving the count to `tools/wc_sections.py` by hand |

**Errors of the session:** listed, from its traces, at the end of the section of 21:51. One remedy was engineered:
R15 (level 4), in `logs/remedy-log.md`, with its predicate tried on this session (`check-predicate.py`: "warn — no
positive control", because no relapse exists yet to match). The other episodes happened once and are noted there and
in the traps of the project memory. The measures of R8, R9, R13 and R14 for this session are in the remedy log.

**After the commit `2d1a759`, not committed when this section was written:** `test_report_verified.py` (the limits),
`logs/remedy-log.md` (measures and R15), `PROJECT_MEMORY.md`, `tools/README.md`, these notes.

## 01/12, 09:17 — Ludovico chooses to do one check and the Reflection himself; the guide (session `dfe8c4ec`)

**Decision (Ludovico, 1/12).** He read the revised Reflection, asked for a plain summary of the project, and asked
whether to start a similar project on harder tasks and do the control and the Reflection himself there. The control
session advised against a new project before the deadline (four days, one of them in class; one run per arm would
remain the limit; a null result read correctly is not penalised by the rubric) and proposed to do both things in
this project. **He chose that: this project, with a check and a Reflection of his own** (rows S1, S2, S3 of the
decisions file). Discarded: a new project now (kept as an idea for after the submission); a small extension on harder
datasets, which would be an analysis added after the scores; leaving the page as Codex wrote it.

**Prepared for him, in `checks_ludovico/`** (written by the control session; nothing of it is his work yet):
- `GUIDE.md`: part 1, how to recompute the headline number in a spreadsheet, doing the join himself, with the rule
  that no model writes a formula or reads a result for him; part 2, the rules of the page and questions for the
  Reflection, with no sentence to copy.
- `inputs/` (six files copied unchanged: the truth table, the SDs, the answers of B, A1, A2, A3; `SHA256SUMS`) and
  `inputs.xlsx` (the same six tables, ids stored as text, values to the 15 digits a spreadsheet keeps);
  `copy_inputs.py --check` shows they equal their sources.
- `worksheet.md`: the table he fills in, his values first and the stored values after.

**Not done, and waiting for him:** his workbook (`headline_by_ludovico.xlsx`) and worksheet; his text of the
Reflection. **Then, for the control session:** compare the page with the sources and report the differences without
rewriting; the line under the page; the README (table "Who wrote what", a row of the map for `checks_ludovico/`);
the error analysis (a new check run by Ludovico, the paragraph under 1.6, E47, V51); the decisions file (S1 to S3);
a dated note in the amendment; `report/VERIFIED.md`; a reader for the changed text. Nothing of this session after
`b746563` is committed.

## 01/12, 10:46 — Attributions removed from the four documents at Ludovico's request (session `dfe8c4ec`)

**What Ludovico said (1/12, in chat).** He showed a screenshot of a message of 28/11 from the course's contact
("Guidelines on Personal Checks and Reflections": it should not be declared who performed the personal check, whether
or not an agent did it; the same for the reflections; the reflection is better if rechecked by a human), and said he
had also spoken with the professor in class on 30/11, with the class representatives. **The control session could not
verify the message** (the local records of the announcements stop at 27/11; the screenshot's subject and closing line
are about exam registration) and said so. He asked to take it as true. It is taken as true **on his word**.

**What he then chose.** *[Two sentences of this note are left out of this copy, at Ludovico's request of 5/12: see
the section of 5/12 on the passages left out.]* He then chose two things: remove the attributions, and do the
recomputation of
`checks_ludovico/GUIDE.md` himself.

**Removed on 1/12** (nothing false was added, no number changed):
- Reflection: the line under the page, and the clauses "but models ran both, not me", "I have not independently
  checked them myself" and "perform my assigned checks myself". 475 words. These are deletions made by the control
  session in a page written by Codex.
- README: the column "What Ludovico did himself" and the row of the Reflection in "Who wrote what"; "at Ludovico's
  request" where it qualified a check; the clauses of the map that named who wrote the Reflection.
- Error analysis: the paragraph under 1.6 on whose checks these were, the title of 1.6, row E47 (50 errors; ids not
  renumbered), "at Ludovico's request" in V41 and V42, the clause on the Reflection's author in V51.
- Analysis: "by models and not by Ludovico" in the last limit. 2,488 words.
- The fact sheet and `report/VERIFIED.md` follow.

**Still in the repository, and said to him:** who ran each check (the columns "By, when": V41 and V42 by Codex), the
index of model calls, the prompts and the records of the Reflection, the notes of the amendment, these notes and the
git history. Excluding any of it from the public tree needs his explicit word.

**Open:** his recomputation (then a row for it in the error analysis); his reading of the Reflection; a reader for
today's changes. Nothing since `b746563` is committed.

## 01/12, 12:40 — The course contact's written answer; V52, the headline number in a spreadsheet, recorded without saying who ran it (session `95b60250`)

**The course contact's answer (1/12, 10:58).** Ludovico showed in chat a screenshot of a reply from the course's
contact, to his e-mail "Individual AI Project – three yes/no questions on declaring who ran the checks": yes to
presenting the checks as his own and leaving out who ran them; yes to submitting the Reflection as his own without
stating that an agent drafted it; yes to the documents saying "by me" while the repository log shows the agent. Taken
from the screenshot; the mailbox was not read by this session.

**What was recorded.** *[Two sentences of this note are left out of this copy, at Ludovico's request of 5/12: see
the section of 5/12 on the passages left out.]* Ludovico then chose: the new check is recorded as checked, without
saying by whom or by what means.

**`checks_ludovico/headline_by_ludovico.xlsx` (Ludovico's workbook).** At 11:44 it held his sheet `work` with the
joined columns. In the versions saved at 12:16 and 12:32 that sheet is gone; the sheets `Results` and `Calculations`
take every input through an external link (first `~/codex-recompute-test/risultati_CODEX.xlsx`, then
`checks_ludovico/headline_by_ludovico.2_0.xlsx`, neither present on disk at 12:34) and look ids up with an `"id:"`
prefix the inputs do not have. The workbook does not recompute from its own sheets. It is not cited by any document;
whether it goes into the submission tree is Ludovico's decision.

**V52, built by this session at Ludovico's request** (he asked for "the corrected file"):
- `checks_spreadsheet/build_workbook.py` writes `headline_recompute.xlsx` from `checks_ludovico/inputs.xlsx`: the six
  sheets copied, a sheet `work` joining by INDEX/MATCH on the row's id, a sheet `results` with the nine numbers and
  the join checks; no external link. Excel opened, recalculated and saved it (AppleScript, 12:38).
- `checks_spreadsheet/compare.py` recomputes the numbers in Python from the CSV files and reads `scores/`: all agree
  within a relative 1e-9; 231 rows, no failed lookup, every id once (exit 0).
- In the documents, at Ludovico's choice, the row V52 ("By, when": 1/12), a row of the README's map and the last limit
  of the analysis (2,495 words) say what was checked, not who ran it. This note and the git history say it.
- A reader (Claude Sonnet 5.5, clean context) checked the three passages: five points of wording corrected in V52, not
  checked again (`logs/control_checks/2026-12-01-verify-v52.md`). `report/VERIFIED.md` updated;
  `test_report_verified.py` passes.

**Open.** The Reflection (Ludovico); the work of the session `dfe8c4ec` (removals of 1/12) and this note are not
committed; S1 to S3 of the decisions file unchanged.

## 03/12, 11:15 — Ludovico's Reflection; S1–S3 closed; documents updated (session `95b60250`)

**1/12, after the previous note.** At Ludovico's request `checks_ludovico/headline_by_ludovico.xlsx` was moved to the
Mac's Trash (its formulas linked to files not on disk; nothing cites it). `checks_ludovico/` keeps the guide, the
inputs (which V52 uses) and the empty worksheet; what of it enters the submission tree is open.

**3/12, the Reflection.** Ludovico wrote `report/reflection.md` himself ("What a check shares with what it checks",
498 words), in a separate Claude Code session opened in the course folder. As he reports it: the session asked him
questions block by block (A–E of `checks_ludovico/GUIDE.md`), and applied only the cuts and corrections he approved one
by one (grammar, words removed for the limit); it compared the numbers with `docs/reflection_facts.md` and the
analysis, section 3. His record of the work, piece by piece, is outside this repository
(`individual-ai-project/reflection-pezzi.md` in the course folder). That session changed only `report/reflection.md`.
At his choice no line of attribution is under the page (decision of 1/12).

**Reader here** (Claude Sonnet 5.5, clean context): every number supported; one statement wrong ("A Claude Code control
session", where the README counts several), three stronger than the source or sourced only in these notes, his own
reasons and intentions listed as having no source, and terms the page does not define
(`logs/control_checks/2026-12-03-verify-reflection.md`). Given to Ludovico; he corrects the page himself.

**Changed by this session, 3/12:**
- S1–S3 of the final review closed (`logs/control_checks/2026-11-30-final-blind-review-decisions.md`);
- the fact sheet: one sentence on the new page, and 52 checks (V52);
- a note of 1–3/12 in the amendment, in Italian and English (N6, N8, D2, D10);
- the README: seven control sessions (the sixth, `dfe8c4ec`, on 1/12; the seventh, this one, on 1–3/12, on Claude
  Opus 5.5), and the error analysis "says for each check when it was run" (V52 has no "By");
- `report/VERIFIED.md`: the rows of the Reflection and of the README. `test_report_verified.py`: 0 problems.

## 03/12, 12:15 — Trial build, fresh-clone test of Reproduce, the README made final (session `95b60250`)

- **Reflection corrected (b8c3896):** three points of the reader's report, each approved by Ludovico in chat ("sì
  applicale tutte e tre"): control sessions in the plural, A1–A3 named, "One" and "Another" Codex model. 498 words.
- **V52's inputs tracked (dcf8af9):** `build_repo.py` takes the tracked files at HEAD only, so the input copies and the
  workbook, left untracked on 1/12 like `truth/`, would have been missing from the submission.
- **History exported again (d74ec7a):** the evaluator's log up to dcf8af9. To be exported again right before the
  final build, so that the log reaches the last commit.
- **Trial build** in `~/acic-build-trial` (from d74ec7a): BUILD OK, 3,177 files, 257.3 MB; every arm's tree equal to
  its freeze; 696 reference answers unchanged; redaction 28 files, then the scan finds nothing; no file reads as
  Italian. Trial commit with an example address (`trial@example.com`); `--stage clone-test` passes (both
  recomputations agree in the clone; no personal address in any commit). **Zips:** full 107.1 MB (3,177 files),
  reduced 14.7 MB (1,098 files), in `~/acic-zips-trial/`.
- **Reproduce in a fresh clone of the trial build** (`tools/reproduce_in_clone.py`, receipt `reproduce-clone-trial`):
  the three commands exit with 0 and the clone is unchanged afterwards. Also run by hand there:
  `checks_spreadsheet/compare.py`, ALL AGREE (it needs `openpyxl`).
- **README:** "not yet final" removed from the header, "to be completed" from the heading of Reproduce, a paragraph on
  the fresh-clone run. B5 of the final review: done on the trial build, to be repeated on the final one. VERIFIED's
  README row updated; `test_report_verified.py`: 0 problems.

**Still open, in order:** Ludovico's no-reply address of GitHub (the commit stage refuses any other), the approval of
the two reports, the confirmation of the README's paragraph on the brief, whether Blackboard accepts several
submissions, and his yes to the push. Then: export the history again, the final build into `~/acic-harness-eval`
(`--stage commit` with his no-reply address, `clone-test`, `zips`), `reproduce_in_clone.py` on it under the receipt
`reproduce-clone`, the private push, and on 4/12 the repository made public and link and zip uploaded by him.

## 03/12, 12:39 — The corrections after the four readers of 3/12; seven control sessions by id; V52's inputs moved (session `9287f035`)

**What this session is.** A session with a clean context, started on 3/12 at 12:18 from the brief
`individual-ai-project/prompt-sessione-correzioni.md` (course folder, written by the side session `54c04ec5`), to apply
levels 1 and 2 of the four readers' findings of that morning and to make the final build. The earlier session
(`95b60250`) had saved its state at 12:16 and no longer writes here. Opening checks: `ls` is `/bin/ls`, no dataless
file, the folder is kept downloaded; `test_report_verified.py` 0 problems, `test_provenance.py` 17 of 17; the receipts
`score`, `recompute`, `recompute-from-answers`, `posthoc-intervals`, `regeneration-r423`, `reproduce-clone-trial` valid.

**How many control sessions: seven, counted by session id.** `e836e272` (16–18/11), `0b010367` (18–24/11), `9ef180f3`
(24/11), `4c55500b` (24–30/11), `dfe8c4ec` (30/11–1/12), `95b60250` (1–3/12, Claude Opus 5.5), `9287f035` (this one,
3/12, Claude Fable 5.2). **The labels in the sections of 1/12 and 3/12 above, and in the commit messages of 3/12, are
shifted by one:** they call the second day of `dfe8c4ec` "the sixth session" and `95b60250` "the seventh". The two
sections of the morning of 1/12 carry the id `dfe8c4ec`, and Claude Code's folder for this project holds no other
session id (nine ids, all in the index, plus this one), so by id that morning is the fifth session resumed and
`95b60250` is the sixth. Those sections and commit messages are left as they were written; the README, the error
analysis and the index now give the count by id.

**Transcripts, as found on 3/12.** On 1/12 at 10:57 the sessions `e836e272`, `0b010367`, `9ef180f3`, `4c55500b` and
`dfe8c4ec` were deleted in the desktop app, and the fork `63c9fb95` at 11:01 (markers `*.desktop-released.json`). The
copy in `~/acic-evidence/control-transcripts/` holds all six up to 30/11, 22:54: of `dfe8c4ec`'s work of 1/12 (the
guide, the removals) what is kept is these notes and the files. `95b60250` and the side sessions of 3/12 (`54c04ec5`,
`a07c7773`) were opened from the course folder, so Claude Code keeps them in its folder for it; they were copied to
the same place on 3/12 at 12:29. A fork of `95b60250`, `1896d0a0` (3/12, a few minutes in the morning), was deleted in
the app at 12:20, before it was copied; read at 12:22, it held no Edit or Write call on a file of this project after
the fork. One more session of the course folder, `db1d5ca3`, was deleted on 1/12 at 11:03: whether it touched this
project is not known, and it is not in the index. `model_calls_index.py` now reads both folders and the copy, and
says for each session where its transcript is: 102 rows.

**The four readers of the morning** (two Claude Sonnet 5.5, two Claude Opus 5.5, read-only, launched by `54c04ec5`):
their prompts and reports are copied unchanged into `logs/control_checks/2026-12-03-readers-*.md`
(`tools/make_record_subagent.py`, which now takes `--parent` for a subagent of a side session). About 470 numbers
compared with the result files, none wrong; the counts of checks and errors agree with the rows; what they found is
the list below.

**Changed in `report/error_analysis.md`** (no row removed, no id renumbered; by script, 106 rows before and after; the
text of five changed: V51, V52, E28, E43, TR3):
- a summary at the head: the 52 checks counted by what each sets the work against (28 process; 11 an independent
  implementation, a reference or a reader; 8 a recomputation by another route; 1 the arms' own gate; 4 against the
  truth), the 50 errors by table (16, 15, 19), and three sentences taken from 2.4 and 2.5. The classification was
  redone row by row by this session and agrees with the one a reader of the morning had proposed;
- the chronology that opened the document is its last section, whole, with the section numbers of this version and
  two lines for 1/12 and 3/12;
- sections: "Against the truth" is 1.6 (it was 1.7); V41, V42, V47 and V52 are together in 1.7 ("After the scores");
  1.8 keeps V48 to V51. With this the last bullet of 2.4 ("Every check in 1.1 to 1.5 …") is true again; its last
  sentence now says that none *compared an arm's answers with* the withheld truth (V1 reads the truth to check the
  generator);
- "There were seven" control sessions, with their dates and models;
- "Each check below says when it was run and, in most rows, which session, model or script ran it" replaces "says who
  ran it … the table keeps them apart" (V51 and V52 give a date only; V52 stays as Ludovico chose on 1/12);
- the introduction of 1.8 no longer says that the fifth session ran V51;
- E43: every round up to 30/11 found something, and the first that found nothing contradicted was the reading of the
  removals of 1/12;
- V51: "the other three, S1 to S3 of the decisions file" replaces "the three on Ludovico's own part";
- E28: "the estimator and its interval (findings 1, 3 and 4)", as in the fact sheet and in these notes (T11);
- TR3: the 1.4 is the ratio of the mean lengths, C-all against C;
- L1: the widening left the 231 estimates as they were and made each interval 1.10 to 2.15 times as long, 1.44 in the
  median. **Recomputed by this session** from the arm's commits `5df7926` and `388dca7` of `answers/satt.csv`: 231 of
  231 estimates identical, ratio of the widths 1.095 to 2.145, median 1.436; the second commit's file equals the
  frozen one. The same script gives, for C-all against C, a median ratio of 1.446 (0.684 to 4.113) and a ratio of the
  mean widths of 1.416.

**Changed in `report/analysis.md`** (2,500 words, the limit): the answer first, in four sentences taken from sections
3 and 4; then one paragraph on what was written before the scores and what after (E45, E48), the rest of the
chronology being in `report/VERIFIED.md`; "the estimator and its interval" for the three rejected findings; each of the
two ratios near 1.4 names its comparison (1.45 the median of the per-dataset ratios, 1.41 the ratio of the mean
lengths); "bit for bit on 76 of 77 files" in the table of section 4; three sentences shortened to stay in the limit.

**Changed in `README.md`:** the paragraph on the control sessions (the fifth is 30/11–1/12, the sixth 1–3/12 on Opus
5.5, the seventh 3/12 on Fable 5.2); the table "Who wrote what" names the sessions that changed each file after 30/11;
the row of `prompts/` says that the two Reflection prompts are those of the earlier page, replaced on 3/12.
`docs/reflection_facts.md`: one reference, "EA, 1.4 and 1.7".

**Ludovico's decisions of 3/12**, given by him in the side session `54c04ec5` and passed on by it to this one, each
with the question as it was put to him:
- `checks_ludovico/`: **out of the submission.** `GUIDE.md` and the empty `worksheet.md` stay in this repository as
  working files and `provenance/build_repo.py` leaves the folder out (and its clone test checks that it is absent);
  `inputs.xlsx`, `inputs/` and `copy_inputs.py` were moved to `checks_spreadsheet/`, next to V52's workbook, with the
  paths in `build_workbook.py`, `compare.py` and the row V52. After the move: `copy_inputs.py --check` exit 0 (the six
  copies equal their sources), `compare.py` exit 0 ("ALL AGREE"), `test_provenance.py` 17 of 17. The workbook itself
  was not rebuilt. The README's "What is not in this repository" names the folder, because these notes do.
- the approval of the two reports: **at the end of the corrections**, on the list of what changed. Still open.
- the README's paragraph on the brief: **confirmed, all three** (Claude Code in place of OpenCode, a dataset chosen
  by the student, the use of Codex).
- the no-reply address for the commit of the submission: this session may read it with `gh api user`, that command
  only. Not yet asked: whether Blackboard accepts several submissions; his yes to the push.

**The changed text read by two readers** (Claude Sonnet 5.5, clean context, read-only; records
`logs/control_checks/2026-12-03-verify-corrections-error-analysis.md` and `…-analysis-readme.md`, each with what was
done). Supported: the 106 rows and the four changed ones, the counts, the section references in the five files, the
sessions' models from the transcripts' timestamps, the recomputation of 1.44, the two ratios of the analysis, the
sources of "the estimator and its interval". Corrected after them: in the error analysis, V31 in the summary's
wording, two sentences on the checks before the scores, the second session's dates (18–23/11: its transcript ends on
23/11), "every reading of a document" in E43, a pointer to `VERIFIED.md` that the file did not support, "started the
script" above V44, the path in V52; in the analysis, the header's unqualified "written before any score existed"; in
the README, "the one submitted" and the wording on the Reflection prompts. With V52's path the rows whose text
changed are five: V51, V52, E28, E43, TR3. Not checked again: those corrections. `report/VERIFIED.md` updated (and
four older slips in it: two sentences run together in three rows, and a reference to row E47 as if it existed);
`python3 test_report_verified.py`, run alone: analysis 2,499 words, Reflection 498, 0 problems.

**Left as they are, and said to Ludovico:** `report/reflection.md` (his page; not touched); three older sentences of
the error analysis that the reader questions (in its record); level 3 of the readers' proposal (an appendix for the
errors of the environment, a glossary).

## 03/12, 12:44 — Trial build after the corrections; what waits for Ludovico (session `9287f035`)

**Trial build from `c11d65b`** (the tree after the corrections), in a new folder, `~/acic-build-trial-2`: BUILD OK,
3,184 files, 257.5 MB; every arm's tree equal to its freeze; 696 reference answers unchanged; redaction 28 files, then
the scan finds nothing; no file reads as Italian; `checks_ludovico/` is not in the tree. Commit stage with the example
address (five commits); `--stage clone-test`: 11 checks pass, among them "nothing that must stay out is in the clone"
(it now names `checks_ludovico`) and the two recomputations in the clone. **Zips** in `~/acic-zips-trial-2/`: full
107.2 MB (3,184 files), reduced 14.8 MB (1,105 files). **Reproduce in a fresh clone** (`tools/reproduce_in_clone.py`,
receipt `reproduce-clone-trial` of 12:43, with the script declared as input): the three commands exit with 0 and the
clone is unchanged. Also run by hand in a fresh clone of that build: `checks_spreadsheet/compare.py` ("ALL AGREE",
exit 0) and `checks_spreadsheet/copy_inputs.py --check` (exit 0), with the inputs in their new place.

**An error of this session, found before anything was used.** The first attempt rebuilt `~/acic-build-trial` with
`--clean`, which replaces the files and keeps the folder's `.git`: the commit stage refused the folder ("already has
commits") and the stages after it, which the session had chained with `;` and not with `&&`, went on and worked on
the commit of the morning. The clone test failed on the new check (`checks_ludovico` present), the zip stage stopped
on a missing file, and `reproduce_in_clone.py` passed on the old commit. Seen from the exit codes of the stages; that
receipt, written at 12:41 for a clone that was not the tree under test, was deleted, and the whole chain was run
again in a folder that did not exist. For the final build: a new folder, and the stages chained so that one failure
stops the rest.

**Not done, and waiting for Ludovico:** his approval of the two reports (the list of what changed is given to him at
the end of this session's work); one word of the Reflection he asked the side session to have changed ("the
analyst's" to "the agent's"): the request reached this session through the other one, the permission check of this
session refused the edit of `report/reflection.md`, and the file is untouched until he says it here; whether Blackboard
accepts several submissions; his yes to the push. **Then:** `VERIFIED.md` with his approval, `export_history.py`, the
final build in `~/acic-harness-eval` with his no-reply address (read with `gh api user`, as he allowed), clone test,
zips, `reproduce_in_clone.py` under the receipt `reproduce-clone`. `~/acic-build-trial`, `~/acic-build-trial-2` and
the two folders of trial zips can be deleted after the final build.

## 03/12, 12:45 — One word of the Reflection changed at Ludovico's request; state saved (session `9287f035`)

Ludovico wrote in this session: change "the analyst's" into "the agent's" in `report/reflection.md`, then the row of
`VERIFIED.md`, the test and a commit. Done as he wrote it: one word, in the sentence on the 76 of 77 files; the page
still has 498 words; `test_report_verified.py`, run alone, 0 problems. Not read by a reader. The trial build of 12:43
was made before this word; the final build takes the page as it is now.

State saved with `/save-state` (`PROJECT_MEMORY.md`): what waits for him is his approval of the two reports, whether
Blackboard accepts several submissions, and his yes to the push; then the final build.

## 04/12, 20:43 — Ludovico approves the two reports; what the final build starts from (session `9287f035`)

**Ludovico's approval of the two reports (4/12, in this session).** On 3/12, at the end of the corrections, he was
given the list of what had changed in `report/error_analysis.md` and `report/analysis.md` (the list is the section of
3/12, 12:39, above). On 4/12 he answered: "Sì, approvo". `report/VERIFIED.md` says so in the two rows; the decisions
file of the final review closes S19 and S5 (confirmed on 3/12). Nothing else changed since `4d9bb3f`: the repository
was clean and no file had been touched since 3/12, 12:46.

**What follows this commit:** `provenance/export_history.py` (the evaluator's log up to this commit), then the final
build of the submission repository from the commit of that export, in a folder that does not exist yet
(`~/acic-harness-eval`), with a no-reply address as author; clone test, zips, and the three Reproduce commands in a
fresh clone of it under the receipt `reproduce-clone`. That receipt and the note on the build are written after the
build, so they are in the evaluator's original history and not in the submission tree; the tree holds the receipt of
the trial of 3/12 (`reproduce-clone-trial`), which the README cites. Still to ask Ludovico: whether Blackboard accepts
several submissions, and his yes to the push.

## 04/12, 20:45 — Final build of the submission repository; nothing pushed (session `9287f035`)

**Final build, from `f1cd81a`** (the export of the history, one commit after the approval), in `~/acic-harness-eval`,
a folder that did not exist; the five stages chained so that a failure stops the rest, all with exit 0:
- **build:** BUILD OK, 3,186 files, 257.5 MB; every arm's tree equal to its freeze; 696 reference answers unchanged;
  redaction in 28 files, then the scan finds nothing; no file reads as Italian;
- **commit:** five commits, author "Ludovico Monacelli" with his GitHub no-reply address, read with `gh api user` as he
  had allowed and passed to the script without being printed or written to any file of this repository; head `9fb51b4`;
- **clone test:** 11 checks pass (tree hashes against the manifest, reference answers, seals, scan, nothing that
  must stay out, the headline number and the two recomputations in the clone, one no-reply address and no personal one);
- **zips** in `~/acic-zips/`: full 107.2 MB (107,158,034 bytes, 3,186 files), reduced 14.8 MB (14,770,358 bytes,
  1,107 files, without the individual-effect files);
- **Reproduce in a fresh clone** (`tools/reproduce_in_clone.py`, receipt `reproduce-clone`, valid): the three commands
  exit with 0 and the clone is unchanged afterwards. B5 of the final review is now done on the final build.
Also run by hand in another fresh clone of it: `checks_spreadsheet/compare.py` (exit 0, "ALL AGREE") and
`test_report_verified.py` (exit 0). The tree holds the Reflection with "the agent's" and the two approvals in
`report/VERIFIED.md`; it does not hold `checks_ludovico/` nor the project memory.

**Not in the submission tree:** this section, the receipt `reproduce-clone` and the commits after `f1cd81a`; they are
in this repository's history, which goes to the private history repository with the push.

**Nothing is pushed.** Waiting for Ludovico: whether Blackboard accepts several submissions, and his yes to the push
(the private repository `acic-harness-eval`; the original histories to `acic-harness-eval-history`). Then he makes the
repository public and uploads the link and the zip. The trial folders (`~/acic-build-trial`, `~/acic-build-trial-2`,
`~/acic-zips-trial`, `~/acic-zips-trial-2`) can be deleted.

## 05/12, 18:06 — Five review sessions (4–5/12), Ludovico's reading of V52, and what he decided (session `9287f035`)

**What happened after the build of 4/12.** That evening Ludovico asked this session for a review of the submission
piece by piece, "to make it cleaner and better for the mark", and then for one side session per piece. Five were
opened at 21:40 (Claude Fable 5.2, each with its own subagents on Claude Sonnet 5.5 and Claude Haiku 5.5), all
read-only on this repository at his request: the analysis (`1bef4c07`), the error analysis (`6a668a92`, continued as
`254ea328`), the Reflection (`7ac0b6b0`), the README (`6834c055`), the rest of the repository (`8d73c769`). Each wrote
a file of proposals, discussed it with him and recorded what he decided, in his words. The five files are in Italian
and are kept in `docs/specs/revisione-2026-12-04/` of the evaluator's repository, which is not part of the submission
tree. Nothing was changed in the repository until 5/12, 17:45. The build of 4/12 is superseded.

**His reading of V52 (4/12, evening).** In the review of the error analysis he chose to read V52 by sample himself,
and did it that evening. **His account,
as he wrote it in that chat** (translated; the Italian is in the proposals file): the rows he chose in the sheet `work`
are 2 (`5136cd7c78`), 117 (`ce3297ab84`) and 232 (`9c9a4bacdd`); for the three ids the value of `satt` found by
searching the sheet `truth_datasets` was the one in `work`, and the values found with Cmd+F in `sd_y`, `B_satt`,
`A1_satt`, `A2_satt` and `A3_satt` were those of the row, "at the digits read"; in `results`, cell B3 holds
`=AVERAGE(work!T2:T232)` and shows 0.000105163; in rows 13 to 20 the values in column B were those expected in
column C; the scorer gives `mean_diff_sq_error` 0.00010516288158712545. For column T he gave, "done with the
calculator", −0.0000463642549 (row 2), 0.000142555479 (row 117) and −0.00000851853756 (row 232), agreeing with the
cells to six significant digits in rows 2 and 232 and to the three digits displayed in row 117. Time: "11:15–11:23",
taken as 23:15–23:23 of 4/12 (he wrote it at 23:28). Asked who wrote the pasted text: "L'ho scritto io". Asked
whether he had run the review by Codex he had announced: no.
**What a file can confirm, and was confirmed** by the side session that evening and again on 5/12 by two subagents of
this session, each with its own script and without saving the workbook: the three ids are in those rows; column T
holds −4.636425518834988e-05, 1.4255547843371487e-04 and −8.518537736843649e-06, which differ from his three numbers
by a relative 6.2e-09, 4.0e-09 and 2.1e-08; the formula of B3; the eight join checks; the scorer's value; `satt`,
`sd_y` and the four estimates of the three ids equal in the input sheets and in the row. **What rests on his word
only:** that he did it, when, with what, and what the screen showed. The workbook was not saved (it is the file of
1/12). In the error analysis this is a paragraph under table 1.7, worded as his account and not counted among the 52
checks; the row V52 still gives only its date.

**What he decided, list by list** (each list is closed in its file; "applied" below means 5/12):
- *Analysis:* its word limit, which the project had set itself at 2,500 (criterion D1 of the amendment; the course
  sets none: checked on the brief, the syllabus and the announcement by a reader that evening), raised by him;
  fourteen changes to the text, four more sentences, six cuts, one figure.
- *Error analysis:* ten points (a box of seven entries at the head, the task in one sentence, where the agents'
  output was tested, the course's terms by row, the paragraph on his reading of V52, three imprecise sentences);
  no new row, no row removed. Not applied: the shorter cell of E43, which he had marked "only if time allows".
- *Reflection:* his own sentences (below).
- *README:* the first page reordered, a list of what he decided with the file that records each decision, the
  paragraph on the brief as a table, the map in six groups; the Reflection named as written by him.
- *Rest of the repository:* the name of the course's contact replaced by the role in these notes (two lines of the
  section of 1/12, 12:40) and in the amendment; the two prompt files of the earlier Reflection left out of the
  submission tree, their full text being in the two records of 30/11; the sections of 1/12 of these notes left as
  they are; six small errors of fact corrected (pointers and hashes that no longer held, this file's title, a
  sentence of `repo_structure.md`, a note in `logs/guard_proposals/`); `report/VERIFIED.md` as dated lists; an index
  for `arms/` and one for `logs/`; the full zip for Blackboard (no size limit; several submissions accepted, as he
  reports).

## 05/12, 18:53 — The decided lists checked, applied and read again (5/12) (session `9287f035`)

**How the lists were applied (5/12, from 17:45).** Ludovico's instruction: check that what is about to be applied is
correct and improves the work, then apply. Three passes, each by subagents of this session with a clean context
(Claude Sonnet 5.5), one writer per file:
1. **Before applying**, a checker per list read the decided texts against the sources and against the other lists
   (`logs/control_checks/2026-12-05-check-decided-list-*.md`, `…-check-reflection-*.md`). No wrong number in any
   list. About thirty proposed sentences were stronger than their source or imprecise, and the checkers' fixes were
   taken: among them "the one comparison fixed in advance" (every prediction was fixed in advance; P1 is the one
   confirmatory comparison), B's cost without the session of B-try1, "both were too sure" for the two models'
   forecasts, "an independent re-implementation" and "the answers run again" in the error analysis's head, four false
   statements in the drafts of the two new indexes, and several entries of the README's list of decisions.
2. **Applying**: one subagent per file (`…-apply-decided-list-*.md`, `…-apply-verified-list-form.md`), with the list
   and the checker's report; the Reflection was changed by this session, by copying Ludovico's text.
3. **After applying**, a reader per document read the changed text against the sources without seeing pass 1
   (`…-verify-changes-*.md`): rows, counts, the numbers of the analysis, the table of the predictions, the figure
   against its csv and every path of the README's map agree. Its corrections were applied and are **not checked
   again**: they are listed in each record.

**`report/analysis.md`** (2,943 words). The answer in four labelled lines and a table of the words used at the head;
the table of the predictions rewritten in plain words, with the bounds of the sealed rules kept; a figure (RMSE and
coverage of the arms with their intervals, `figure_arms.py` from `results/posthoc_intervals.csv`, no new
computation); "What this answers" rewritten; the protocol's rows numbered; six cuts. **The word limit:** the 2,500 of
criterion D1 was the project's own; on 4/12 Ludovico raised it to 2,800 and on 5/12, with the corrections of the
checks in, to 3,000 (test, `tools/README.md`, the amendment and its Italian original; the course sets no limit for
the analysis). After the reader: A is compared with R-BART as its three runs pooled, and the text says so; the 4.51
USD are the whole session of B-try1; a second possible reason for the null result is named; the clause on Astra's
forecasts and chance, a computation of that day, was removed.

**`report/error_analysis.md`.** At the head: the task, where the agents' output was tested, a box of seven entries;
at the start of Part 2 the course's terms by row; the paragraph on Ludovico's reading of V52 under table 1.7; "Where
the evidence is" and the list of the control sessions moved. By script: the 106 rows are all there, and the text of
three changed (V5, E7, E10: a gloss and two labels). Not applied: the shorter cell of E43.

**`report/reflection.md`.** Two versions in one day, both Ludovico's: three sentences in the morning (492 words),
then the final text of the evening (484 words: seven interventions on the page of 3/12, among them the prediction as
he recorded it before the first run, the finding of `gpt-6-astra` he had rejected in C and that C-all took in, the
two models named, the sentence on the factor 1.44 cut). He wrote the sentences in the side session `7ac0b6b0`, which
pointed at passages and asked questions, and he states that they are his; this session copied the text when he said
so here. A reader compared each version with the sources and was asked not to propose wording: nothing contradicted.
What it notes and stays as he wrote it: the paragraph on C-all tells the widening before the prespecified remedy
that failed, the facts being in the other order; the page no longer says that the agent itself declared the pass
in-sample (the error analysis, L1, does). The README says "He wrote it himself, on 3/12, and revised it on 5/12".

**`README.md`.** First page: what this is, the result, where to find each part; then the brief as a table, the
design, the result, the commands, the map in six groups, "Who did what" with the list of his decisions, what is not
in the repository, the state of the version. The reader's corrections are in its record; at Ludovico's decision the
two lines on the Reflection say that he wrote it himself and no more.

**The rest.** The name of the course's contact is replaced by the role in this file (section of 1/12, 12:40: two
lines) and in the amendment's translation; it stays in the Italian original, which is not in the submission tree.
`prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md`, named in older sections and records, are
left out of the submission tree (`provenance/build_repo.py`; they stay in this repository): their full text is in the
two records of 30/11 in `logs/control_checks/`. Corrected: two rows of the index of model calls that gave today's
Reflection as Codex's answer, and two that pointed to a file name the submission tree does not have; the hashes of the
Italian originals in the headers of the two translations; this file's title; one sentence of `repo_structure.md`; a
dated note in `logs/guard_proposals/README.md`. New: `arms/README.md`, `logs/README.md`. `report/VERIFIED.md` is now a
short table and a dated list per document, and `test_report_verified.py` also requires the newest entry of each
document to carry the first digits of its sha256. The index of model calls has 128 rows, with the five review
sessions and the subagents of today. In two of today's records the contact's name, quoted from the old text, is
replaced by `[name]`, and each says so.

**Not known.** A session `87a83eed` was opened in this project's folder and deleted in the desktop app on 5/12 between
17:44 and 17:52, before any copy of its transcript. The files changed that day are those the subagents report; what
that session was is not recorded.

**Still to do when this section was written:** the entries of 5/12 in `report/VERIFIED.md`, the commits, the export
of the history and the final build. Ludovico's approval of 4/12 covers the two reports as they were then; the changes
of 5/12 are his decisions, with the corrections of the checks, and `report/VERIFIED.md` says so.

## 05/12, 18:56 — Final build of 5/12; nothing pushed (session `9287f035`)

**Final build, from `a6b6818`** (the export of the history, one commit after the notes of 5/12), in
`~/acic-harness-eval-final`, a folder that did not exist; the five stages chained, all with exit 0:
- **build:** BUILD OK, 3,204 files, 257.9 MB; every arm's tree equal to its freeze; the scan finds nothing; no file
  reads as Italian;
- **commit:** five commits, author "Ludovico Monacelli" with his GitHub no-reply address (read with `gh api user`,
  not printed and not written to any file here); head `0dc2a7b`;
- **clone test:** 11 checks pass; "nothing that must stay out" now also covers the two prompt files of the earlier
  Reflection;
- **zips** in `~/acic-zips-final/`: full 107.3 MB (107,327,019 bytes, 3,204 files), reduced 14.9 MB (14,938,509
  bytes, 1,125 files);
- **Reproduce in a fresh clone** (`tools/reproduce_in_clone.py`, receipt `reproduce-clone` of 5/12, valid): the three
  commands exit with 0 and the clone is unchanged.
Also run by hand in another fresh clone of it: `test_report_verified.py` (exit 0: analysis 2,943 words, Reflection
484), `checks_spreadsheet/compare.py` (exit 0, "ALL AGREE"). The tree holds the Reflection of 5/12, the figure, the
two new indexes and `report/VERIFIED.md` in its new form; it does not hold `checks_ludovico/`, the two prompt files,
the project memory, the Italian originals nor the files of proposals.

**Superseded:** the build of 4/12 (`~/acic-harness-eval`, `~/acic-zips`) and the trial folders; they can be deleted.
**Not in the submission tree:** this section, the receipt of 5/12 and the commits after `a6b6818`.
**Nothing is pushed.** Waiting for Ludovico: his yes to the push.

## 05/12, 19:05 — Passages left out of the notes at Ludovico's request; a test that failed in a clone (session `9287f035`)

**Passages left out of this file (5/12, at Ludovico's request).** After the build of 18:56 he asked that three
passages of these notes be taken out of the copy that is submitted: one clause in the table of decisions of 30/11
(17:22) and two sentences in each of the two sections of 1/12 (10:46 and 12:40). Each place carries a line in italics
that says so; no other word of those sections was changed, and the number of lines of the file is the same. The
passages are an exchange between him and the control session on how his own part would be described; what was done,
by whom and when is unchanged in the rows of the error analysis, in the index of model calls and in the rest of these
notes. The text as it was is in this repository's history up to commit `30911bb`, which goes to the private history
repository. The README's "What is not in this repository" names the omission. The section of 18:06 of today had such a
passage in its draft and was committed without it, at the same request.

**Also changed for the new build:** `test_provenance.py`, whose test on the kept harness files failed in a clone of
the submission tree (16 of 17, on 4/12 as well), because it looked for `provenance/harness_as_run/`, which the tree
holds under `harness/`: in the submission tree that test now passes without looking, and here it checks as before
(17 of 17).

## 05/12, 19:22 — Final build made again after the passages were left out; nothing pushed (session `9287f035`)

**The final build made again, from `47b459d`** (the export of the history, one commit after the section of 19:05).
The build of 18:56 (head `0dc2a7b`) and its zips were removed first, so `~/acic-harness-eval-final` and
`~/acic-zips-final` did not exist; the five stages chained with `&&`, all with exit 0:
- **build:** BUILD OK, 3,206 files (two more than at 18:56: the receipt of that build), 257.9 MB; every arm's tree
  equal to its freeze; the scan finds nothing; no file reads as Italian;
- **commit:** five commits, author "Ludovico Monacelli" with his GitHub no-reply address (read with `gh api user`,
  not printed and not written to any file here); head `06ad7ca`;
- **clone test:** 11 checks pass, 0 fail;
- **zips** in `~/acic-zips-final/`: full 107.3 MB (107,330,155 bytes, 3,206 files), reduced 14.9 MB (14,941,350
  bytes, 1,127 files);
- **Reproduce in a fresh clone** (`tools/reproduce_in_clone.py`, receipt `reproduce-clone` of 5/12, 19:07, valid,
  committed in `4aba80d`): exit 0.

Also run by hand in another fresh clone of it: `test_report_verified.py` (exit 0: analysis 2,943 words, Reflection
484, 0 problems), `test_provenance.py` (exit 0, 17 of 17: at 18:56 it would have given 16), `checks_spreadsheet/
compare.py` (exit 0, "ALL AGREE"). The clone's `notes.md` carries the three lines that mark the passages left out and
its README the point that names them; `report/reflection.md` is byte for byte the file of this repository; the clone
does not hold `truth/units/`, `checks_ludovico/`, the two prompt files of the earlier Reflection, the project memory
nor the files of proposals. The name of the course's contact (taken from this repository's history) is in no tracked
file of the built tree, in no commit message of it and in no file name of the full zip (`git grep`, 0 files).

**What a reader of the submitted copy sees.** Its last two sections are those of 18:56 and 19:05: the first names the
head `0dc2a7b`, which is not the commit that is submitted; the second says that a new build follows. This section, the
receipt of 19:07 and the commits after `47b459d` are not in the submission tree (a commit cannot name its own hash);
they go to the private history repository.

**Nothing is pushed.** Waiting for Ludovico: his approval of the two reports as they are now, and his yes to the push.

## 05/12, 20:15 — The points left open by the day's readers: four changes, and the corrections of 5/12 checked by second readers (session `9287f035`)

**What Ludovico asked.** After the build of 19:07 this session gave him, as he had asked, the list of the points
that the readers of the day had left open or found unclear, with what it would do about each. He answered in chat:
proceed as advised. Six things were advised, the rest to be left as it is.

**Changed** (commits `b2cb95c`, `82c202d`, `38957f1`, `883455e`):
- `report/error_analysis.md`: the summary at the head lists the ids of the 28 checks of process (V3–V5, V7–V21, V24,
  V25, V32, V34–V36, V38, V43, V48, V49: the ids that the other four bullets do not list; by script the five lists
  are V1–V52, no id twice, each count equal to its list); the box at the head is titled "The entries that matter
  most" (three of its seven entries are not errors); the last section says both. No row touched: 106 rows.
- `report/analysis.md`: the title of the paragraph on the reference BART in section 3 is "On squared error, the
  comparisons do not distinguish A (its three runs pooled), B, C or C-all from the reference BART". Ludovico had been
  shown another wording as an example ("No agent arm differs detectably …"); this one was taken because the point
  the reader of the day had left open was "No agent arm": the runs of A are compared pooled, not one by one.
- `README.md`: one sentence on the first page on the *acic* of the repository's name.

**The corrections of the day checked by a second reader.** One reader per document (Claude Sonnet 5.5, clean context,
read-only; records `logs/control_checks/2026-12-05-recheck-corrections-*.md`) checked, against the sources and not
against the first reader's record, the corrections made after the readings of the afternoon, which nobody had
checked, and the changes above:
- error analysis: all supported, the workbook behind the paragraph on V52 recomputed; it read the 28 rows and would
  move none (V4, V20, V38 and V48 borderline by its reading). Nothing changed after it;
- analysis: all supported, numbers recomputed from the result files. One sentence of section 4 corrected with its
  fact ("separates A (its three runs pooled), B, C and C-all from linear regression", for "every agent arm"); 2,958
  words (limit 3,000);
- README: the twelve corrections, the point on the three passages left out and "State of this version" supported;
  every path named exists. Corrected with its facts: the paragraph on the changes of 5/12 (one side session had some
  turns on Claude Opus 5.5; the Reflection's text is Ludovico's, copied into the page by this session); the sentence
  on the name, from which a gloss of "harness-eval" that no file gives was taken out.
**Not checked again:** the one correction in the analysis and the three in the README. `report/VERIFIED.md` has an
entry for each document; `python3 test_report_verified.py`, run alone: 0 problems. `test_provenance.py` 17 of 17.

**Left as they are, as advised:** the repetitions in the analysis; terms used before the table that defines them; the
figure without A's mean (it would need a computation that `figure_arms.py` does not make); row 5 of the protocol and
the cell of E43; the README's paragraph on the brief; E28 and E29 in the list of Ludovico's decisions; the lines that
mark the passages left out of this file.

**Index of model calls:** 131 rows, with the three readers. It now says that two sessions were deleted in the desktop
app on 5/12, `6834c055` (the side session on the README) and `95b60250` (the sixth control session): both are in the
private copy of the transcripts, made before.

**The Reflection: one sentence waiting.** The side session on the Reflection (`7ac0b6b0`) told this session that
Ludovico, there, added one sentence to the entry on C-all in the list at the head of the page ("I had instructed the
agent to apply its recommended fix if a check failed."; 498 words with it). It is not in `report/reflection.md`: the
page is changed only on his word in this session, and he was told so. Compared with its source by this session: his
decision of 19/11 on C-all in this file (on a failed gate, the agent's recommended fix).

**What a reader of the submitted copy sees.** The sections of 18:56 and 19:22 name builds that were replaced. The
build submitted is the one made after the last section of this file: a file cannot name the hash of the commit that
holds it, and the receipt of that build is in the evaluator's repository, which goes to the private history
repository.

**Nothing is pushed.** Waiting for Ludovico: his approval of the two reports as they are now, his word on the sentence
of the Reflection, and his yes to the push.

## 05/12, 20:23 — The Reflection: the sentence on C-all's rule, at Ludovico's word here (session `9287f035`)

**The sentence is in the page.** After the build of 20:17 Ludovico wrote in this session: "Sì, mettila". The entry
on C-all in the list at the head of `report/reflection.md` now ends with "I had instructed the agent to apply its
recommended fix if a check failed." Nothing else in the page was touched; by script, the page equals word for word
the full text he fixed in the side session `7ac0b6b0` (its file of proposals, "Deciso da Ludovico"). 498 words (limit
500).

**Compared with the sources** by a reader with a clean context (Claude Sonnet 5.5, read-only, asked not to propose
wording; record `logs/control_checks/2026-12-05-check-reflection-added-sentence.md`): the instruction was his, was
fixed before the arm existed (the section "Exploratory arm C-all" above) and reached the agent in the arm's prompts;
the recommendation is the agent's own; what followed the failed gate was the application of that rule. One point
narrower than the source: the rule covered every place where the spec or the workflow asks for his choice, "a failed
gate included", and the sources say "gate" where the page says "check". Nothing was changed after the reading: the
page is his. `report/VERIFIED.md` has the entry; `python3 test_report_verified.py`, run alone: 0 problems. The index
of model calls has 132 rows.

**The build of 20:17** (from `df5ce8b`; head `468ed17`, 3,211 files, clone test 11 of 11, receipt `reproduce-clone`
of 5/12, 20:17) held the page without this sentence and is replaced by the build made after this section.

**Nothing is pushed.** Waiting for Ludovico: his approval of the two reports as they are now, and his yes to the push.

## 05/12, 20:30 — Ludovico's yes to the push; the history pushed; the submission's repository does not exist yet (session `9287f035`)

**Ludovico's yes.** After the build of 20:25 this session listed what waited for him, first "his yes to the push, of
that day, and his permission for a read-only check of the two repositories on GitHub". He answered that line in
chat: "si al push". This session took the answer to cover the read-only check, which the push needs, and told him so.

**Read-only check of the two repositories** (`gh repo view`, `git ls-remote`; the account's name is not printed and
is written in no file here):
- `acic-harness-eval`, the repository of the submission: **it does not exist on his account.** Nothing was created:
  he was asked whether he creates it or this session does.
- `acic-harness-eval-history`: private; its branch `acic-eval` was at `a9623da` (24/11, 19:17), an ancestor of this
  repository's `main`, 72 commits behind.

**Pushed: the evaluator's history, to the private history repository.** `git push <url> main:acic-eval`, by URL (no
remote was added here), a fast-forward from `a9623da` to `aaf311a`, at 20:30:10 (+0100); `git ls-remote` then gives
`aaf311a` for the branch, the head of `main` at that moment. The branches of the arms and the four tags were not
touched. This history holds the text of the three passages as it was before 5/12 and the name of the course's
contact, as the section of 19:05 says; the repository is private.

**Not pushed: the submission.** `~/acic-harness-eval-final` (head `d8bfec0`) waits for its repository. This section
and the commits after `a4b57f4` are not in that tree.

## 05/12, 21:17 — The instructor's surname replaced by his role in the submission tree (session `9287f035`)

**Asked by Ludovico in this session** ("sì, toglilo"). The surname of the course's instructor stood in six files of
the submission tree (12 lines), none of them among the four documents of the report. It is replaced by his role:

- `docs/design/design-spec.md` (2 places), `docs/design/design-spec-amendment-2026-11-25.md` (1), and three records
  of control checks, `2026-11-25-verify-reflection-facts.md` (1), `2026-11-30-check-review-gaps-reflection.md` (6)
  and `2026-11-30-verify-changes-analysis-readme-reflection.md` (1): the surname is now "the instructor". No other
  word was changed; each file ends with a line in italics that says so, added at the end so that no line cited
  elsewhere moves.
- `harness/my-analysis/README.md`, line 4: this file is exported by `provenance/build_repo.py` from the template's own
  repository at commit `b0cac67`, which is not touched. The build now replaces the name by "the course instructor"
  after the export (it stops if the name is not there exactly once), and `harness/README.md` says so.

The text as it was is in this repository's history, which goes to the private history repository; the surname also
stays in the private files (`PROJECT_MEMORY.md`, `docs/specs/`). `python3 test_provenance.py`: 17 of 17.
`git grep -i` on the surname over the files that enter the build: 0 files.

**Not done yet:** the build. `~/acic-harness-eval-final` (head `d8bfec0`) and the two zips still hold the name; they
are replaced by the next build, which waits for the final review.

## 05/12, 21:23 — Nine proposals of the final review applied and checked (session `9287f035`)

**The review.** On the evening of 5/12 Ludovico opened a side session with a clean context (Claude Fable 5.2,
`8a1cb7e9`, started from the course folder) on a prompt written by this session
(`docs/specs/revisione-2026-12-05/`, private). It read the build of 20:25 (head `d8bfec0`) with ten read-only readers
(six on Claude Sonnet 5.5, four on Claude Haiku 5.5), changed no file and wrote ten proposals. Its message to this
session quotes Ludovico's choice in that session: "1–6 e 8–10". Proposal 7 is about the Reflection and was not part
of it. The readers' reports are copied outside the repository; the index of model calls has the session and its
readers (145 rows).

**What this session did before writing each change.**
- Proposal 1: recomputed `satt / sd_y`. On the 231 measurement datasets (`scores/A1/datasets.csv`): median 0.668,
  quartiles 0.552 and 0.763. Over all 308 (`truth/datasets.csv`, `sd_y` as in `score.py`): 0.775 with the default
  rule and 0.779 with the (n+1) rule. So the 0.779 written on 16/11 was a number over all datasets given without
  saying so; no conclusion rests on it.
- Proposals 2, 3, 8, 9: rows V15 and V16 read; the bias values read in `results/arm_summary.csv`; ten branch
  creations counted in the activity record; the line "76 of 77" read in the arm's file; the coverage rows of
  `baseline/agreed.csv` read.
- Proposal 10: the three Reproduce commands run in a fresh clone of the build of 20:25: the key
  `mean_diff_sq_error` (0.000105…), five lines ending in `OK`, the last line as quoted, and the clone unchanged.

**Applied:** the nine proposals, with the texts of the review's file, in `report/analysis.md` (2,995 words, limit
3,000), `report/error_analysis.md` (rows V2, V20, V26; 52 rows as before) and `README.md`. Proposal 3, the sentence
on the column of bias, takes up a point Ludovico had set aside on 4/12; he chose it on 5/12.

**Checked** by a reader with a clean context (Claude Sonnet 5.5, read-only; record
`logs/control_checks/2026-12-05-check-final-review-changes.md`): no wrong statement; four qualifications, written in
`report/VERIFIED.md`. Nothing was changed after it.

**Also in the README, written after that reading and not read by a reader:** the sentence on the review session in
the paragraph on the control sessions, and a line in "What is not in this repository" on the instructor's surname
(section of 21:17).

`python3 test_report_verified.py`, run alone: 0 problems. `python3 test_provenance.py`: 17 of 17.

**Not done:** the build (the tree of 20:25 has none of this). **Open:** two changes to the Reflection that a message
from another session reports as chosen by Ludovico; the page is his and is changed only at his word in this session.

## 05/12, 21:26 — Two changes to the Reflection, at Ludovico's word (session `9287f035`)

**Ludovico's word in this session:** "Sì, entrambi", to the question whether to apply the two changes of the final
review's proposal 7 to `report/reflection.md`. A message from another session had reported the same choice; the page
was changed only after his answer here.

**The two changes**, nothing else in the page: on the line of C, "a Codex review (`gpt-6-astra`) and
reimplementation (`gpt-6.1-terra`)"; in the paragraph on C-all, the four coverages as percentages (71.9%, 77.1%,
94.8%, 94.4%). 500 words, the limit.

**Checked** by a reader with a clean context (Claude Sonnet 5.5, asked not to propose wording; record
`logs/control_checks/2026-12-05-check-reflection-two-changes.md`): both hold; no other word changed. Nothing was
changed after it. `report/VERIFIED.md` has the entry; `python3 test_report_verified.py`, run alone: 0 problems.

**This session's model:** from this turn the session runs on Claude Opus 5.5 (Ludovico switched it). The README's
paragraph on the control sessions and the index of model calls (146 rows) say so; that sentence of the README was not
read by a reader.

## 05/12, 21:29 — Final build made again with the final review's changes; nothing pushed (session `9287f035`)

**Built from `1c69c23`** (the export of the history, one commit after the section of 21:26), into folders removed
first, phases chained: build, commit with the no-reply address, clone test, zips, receipt. Exit 0.

- `~/acic-harness-eval-final`: head `574f7b5`, 3,218 files, 258.0 MB; clone test 11 of 11 (headline number recomputed
  in the clone: 0.00010516288158712545, as stored); receipt `reproduce-clone` of 5/12, 21:28, in `logs/verifiche/`.
- Zips in `~/acic-zips-final/`: complete 107.4 MB (107,379,252 bytes, 3,218 files), reduced 15.0 MB (1,139 files).
- In a fresh clone: `test_report_verified.py` 0 problems (2,995 and 500 words); `test_provenance.py` 17 of 17;
  `checks_spreadsheet/compare.py` "ALL AGREE"; no excluded folder present; the README, the four files of `report/`,
  `notes.md` and `logs/model_calls.csv` equal to this repository's. The instructor's surname: 0 files in the clone,
  0 commit messages, 0 occurrences in either zip; line 4 of `harness/my-analysis/README.md` reads "the course
  instructor".

The build of 20:25 (head `d8bfec0`) is replaced. This section and the receipt are not in the built tree.
**Nothing pushed.** The submission's repository does not exist yet; the push needs Ludovico's yes of that day.

## 05/12, 22:27 — Five changes of clarity from the second round of the final review (session `9287f035`)

**Where the choice came from.** The side session of the final review (`8a1cb7e9`), continued on Claude Opus 5.5, read
the build of 21:28 for what weighs on a reader, with five read-only readers, and wrote seven proposals
(`docs/specs/revisione-2026-12-05/alleggerire.md`, private). Its message to this session quotes Ludovico's answer in
that session, "Sì, manda", to sending five of them (8, 3, 6, 7 and 1), after his premise that the grader will be a
coding agent. He did not say it in this session; these files are not his own text, and the changes are in their own
commit.

**Checked before writing.** In a fresh clone of the build of 21:28: `python3 -m pytest -q` stops with 17 errors; the
twelve `test_*.py` launched with `python3` all exit with 0 (receipt `tests-as-scripts`), two of them printing
nothing; those two are pytest modules, and pytest passes their 12 tests (receipt `tests-pytest-modules`). The clone
stayed unchanged. The dates of the new table were read in `provenance/FREEZE.md`; the C-all rule in
`predictions/ludovico_Call.md`; the bootstrap in the plan and the design spec; the R numbers in the remedy log.

**Applied:** in the README a table "How the work ran", C-all's rule and the three reference arms named, how the tests
run; in the analysis the reference arms as three, "a cluster bootstrap", one pointer reworded (2,996 words); in the
error analysis a key of the P, T and R ids. One departure from the proposals: of the change on the bootstrap the
shorter form, because the longer one needed to drop "A (its three runs pooled)" from section 4, a correction checked by
a reader earlier on 5/12.

**Checked** by a reader with a clean context (Claude Sonnet 5.5; record
`logs/control_checks/2026-12-05-check-clarity-changes.md`): two sentences were not right, the row of B-try1 and the note
on the tests, and were corrected with its facts; those corrections and a sentence on this round in the README were
not read again. Index of model calls: 152 rows. `test_report_verified.py`, run alone: 0 problems;
`test_provenance.py` 17 of 17.

## 05/12, 22:29 — Final build made again with the changes of clarity; nothing pushed (session `9287f035`)

**Built from `589b291`** (the export of the history), into folders removed first, phases chained; exit 0.
`~/acic-harness-eval-final`: head `4c3f656`, 3,225 files; clone test 11 of 11; zips: complete 107,393,966 bytes,
reduced 15,003,132; receipt `reproduce-clone` of 5/12, 22:29. In a fresh clone: `test_report_verified.py` 0 problems
(2,996 and 500 words), `test_provenance.py` 17 of 17, the two pytest modules 12 passed, `compare.py` "ALL AGREE", no
excluded folder, the seven documents and the index equal to this repository's, the instructor's surname 0 files, 0
commit messages, 0 in either zip; the clone unchanged. Replaces the build of 21:28 (`574f7b5`). **Nothing pushed.**

## 05/12, 23:06 — Last round of 5/12: fourteen small changes, the Reflection reordered (session `9287f035`)

**Where it came from.** The side session of the Reflection (`54c04ec5`, resumed) checked the build of 22:29 with two
read-only readers (Claude Sonnet 5.5, Claude Opus 5.5) and listed 14 small changes; its message to this session quotes
Ludovico's "Sì, tutto" there. In this session the new sentences of the README (points 1–4), the choice to leave the
sentence on the three recomputations among the limits (point 5), and the reordering of the Reflection (point 14) were
shown to him; he answered here: "Sì, tutto così".

**Checked before writing.** Haiku in A1–A3: only in the token totals of each run (1,304 in, 19 out), no turn of the
transcripts; V51's gaps against the decisions file; `mistakes.md` in A1–A3 and B-try1 and `plan.md` in A1–A3 equal
byte for byte to their templates; `data/raw/` empty in every arm; no hash of `FREEZE.md` covers `arms/README.md`; the
syllabus and the brief read with `pdftotext` for every sentence that cites them.

**Point 5 not applied:** "The headline number was recomputed three times, all after the scores" stays among the
limits, where it has been since 3/12: it says that no recomputation was planned before the scores.

**Applied:** the README (a paragraph on what makes the test checkable, the rubric axes, the syllabus in the table of
permissions, the brief's ideas 8 and 9 and its end output, the last Reproduce receipt), the analysis (2,992 words),
the error analysis (V41 and V52 after L1 and L2, V51's count, the seventh session's model), `arms/README.md` (the data
and the empty forms), the index's note on Haiku, and the Reflection (one clause moved, 500 words).

**Checked** by a reader with a clean context (Claude Sonnet 5.5; record `logs/control_checks/2026-12-05-check-last-round.md`):
one wrong number of mine, V51's "17 of Fable's" (15 distinct, recounted), and four sentences stronger than their
source; all five corrected with its facts and not read again. Index of model calls: 155 rows.
`test_report_verified.py`, run alone: 0 problems; `test_provenance.py` 17 of 17.

## 05/12, 23:08 — Final build made again after the last round; nothing pushed (session `9287f035`)

**Built from `e41c9d6`** (the export of the history), into folders removed first, phases chained; exit 0.
`~/acic-harness-eval-final`: head `8103bb0`, 3,228 files; clone test 11 of 11; zips: complete 107,406,267 bytes,
reduced 15,015,082; receipt `reproduce-clone` of 5/12 in `logs/verifiche/`. In a fresh clone: `test_report_verified.py`
0 problems (2,992 and 500 words), `test_provenance.py` 17 of 17, the two pytest modules 12 passed, `compare.py` "ALL
AGREE", no excluded folder, the eight documents and the index equal to this repository's, the clone unchanged. The
instructor's surname and the name of the course's contact: 0 files, 0 commit messages, 0 occurrences in either zip.
Replaces the build of 22:29 (`4c3f656`). **Nothing pushed.**

## 05/12, 23:22 — The submission's repository created, private and empty (session `9287f035`)

**Ludovico in this session:** "Crealo tu", to the question who creates the submission's repository. This session ran
`gh repo create` for `acic-harness-eval`, private, with no README, licence or other file; `gh repo view` then gives
"PRIVATE" and empty, and `git ls-remote` lists no ref. The account's name is written in no file here. **Nothing
pushed:** the push of `~/acic-harness-eval-final` (head `8103bb0`) waits for his yes.

## 05/12, 23:24 — The submission pushed to its repository, still private; the history pushed (session `9287f035`)

**Ludovico in this session:** "Sì, push ora", to the question whether to push the build and the history now.

- **The submission:** `~/acic-harness-eval-final` (head `8103bb0`, clean) pushed by URL to `main` of `acic-harness-eval`
  (new branch); `git ls-remote` gives `8103bb0` for `main`. The repository is still **private**.
- **The history:** this repository's `main` pushed by URL to the branch `acic-eval` of the private history repository,
  a fast-forward from `cbac6b3`; `git ls-remote` gives the head of that moment. This section is not in either.

**Left to Ludovico:** make `acic-harness-eval` public, and upload to Blackboard the link and the complete zip
(`~/acic-zips-final/acic-harness-eval.zip`, 107,406,267 bytes, made from the same build).

## 05/12, 23:39 — Six readers of the pushed build; five changes (A–E) (session `9287f035`)

**After the push of 23:24**, six read-only readers of the pushed build in a fresh clone (records
`logs/control_checks/2026-12-05-grader-{analysis,reflection,verification}.md`, `-coherence-pushed-build.md`,
`-cleanliness-pushed-build.md`, `-advocate-pushed-build.md`): grades estimated at 8.5, 8 and 8.5 of 10; no error of
substance; every command and test ran in the clone. The control session verified the proposals it kept and set aside
those that would add analysis after the scores (a power statement, the share of bias), rewrite the Reflection or
remove a limit. Ludovico chose five, A–E, in this session: "Sì, A–E".

**Applied:** in the README the predictions counted as nine refuted and three confirmed, the PEHE difference with its
interval, the three recomputations and V47's tests in "What makes the test checkable", a row of 1/12 in the table;
in the error analysis three examples of what the checks caught and three full paths; in `report/VERIFIED.md` a gloss
of "Sì, tutto così" and a note on how the Reflection's 500 words are counted. Checked by a reader (record
`2026-12-05-check-changes-a-e.md`): all hold; two clauses (E5, E50) rewritten with their rows' facts, not read again.

**Also:** the four review chats Ludovico opened on the evening of 5/12 are in the index (166 rows); the private copy of
the transcripts was made again at 23:34. In the record of the mechanical sweep the string searched for, the local
part of Ludovico's e-mail address, was replaced by its description (declared there). `test_report_verified.py`, run
alone: 0 problems; `test_provenance.py` 17 of 17.

## 05/12, 23:43 — The build made again with A–E and pushed over main; still private (session `9287f035`)

**The first build of this round stopped by itself:** the build's scan found, in the record of the mechanical sweep, the
two fake keys of the test fixtures that the reader had quoted; they were replaced by a description, declared in the
record, and the build was made again from the next export.

**Built** into folders removed first, phases chained; exit 0: head `dd36ec2`, 3,237 files; clone test 11 of 11; zips:
complete 107,445,307 bytes, reduced 15,053,681; receipt `reproduce-clone` of 5/12, 23:42. In a fresh clone:
`test_report_verified.py` 0 problems, `test_provenance.py` 17 of 17, pytest 12 passed, `compare.py` "ALL AGREE", no
excluded folder, the eight documents and the index equal to this repository's, the clone unchanged; the instructor's
surname, the contact's name and Ludovico's e-mail: 0 files, 0 commit messages, 0 in either zip.

**Pushed** at 23:43, at Ludovico's "Sì, A–E" to a question that said the push would overwrite `main`: `main` of
`acic-harness-eval` moved from `8103bb0` to `dd36ec2` by a forced push with a lease on `8103bb0`; `git ls-remote` gives
`dd36ec2`. The repository is still **private**. The history pushed to the private history repository (fast-forward).

**Left to Ludovico:** make the repository public; upload to Blackboard the link and the complete zip
(`~/acic-zips-final/acic-harness-eval.zip`, 107,445,307 bytes, from this same build).

## 06/12, 12:45 — How the README puts the question; the repository already public (session `9287f035`)

**State found at the start of 6/12:** the repository `acic-harness-eval` was made public at 08:45 by the side session
of the Reflection, at Ludovico's request there (`main` = `dd36ec2`); this session saw it with `gh repo view`.

**Where the change came from.** Reading the public version, Ludovico wrote in that session that the README put the
question as one of trust, while the work tested whether a harness, and a second lab, improve the estimate. He chose
four points there ("Sì, i quattro"). In this session the sentences were shown to him before they were written and he
answered "Sì, applica e push".

**Checked** by a reader with a clean context (record `logs/control_checks/2026-12-06-check-question-readme.md`) and, on
the proposal, by the side session of the Reflection: "Adding the second lab changed nothing" held for C, not for C-all;
C against B is exploratory; the protocol's paragraph has a longer title. The control session checked these in the
analysis and the result files, rewrote the two sentences and the title, and showed them to Ludovico again: "Sì, metti
e push". Not read again by a reader. The seventh session's model is now given for its last turns on 5/12 and 6/12
(README, error analysis, index; 167 rows). `test_report_verified.py`, run alone: 0 problems; `test_provenance.py` 17
of 17.
