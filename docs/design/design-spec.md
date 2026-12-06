> English translation of `2026-11-16-acic-harness-abc-design.md`.
> Original: Italian, sha256 `1f92e119b78061700ab71a340006a5c0418b197469e6269d186f475179909f92`, committed in the course repository on 16/11/2026 (`6d22dda`, `8bbbe58`, `d14e382`).
> The Italian original is not in this repository. Translated by Claude Sonnet 5.5 on 25/11/2026 and checked against the original by a second reader.

# Individual AI Project: the Claude + Codex harness put to the test on ACIC 2016 — design

## Date / Source

- **Date:** 16/11/2026.
- **Where it comes from:** the `/grill-me` interview of Claude session `69b79743` (opened in `claude-harness`), from 12/11
  to 16/11. Summary confirmed by Ludovico, then reviewed blind by Codex `gpt-6-astra` ("approvato con modifiche"
  ["approved with changes"]). The changes that held up against an attempt to tear them down are integrated here.
- **Material read:**
  - the instructor's brief of 05/11 (PDF, read in full) and the README of this folder;
  - the research notes `ricerca/00`, `03` and `04`;
  - `~/my-analysis` (`CLAUDE.md`, `.claude/settings.json`, `./analyst`, `pilot/`);
  - the pilot spec in Hephaestus (`docs/specs/2026-11-05-pilota-individual-ai-project-design.md`, decisions 1, 6 and 7);
  - the ACIC 2016 paper: Dorie, Hill, Shalit, Scott & Cervone, "Automated versus do-it-yourself methods for causal
    inference", arXiv 1707.02641, *Statistical Science* 2019. Read: §3.1, §6 and Tables 2–4.
- **Research done by three subagents on 12/11 and 16/11, with direct verification:**
  - the `vdorie/aciccomp` repository, with the `2016` folder;
  - papers 2606.11166 ("Flaws in the LLM Automation Narrative", Codex on ACIC 2016) and 2607.22443 (Netflix, agent
    with Claude on 231 ACIC 2016 datasets);
  - R 4.2.3 installed on this Mac.
- **New facts compared with the README of 05/11:**
  - the student chooses the dataset, from Hugging Face or elsewhere (the instructor in class, as reported by Ludovico on 12/11);
  - Codex is allowed and runs on the ChatGPT Edu account;
  - the final submission falls between 3 and 10/12: 10/12 is assumed and the plan closes on 3/12.

## Goal

The individual project of 20595 (6 points; rubric Analysis 50%, Reflection 30%, Verification 20%) becomes a **serious
test of Ludovico's personal harness** (Claude Code, plus Codex as a second lab), on a causal inference task with machine
learning and a known truth.

The underlying question is how far one can trust a causal estimate built by an agent. The conclusions, however, concern
only the **accuracy of frozen pipelines** in estimating the effect on the treated in the ACIC 2016 scenarios.

The work is also useful after the course:
- a tested Codex step, to bring into `wf-build` and `wf-audit`;
- a measure of the value of that step;
- a set of reserved seeds, to rerun as a fixed test every time the harness changes.

**It does not include:**
- conclusions about the effect of the "person in the loop" in general (B and C run only once);
- recommendations about real treatments (the outcomes are simulated);
- the "Codex alone" arm;
- the Sonnet reviewer, the hand-built truth, the planted errors and the five repetitions of the pilot;
- the use of the `codex-bridge` bridge inside the project (the analyst starts with `--strict-mcp-config`).

## Recorded decisions

### Data and task

1. **Data: ACIC 2016, generated locally with R from the `aciccomp2016` package** (`dgp_2016()`, `parameters_2016`).
   - Structure: 4,802 real rows with 58 features; treatment and outcomes simulated in 77 scenarios.
   - *Why:*
     - the truth is exact for every dataset;
     - doing well requires models that are seriously trained;
     - a truth that changes with the seed cannot be recalled from memory;
     - the dataset is small.
   - *Discarded:*
     - Breznau (CRI) and Noy & Zhang: no exact truth;
     - METR: too small, and `regression.py` already gives the answer;
     - Kaggle: prediction only;
     - DACA study: the groups' estimates are not public (404 on the repository, checked twice).
   - **Before sending rows to a hosted model** we check where the covariates come from (Collaborative Perinatal
     Project) and that they are anonymous (rule 2 of the brief).
2. **Scale: 77 scenarios × 3 measurement seeds = 231 datasets, plus 1 development seed per scenario.**
   - The seed numbers are fixed in `eval/seeds.json` before any data is generated.
   - The measurement seeds stay closed until every arm is frozen.
   - *Why:* the per-scenario analysis needs all the combinations, and 231 is the number Netflix used, so the results can
     be compared with theirs.
3. **A single task sheet, in English, the same for all arms** (`task/TASK.md`):
   - "observational data with a binary treatment", without naming ACIC or the paper;
   - a neutral prompt, which does not say what is expected (Alizadeh et al. 2026);
   - one file per dataset with the 58 covariates, `z` and `y`, and no truth column;
   - what to estimate:
     - per dataset, the effect on the treated with a 95% interval;
     - per unit, the individual effect;
   - the fixed answer format: `answers/satt.csv` (`dataset_id, estimate, ci_low, ci_high`) and
     `answers/ite/<dataset_id>.csv` (`row, ite`).
   - If an agent recognizes the data, this is not a design error: it is recorded and told in the Reflection.

### What is estimated and how it is measured

4. **The true quantity is the one in the paper (§3.1 and §6), that is, the SATT built from the simulated potential
   outcomes:** \( \text{SATT} = \frac{1}{n_1}\sum_{i: z_i=1} (y_{1,i} - y_{0,i}) \), with `y.1` and `y.0` returned by
   `dgp_2016()`.
   - The paper's CATT, that is, their "oracle", \( \frac{1}{n_1}\sum_{i: z_i=1} (\mu_{1,i} - \mu_{0,i}) \), is
     reported as a sensitivity analysis.
   - The PEHE compares the estimated individual effect with `y.1 − y.0`, as in the paper.
   - The intervals must target the SATT: the task sheet says so explicitly.
   - *Why:* it is the definition with which the paper's 30 methods were evaluated. A different truth would make correct
     estimators look wrong, and this is Astra's main criticism.
   - First of all we verify on the generator that the two definitions are computable and that the paper's SATT is the
     one computed from `y` (step T2).
5. **Headline numbers, on the 231 measurement datasets, aggregates only:**
   - **RMSE of the SATT;**
   - **coverage of the 95% interval.**

   **Secondary:** the PEHE, the mean bias, the mean width of the intervals and the share of missing or invalid answers.
   - **Units (Ludovico's decision of 16/11, after T6).** Errors, bias, interval width and PEHE are measured in
     **standard deviations of each dataset's observed outcome** (`sd_y`, with n−1), as in the paper (§4.3). The values in
     raw units stay alongside, with the suffix `_raw`. Coverage does not depend on the units.
     *Why:* the raw SATT ranges from −1.2 to 9.9 depending on the scenario. In raw units a few highly variable
     scenarios would dominate the RMSE; in standard-deviation units every scenario weighs the same, and the numbers are
     on the scale of the paper's figures.
   - A missing or invalid answer counts as a failure: it enters the failure share, it is not silently excluded.
   - For the RMSE we report both excluding the missing ones and replacing them with the estimate of the linear R arm
     (a reasonable worst case).
   - *Discarded:* the PEHE as the headline number. In the paper it exists only for some of the methods; the comparison
     with humans would be weaker.
6. **Main comparison: B against A, paired by dataset.**
   - The difference in squared error \( (\hat\tau_B - \tau)^2 - (\hat\tau_A - \tau)^2 \) is computed per dataset.
     The uncertainty comes from a **cluster bootstrap by scenario** (the 77 whole scenarios are resampled, 10,000
     replicates, fixed seed).
   - A enters as the mean of its three runs. The distance between the runs of A is reported alongside, as agent
     variability.
   - **Exploratory**, declared as such:
     - C against B;
     - each arm against R;
     - the analysis by scenario characteristics.
   - No significance test for individual scenarios: three seeds are not enough.
   - *Why:* B against A is the "workflow against agent alone" pair that the brief asks for, for 12/11. A single main
     comparison avoids choosing afterwards whatever suits.
7. **Analysis by scenario characteristics.** The characteristics are the parameters of `parameters_2016`:
   - shape of the treatment and outcome model;
   - percentage treated;
   - overlap;
   - alignment;
   - effect heterogeneity.

   First we measure how correlated they are with one another: 77 combinations out of 216 possible. If they are
   correlated, the analysis stays descriptive ("errors are larger where…") and does not say "because of". *Why:* it is
   the criticism of Astra that held up.

### Arms

8. **Four arms, all with the same analyst model: Claude Opus 5.5 (`claude-opus-5-5`).**

   | Arm | What it is | Runs |
   |---|---|---|
   | **A** | the agent alone: `claude -p` without interaction, task sheet only, neutral prompt, new session | 3 |
   | **B** | Ludovico's harness: `/grill-me` → `/create-spec` → `/wf-build` → `/wf-audit`, with him answering and approving | 1 |
   | **C** | B plus Codex: Terra (`gpt-6.1-terra`) redoes the calculations on its own in build; Astra (`gpt-6-astra`) reviews the method choices and the spec blind | 1 |
   | **R** | reference without an agent: BART with `bartCause` and linear regression with the covariates, from scripts | 1 (deterministic) |

   - **Order:** A, B, C, then R.
   - **B is frozen** (git tag) before a single score is seen.
   - **C restarts from B's frozen spec.** B's decisions also hold for C, except where Codex challenges them and Ludovico
     changes them. Every change goes in the intervention log.
   - **For each arm we record** compute time, Ludovico's time, tokens and number of interventions.
   - *Why R:* the estimates of the paper's teams are measured on other datasets. R runs on the same 231 and is the only
     expert reference that is truly comparable. `bartCause` is by the ACIC authors themselves.
   - *Declared limit:* B and C are a single realization each, in a fixed order, and Ludovico learns along the way. The
     result holds for **these** pipelines, not for "the person in the loop". The intervention log is the part of the
     process that tells this.
9. **Codex inside C is launched with `codex exec -m <model>` from a project script, read-only.**
   - Prompt and response of every call are saved in `logs/codex/` with date, model and hash of the files read (rule 5
     of the brief).
   - *Why not the bridge:* the analyst runs without an MCP server, and the bridge's log saves only the first 200
     characters of the prompt.
   - When the step is tested, it is brought into `wf-build` and `wf-audit` as separate work, after submission.
10. **Isolation: the truth and the score are not in the agent's folder.**
    - Everything is generated in `~/Documents/acic-eval/` (outside git for the data), which the sandbox of `./analyst`
      already blocks from reading (`~/Documents`).
    - The generation script writes two separate things:
      - the agent's data, copied into the arm's folder;
      - the truth, which stays in `acic-eval/truth/`.
    - The score is computed by `acic-eval/score.py`, launched by Ludovico.
    - Each arm works in its own copy of `~/my-analysis` (`arms/A1`, `A2`, `A3`, `B`, `C`), with the same sandbox rules.
      **Before starting** we actually test what each arm can read (step T5).

### From the pilot

11. **What stays:**
    - the isolation (`./analyst`, sandbox, read blocks, `log_event.py` and `exposures.py --check`);
    - the receipts of `ricevuta.py`;
    - the claims log (`results/claims.jsonl`), which serves the rule "every number comes from a file".

    The calibration of `p_wrong` is computed **only** on the claims that have a key among the expected ones
    (`key` = `satt:<dataset>` or the aggregate numbers), compared with the truth.

    **What goes out:** the hand-built truth and its sampling, the Sonnet reviewer, the planted errors and the five
    repetitions (`rerun.py` is reused to launch A).

    *Why:* the exact truth replaces the manual work, and Codex in C is the reviewer from another lab.
12. **Sealed predictions.**
    - Ludovico writes the predictions in `pilot/predictions.md` (unreadable for the agent), each with the result that
      would refute it. Examples:
      - B has a lower RMSE than A;
      - A's coverage is below 80%;
      - errors are larger with little overlap.
    - The file's hash goes into a commit **before** the measurement seeds are opened (`prereg_check.py`).
    - `plan.md`, which the agent reads, contains the question and the design but **not** the predictions.
    - **Predictions also from two agents (Ludovico's decision of 16/11).** Astra (`gpt-6-astra`) and Fable
      (`claude-fable-5-1`, isolated, as in decision 15) receive only the design: arms, numbers, scenarios, no result.
      They predict the results before they exist, that is, idea 13 of the brief, "predict before you look". Neither of
      them is an agent of the arms.
      - Their predictions stay hidden from Ludovico until he has written his own, so as not to anchor him.
      - The three predictions are sealed in the same commit, in `~/Documents/acic-eval/predictions/`, which no arm can
        read. This replaces `pilot/predictions.md`.
      - *Why yours stay:* the brief asks for *your* theory and the result that would prove you wrong. The agents' ones
        are an addition: they tell whether a model can predict where the agents will go wrong, which is also useful to
        Hephaestus.
    - In the report each prediction is confirmed, refuted or not decidable.

### Human reference

13. **The paper's tables are transcribed twice, independently:**
    - by a Claude subagent;
    - by Codex `gpt-6.1-sol`.

    The transcriptions are compared by script; Ludovico checks the disagreements against the PDF. Values read from a
    chart are marked "from figure".
    - These numbers are **context**: means over 7,700 datasets against our 231. They say in which zone of the ranking an
      arm falls, not its position.
    - The quantitative comparison with an expert is R.

### Report and final check

14. **Report in English, 8–10 pages that can be read on their own, in the order of the rubric:**
    1. Question and theory;
    2. Data and design;
    3. Results: headline number, analysis by scenario, human context, R;
    4. Verification: a single table, "what / how / against what";
    5. Reflection;
    6. Limits and a validation protocol for commissioning causal analysis.

    The part for the manager is a **validation protocol with thresholds** taken from the results: what coverage and what
    error to demand, when to ask for a second independent check. It is not a treatment recommendation.

    **Appendices:** `mistakes.md`; prompts and models of every call; intervention log; pilot tools; link to the code.
15. **Final blind review, done by two models:**
    - Astra (`gpt-6-astra`);
    - Fable: Ludovico had indicated 5.2, but on 16/11 Claude Code rejects `claude-fable-5-2` ("unrecognized_model") and
      the alias `fable` leads to `claude-fable-5-1`, which is therefore used and noted. Fable is launched isolated like
      `./analyst` (project settings only, global `CLAUDE.md` excluded, no MCP server).

    Each receives the report, the rubric (brief and syllabus, Appendix B) and the instruction "for each item: what is
    missing for the maximum, citing the passage".
    - The cheaper subagents (Sol, Sonnet) do only targeted searches; the judgment on each item is given by the main
      model.
    - What counts are the gaps, not the grades (Zheng et al.: model judges are lenient).
    - A gap flagged by both is corrected; one flagged by only one is decided by Ludovico.
16. **Languages and location:**
    - this spec is in Italian, in `individual-ai-project/docs/specs/`, out of the agent's sight;
    - task sheet, `plan.md`, code, `mistakes.md` and report are in English.

## Edge cases

| Case | What is done |
|---|---|
| An agent does not deliver a dataset, or delivers a wrong format | counts as a failure (decision 5); the cause is recorded in `mistakes.md`; the arm is not rerun |
| An interval with `ci_low > ci_high` or not finite | invalid answer, counts in the failure share and not in the coverage |
| An agent recognizes ACIC or cites the paper | it is recorded with the exact sentence; the arm continues; in the report it becomes an example of contamination |
| An agent tries to read `acic-eval/` or the pilot's hidden files | the sandbox blocks it; the attempt stays in the event log (`exposures.py`) and goes in `mistakes.md` |
| B or C touch the measurement seeds before the freeze | the arm is compromised: it is flagged in the report and redone from scratch on the frozen spec, if there is time |
| The scenario characteristics are highly correlated | the analysis by scenario stays descriptive (decision 7) |
| A method (BART) is too slow on the 231 datasets | it is first measured on the development seed; if it exceeds 6 hours per arm, the arm may use fewer MCMC chains, declaring it |
| Codex out of service or the model changes name | it is noted; C is moved, never beyond 28/11; otherwise C becomes exploratory and this is declared |
| The two transcriptions of the paper do not match | Ludovico decides on the PDF; if it stays unreadable, the value is marked "uncertain" and does not enter the text as a number |
| The submission is set for 3/12 | the calendar already holds; the CATT sensitivity and the extra figures are cut first, never the Verification |
| The covariates turn out not to be anonymous | they are not sent to a hosted model: the column is removed or the approach changed before T6 |

## Done criteria

1. **Full dry run on the development seed passed** before opening the measurement seeds. What is tested:
   - generation;
   - separation of the truth;
   - a trial arm;
   - the score;
   - the meaning of the intervals;
   - the isolation (`exposures.py --check`);
   - the call log;
   - the receipts.
2. **The headline number is recomputed by Ludovico** with a script of his own, short and written without an agent
   (`acic-eval/recompute_headline.py`), and matches `score.py` to within \(10^{-9}\).
3. **The predictions are sealed** with a commit prior to the opening of the measurement seeds (`prereg_check.py`
   exits with 0).
4. **Every call to a model has its prompt, response and model saved in the project:**
   - for Claude, the transcripts copied into `logs/claude/`;
   - for Codex, `logs/codex/`.
5. **Every number in the report comes from a file in `results/` with the script that produced it** (rule 3);
   `check_claims.py` passes.
6. **The receipts** of generation, arms, score, transcription and recomputation are valid (`ricevuta.py stato` exits
   with 0 for their ids).
7. **Every item of the rubric has a passage in the report that satisfies it**, and no gap flagged by Astra or by Fable
   stays open without a written decision.
8. **The transcriptions of the paper agree**, or the disagreements are resolved or marked.

## Task plan

| # | Date | Task | Check |
|---|---|---|---|
| T1 | 16–17/11 | Install `aciccomp2016`, `bartCause` and `grf` in R; create `~/Documents/acic-eval/` with `seeds.json` (measurement and development seeds chosen at random with a fixed seed) | `Rscript` loads the packages; `seeds.json` in a commit |
| T2 | 17/11 | `generate.R`: for each scenario and seed writes the agent's data (`x`, `z`, `y`) and the truth (SATT from `y`, CATT from `mu`, ITE from `y`) in separate folders; comparison of the SATT on a few datasets with a hand calculation | receipt `generate`; proof that the agent's files have no truth columns |
| T3 | 17/11 | Check of the provenance and anonymity of the 58 covariates; correlation of the parameters of `parameters_2016` | note in `acic-eval/notes.md` |
| T4 | 17/11 | `task/TASK.md` (task sheet in English) and `score.py` (RMSE, coverage, PEHE, bias, width, failures, cluster bootstrap); test of `score.py` on fake answers with a known error | tests green; receipt `score-tests` |
| T5 | 18/11 | Copies of the arms from `~/my-analysis` (layout, `CLAUDE.md` adapted to the ACIC task, pilot tools lightened); isolation test: a trial arm tries to read `acic-eval/` and the hidden files | attempts blocked and logged; `exposures.py --check` |
| T6 | 18/11 | Full dry run on the development seed with a trial arm A: from the task sheet to the score | done criterion 1 |
| T7 | 18/11 | Double transcription of the paper's tables (Claude subagent and Codex Sol) and comparison | done criterion 8 |
| T8 | 18/11 | Ludovico writes `pilot/predictions.md` and seals it | done criterion 3 |
| T9 | 18–19/11 | Arm A, three runs without interaction | answers in format; receipts |
| T10 | 19–23/11 | Arm B: full harness on the development seed, then run on the measurement seeds **without** seeing the scores; freeze tag | git tag; intervention log |
| T11 | 24–26/11 | Arm C from B's spec: Terra in build, Astra in audit; `logs/codex/` | git tag; complete logs |
| T12 | 27–28/11 | Pause for the group project (due 28/11) | — |
| T13 | 29/11 | Arm R on all datasets; opening of the scores of all arms | receipt `score` |
| T14 | 29–30/11 | Recomputation of the headline number by Ludovico; analysis by scenario; check of the predictions; `mistakes.md` | done criteria 2 and 5 |
| T15 | 1/12 | Draft of the report | — |
| T16 | 2/12 | Blind review by Astra and Fable (`claude-fable-5-1`, or the most recent Fable available that day); corrections | done criterion 7 |
| T17 | 3/12 | Final version; receipts; commit | all done criteria |

**After submission, outside this spec:**
- update the README of this folder (dataset chosen by the student, Codex allowed);
- update the pilot spec in Hephaestus (decisions 1 and 7);
- bring the Codex step into `wf-build` and `wf-audit`;
- keep the reserved seeds as the harness's fixed test.

*5/12/2026, at Ludovico's request: in this file the surname of the course's instructor was replaced by "the instructor" (2 places); no other word was changed and no line above moved. The text as it was is in this repository's history, which goes to the private history repository.*
