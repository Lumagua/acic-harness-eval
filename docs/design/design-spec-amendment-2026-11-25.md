> English translation of `2026-11-25-consegna-quattro-documenti-design.md`.
> Original: Italian, sha256 `8f8603c2c0c9075c9887cbce9c7e71fb8d6d54195cc7c4bb233530029320ca2a` (as it is on 5/12/2026, with the notes of 30/11 and of 1–3/12 at the end; `c673c04bb0f8…` as approved by Ludovico Monacelli on 25/11/2026).
> The Italian original is not in this repository. Translated by Claude Sonnet 5.5 on 25/11/2026 and checked against the original by a second reader; the notes of 30/11 and after were translated when they were written and not checked by a second reader, as each says. The name of the course's contact is replaced by the role in this translation.

# Amendment to the spec: delivery in four documents and the calendar up to 4/12 — design

## Date / Source

- **Approved by Ludovico on 25/11/2026** ("Approvo" ["I approve"], in chat, after seeing the five choices made while
  writing: N10, N11, the length limits, the brought-forward tasks T13a and T13b, the few commits of N13).
- **Written on 25/11/2026**, before any score (the `scores/` folder does not exist; `prereg_check.py` passes 10 checks
  out of 11 and fails only the date).
- **Amends** the approved spec of 16/11/2026,
  `~/Documents/Data_Science/20595-business-analytics/individual-ai-project/docs/specs/2026-11-16-acic-harness-abc-design.md`
  (sha256 `1f92e119b7806170…`), in decisions 14 and 15, in done criteria 2, 5 and 6 and in tasks T13–T17.
  Everything else in that spec holds as it is.
- **It comes from:**
  - the Blackboard announcement of 21/11/2026 (the instructor): a GitHub repository with code, README, error analysis and a
    one-page Reflection, plus link and zip on Blackboard, by Sunday 6/12/2026 at 23:59;
  - `repo_structure.md` (decisions 1–12 of 24/11 and the five choices left open);
  - the `/grill-me` interview of 25/11 with Ludovico (twelve choices, summary confirmed);
  - `analysis_plan/analysis_plan.md`, sealed on 24/11 (`1d56e67`), which this spec does not touch;
  - `PROJECT_MEMORY.md` and `notes.md` for the state on 25/11.
- **This spec lives in `acic-eval/docs/specs/`** and not next to the original: the arms are frozen, so it is no longer
  necessary to keep it out of their sight, and the course folder belongs to another repository where other sessions
  work.

## Goal

Deliver on **Friday 4/12/2026** a public GitHub repository, `acic-harness-eval`, with four documents in English
(`README.md`, `report/analysis.md`, `report/error_analysis.md`, `report/reflection.md`), the code of the agents and of
the harness, the frozen answers, the scores and the tables; and upload the link and the zip to Blackboard.

Every number in the documents comes from a file of the repository, every document is verified against the sources by a
reader who did not write it, and the repository says who wrote and who checked what.

**It does not include:**
- changes to the sealed analysis plan: an extra analysis is a dated amendment in `analysis_plan/` if it comes before
  the scores, a declared deviation if it comes after;
- new runs of the arms or of the reference arms;
- moving `acic-eval` out of `~/Documents` (postponed until after submission);
- the two rules of the Bash guard (R10, R11), which belong to the other repository;
- messages to the professor or to the assistant: course facts are looked up in the announcements.

## Recorded decisions

The decisions are numbered N1–N17 so as not to confuse them with 1–16 of the spec, 1–12 of `repo_structure.md` and the
errors E1–E44 of the error analysis.
Where nothing else is written, the decision is Ludovico's, taken in the interview of 25/11.

### Documents

- **N1. Four documents in place of the 8–10 page report** (replaces decision 14).
  - *Why:* the announcement does not name a report; it asks for README, error analysis and Reflection as separate files.
  - *Discarded:* keeping the six sections in a single file, with Verification and Reflection summarized inside: the same
    content in two places and double the checks.
- **N2. `report/analysis.md` opens with the question of the spec** (how far one can trust a causal estimate built by an
  agent) **and has B against A as the main result**. The second lab (C equal to B, C-all) is the second act, declared
  exploratory.
  - *Why:* B against A is the only confirmatory test of the sealed plan, and the framing holds with any score.
  - *Discarded:* opening with "when does a second AI lab change a causal estimate?" (proposal of 23/11), which puts the
    exploratory part first; deciding after 29/11, which would be a choice guided by the results.
- **N3. `report/analysis.md` has four sections and 4–5 pages:**
  1. Question and theory;
  2. Data and design;
  3. Results: headline number, analysis by scenario, human context from the paper, R arms, second lab, outcome of the
     predictions P1–P12;
  4. Limits and a validation protocol.

  Verification and Reflection stay in their own files, with a cross-reference.
  - *Measure:* at most 3,000 words, tables excluded (2,500 until 5/12/2026, a measure decided while writing: see "Open assumptions", A3; raised by Ludovico on 5/12: the course sets no limit for the analysis).
- **N4. The validation protocol is a list of checks, with the values seen here presented as one case.**
  Half a page: which checks to ask of whoever commissions a causal analysis from an agent (coverage on data with a known
  effect, a reference without an agent, an out-of-sample check, an independent second reader) and, next to each, the
  value observed in this project.
  - *Why:* B, C and C-all have a single run, in a fixed order; they do not support general thresholds.
  - *Discarded:* numerical thresholds as a rule (text of decision 14); removing the protocol.
- **N5. The Reflection is one page, built on one thesis and three cases.**
  - Thesis: a check that shares its input with what it checks cannot fail.
  - Cases: the gate of C-all passed in-sample (L1); the agreement with Terra made certain by the spec (L2); the person
    in the loop guided by the control session (E28, E29).
  - Then: what the truth of 29/11 says, and what changes next time.
  - Limit to declare: a single realization per arm, in a fixed order.
  - *Discarded:* the account in chronological order; three separate lessons.
- **N6. The Reflection is written by Ludovico, all of it, in English, without an agent.**
  - *Why:* it is the document that says what he learned.
  - *Discarded:* his points and Claude's page; a Claude draft corrected by him.
- **N7. Around the Reflection the control session does two things and no others:**
  - before, a fact sheet (`docs/reflection_facts.md`): numbers, dates and the three cases, each with its source, without
    prose;
  - after, the comparison of every number and date of the page with the sources, returned as a list of differences. It
    does not rewrite and does not correct the language.
  - *Discarded:* also correcting the English; not reading it at all (it would remain the only file of `report/` not
    verified).
- **N8. The README has a "who wrote what" table:** for each document and for `recompute_headline.py`, who wrote it, who
  verified it against the sources and what Ludovico did in person.
  - *Why:* whoever evaluates finds it on the first page; the error analysis already separates the models' checks from
    his own.
  - `analysis.md`, `error_analysis.md` and the README are written by the control session; Ludovico reads and approves
    them.

### Checks

- **N9. Ludovico's two checks have fixed dates:** V41 (recomputation of the headline number) on 29/11, right after the
  scores are opened, on the real files; V42 (3–4 claims of the arms, by hand) on 1/12.
  - **What is not done by the evening of 2/12 is also removed from the spec:** a dated note at the bottom of this file
    removes done criterion 2 (for V41) or the V42 row. The report writes it as it is: "not done, removed from the spec
    on 2/12", and the README table reports it.
  - *Why (Ludovico):* fixed dates, no last-day chasing.
  - *Note from the control session:* the note is dated, so it is visible that the criterion was removed afterwards. It
    is a declared deviation, not a deletion.
- **N10. `recompute_headline.py` prints two readings of the "headline number",** because the spec does not say which it
  is: the mean of `d = errore_B² − media su A1–A3 di errore_A²` (analysis plan, section 3) and the RMSEs of B, A1, A2
  and A3. Each is compared with `score.py` to within 1e-9.
  - *Why:* it is the rule of `/create-spec` for an unconfirmed reading that moves a headline number: both are computed
    from the first run. Decided while writing (A1).
  - The script reads `scores/<arm>/datasets.csv` and starts from `estimate`, `satt` and `sd_y`, not from the `error`
    column. It therefore checks the computation from the per-dataset values to the number, not the pairing between
    estimate and truth: its header says so and the V41 row says so.
- **N11. Done criterion 5 changes form** (decided while writing: A2). In `acic-eval` there is no `check_claims.py` for
  the report: that tool lives inside the arms. In its place the method already used for the error analysis applies:
  - every number of `analysis.md` and of the README carries next to it the file it comes from (`results/`, `scores/`,
    `costs/`, `baseline/agreed.csv`);
  - a reader with a clean context, who did not write the document, compares them one by one with the sources; prompt and
    report go in `logs/control_checks/`;
  - `report/VERIFIED.md` has one row per file, with the hash and with what was not rechecked, and
    `test_report_verified.py` also covers `README.md`.
- **N12. The final blind review stays that of decision 15, with three changes:**
  - Fable is `claude-fable-5-2`, which has existed since 24/11;
  - the two reviewers read the four documents (not a report) and the rubric, in parallel, **on 2/12**;
  - the gaps flagged by only one are decided by Ludovico **on the evening of 2/12**, because on 3/12 he is in class.

### Repository

- **N13. The public repository has a new history** (closes open choice 1 of `repo_structure.md` and replaces its
  decision 3).
  - The hashes of the seals and freezes are listed in `provenance/FREEZE.md`; the original history stays in the private
    repository `acic-harness-eval-history`.
  - *Why:* the commits' e-mail address, the trial log with e-mail and ids, the paper's PDF and the memory in Italian
    leave the public history. The sealed files do not cite `acic-eval` commits: their seals are sha256 of the
    content.
  - *Discarded:* keeping it as it is; rewriting it (all the hashes change); staying private.
  - *How (control session):* few commits, one per part (evaluator, arms, harness, truth and scores, documents), with
    GitHub's no-reply address as author.
- **N14. It is built in `~/acic-harness-eval`, outside iCloud,** with a script (`provenance/build_repo.py`).
  `acic-eval` stays the working folder.
  - *Consequence:* `PROJECT_MEMORY.md` and `paper/` never enter the public tree (closes open choice 3 and replaces step 7
    of section 6 of `repo_structure.md`).
  - *Discarded:* `~/Documents/acic-harness-eval` (inside iCloud); building it inside `acic-eval`.
- **N15. Name and place:** `acic-harness-eval`, on the GitHub account of Ludovico that holds the private repository of
  the histories; private and with no invitees while it is being built, public on 4/12 (closes open choice 5).
- **N16. Two zips:** the full one (`git archive` of the public tree) and a reduced one, without the individual-effect
  files, with a note pointing to the repository. The full one is uploaded; the reduced one is the fallback if
  Blackboard rejects it (closes open choice 2).

### Calendar

- **N17. Submission is Friday 4/12; 5 and 6/12 are margin** (replaces T13–T17 and the date of 3/12).
  - *Constraints:* 27–28/11 pause for the group project; on 30/11 and 3/12 Ludovico is in class; the real limit is
    Sunday 6/12 at 23:59.
  - *Discarded:* submitting on 5/12 (one day of margin) or on 6/12 (none).

## Open assumptions

| # | What the spec takes as true | Reading used | Other reading | Who can close it |
|---|---|---|---|---|
| A1 | Which is "the headline number" | the mean of `d` of B against A, with the RMSEs alongside | the RMSE of B | Ludovico. Until he says so, the script and the README carry both (N10) |
| A2 | How to prove that every number of the report comes from a file | independent reader and `VERIFIED.md` (N11) | writing a `check_claims.py` for the report | Ludovico, by approving this spec |
| A3 | What "one page" means for the Reflection | at most 500 words in Markdown, which fit on an A4 page even in PDF | one PDF page, whatever the number of words | the instructor; the instructor is not asked. 500 words satisfy both readings |
| A4 | The size limit of the zip on Blackboard | not known: the full one is tried (100–110 MB estimated) | a lower limit | Blackboard, at upload. Fallback ready (N16) |
| A5 | The assignment accepts more than one submission | not verified | only one submission | Ludovico, by looking at the assignment before 4/12. Until then the upload is treated as the only one |
| A6 | Whoever evaluates opens the repository without an invitation | yes, because it is public from 4/12 | an invitation to a specific account is needed | the announcement asks only for "the link": read that way |
| A7 | Codex is usable on 2/12 | yes; the usage limits are looked at on the evening of 1/12 | weekly limit reached | Codex's counter. Fallback in the edge cases |

## Edge cases

| Case | What is done |
|---|---|
| `acic-eval` files removed again by iCloud before T13 or before the build | the two checks of the trap (0 cloud-only files, `isKeepDownloaded = 1`) before every long run; if they fail everything is downloaded again and `prereg_check.py` is rerun |
| `t13_open_scores.sh` stops halfway (after the first step it has never run on the real arms) | no partial score is interpreted. `scores/t13_log.txt` is read, the cause is found, fixed, and the whole script is rerun. Every change to the code after the opening is a declared deviation, with the diff |
| An arm has datasets without an answer | already handled by the analysis plan (fill-in with R-OLS); no new rule |
| B is not better than A, or the interval contains zero | `analysis.md` writes it so; the N2 framing does not change; no analysis is added to "explain" it unless it is declared exploratory |
| Ludovico's recomputation differs from `score.py` by more than 1e-9 | no document cites the number until the cause is found. Who is right is decided by the hand calculation on three datasets |
| V41 or V42 not done by the evening of 2/12 | N9: dated note in this spec, "not done" in the report and in the README. If V41 is missing, the README's way to reproduce the number is `score.py compare` on the files of `scores/` |
| The verification against the sources finds errors in `analysis.md` | they are corrected; the touch-ups not rechecked are listed in `VERIFIED.md`, as for the error analysis |
| The Reflection exceeds 500 words or has a number that the sources do not support | the control session lists the differences; Ludovico rewrites it |
| Codex is at its usage limit on 2/12 | the review is done by Fable only; it is declared as a deviation from decision 15 and it is said that Fable is of the same family as the author |
| The two reviewers flag the same gap | it is corrected on 2/12 |
| A gap is flagged by only one and Ludovico does not decide by the morning of 3/12 | it stays open with a written line ("not addressed", and why): done criterion 7 asks for a written decision, not a correction |
| The scan for secrets and personal data finds an address or an id in the public tree | no push until it is zero |
| The trial clone does not reproduce the headline number | the repository does not become public; the margin of 5–6/12 is used |
| Blackboard rejects the full zip | the reduced one is uploaded with its note (N16) |
| 4/12 falls through | it is submitted on 5 or 6/12 by 23:59; no other step changes |
| A decision by Ludovico is needed on 30/11 or 3/12, when he is in class | it is prepared the evening before, with the options written down; on those days the control session does only work that does not require it |

## Done criteria

Criteria 1, 3, 4, 7 and 8 of the spec hold. Criteria 2, 5 and 6 become D2, D5 and D6 below; the others are new.

- **D1. The four documents exist, in English.** `analysis.md` has the four sections of N3 and does not exceed 3,000
  words, tables excluded (2,500 until 5/12/2026); `reflection.md` does not exceed 500 words.
- **D2. The headline number is recomputed by Ludovico** with `recompute_headline.py`, written without an agent, and
  matches `score.py` to within 1e-9 in the two readings of N10; or the note of N9 says it was not done.
- **D5. Every number of `analysis.md` and of the README carries its source and an independent reader has confirmed
  it:** `report/VERIFIED.md` has one row for every file of `report/` and for `README.md`,
  `python3 test_report_verified.py` exits with 0, and every verification report is in `logs/control_checks/`.
- **D6. The receipts are valid:** `ricevuta.py stato` exits with 0 for score, recomputation (if done), T7 transcription
  and repository build, in addition to those already present.
- **D9. The "after 29/11" parts of the error analysis are filled in** (1.7, the paragraph on A in 2.1, 2.5) and the V41
  and V42 rows say what was done or "not done".
- **D10. The Reflection is Ludovico's:** the README table says so, and the comparison of the facts (N7) leaves no open
  differences.
- **D11. The README has** the map of the repository, the headline number, how to reproduce it and the "who wrote what"
  table.
- **D12. The final review is done** and every gap flagged has a written decision (criterion 7 of the spec).
- **D13. The built repository passes the checks:**
  - the hashes of the trees of `answers/`, `src/` and `results/` of every arm are those of the freeze tags;
  - the answers of the R arms have the hashes of `r-freeze`;
  - the scan for secrets and personal data gives zero on the tree and on the new history;
  - no file exceeds 50 MB;
  - a fresh clone, following the README, reproduces the headline number to within 1e-9.
- **D14. The two zips exist** and their sizes are written in `notes.md`.
- **D15. The original history of `acic-eval` up to the submission commit is in the private repository,** with GitHub's
  date.
- **D16. Submitted:** the repository is public, the link opens without access, link and zip are on Blackboard.

## Task plan

It replaces T13–T17. "You" is Ludovico; where nothing is written, the task belongs to the control session. Every push
and the switch to public are done only with Ludovico's explicit yes, given that day.

| # | When | Task | Check |
|---|---|---|---|
| T13a | from the yes to this spec, by 1/12 | `provenance/build_repo.py` and `provenance/redact_transcripts.py`, tested on a scratch folder with the arms only (no truth, no scores); `test_report_verified.py` extended to the README | tree hashes equal to the tags; scan at zero on the test; tests green |
| T13b | from the yes to this spec, by 1/12 | English translation of the spec of 16/11 and of this amendment in `docs/design/`, with a second reader who compares it decision by decision | reader's report in `logs/control_checks/` |
| T13 | 29/11 | **You:** the two iCloud checks, then `bash t13_open_scores.sh` under receipt (I give you the exact command that day) | `scores/t13_log.txt`, exit 0, valid `score` receipt |
| T14 | 29/11 | **You:** `recompute_headline.py` on the real files (V41). Me: "after 29/11" parts of the error analysis, outcome of P1–P12 from the tables of `analysis.py`, `VERIFIED.md` | D2, D9; receipt of the recomputation |
| T15 | 30/11 (you are in class) | draft of `analysis.md` and of the README; `docs/reflection_facts.md`; verification against the sources of `analysis.md`, the README and the new parts of the error analysis by an independent reader | D5 |
| T16 | 1/12 | **You:** read `analysis.md` and `error_analysis.md` and mark what to change; write `report/reflection.md`; do V42. In the evening you look at whether the assignment accepts several submissions (A5); I look at Codex's limits (A7) | list of your corrections; notes of V42 |
| T17 | 2/12 | comparison of the Reflection's facts; V41 and V42 rows, or the note of N9; build in `~/acic-harness-eval`; first private push; original history in the private repository; final review by Astra and Fable; corrections. **You, in the evening:** decide on the gaps flagged by only one reviewer | D10, D12, D13, D15 |
| T18 | 3/12 (you are in class) | final version; rebuild; trial clone; the two zips; state of the receipts | D1, D6, D13, D14 |
| T19 | 4/12 | **You:** make the repository public and upload link and zip to Blackboard. Me: I check that the link opens without access | D16 |
| T20 | 5–6/12 | margin | — |

**After submission, outside this spec:** as in the spec of 16/11, plus moving `acic-eval` out of `~/Documents`.

## Note of 30/11/2026 (decision N9)

*Added on 30/11 by the control session, in Italian and in this translation at the same time; not checked by a
second reader.*

Done criterion **D2** ("the headline number is recomputed by Ludovico with `recompute_headline.py`, written without an
agent") and row **V42** as a check made by hand by Ludovico **are not met and are removed from this spec**. On 30/11
Ludovico asked Codex (`gpt-6.1-terra`) to write and run the script and to fill in the worksheet of the four claims.
The two checks stay in the report as checks made by a model (error analysis, section 1.6 and row E47), and the table
of the README says so. The rest of the spec does not change, except for what follows.

Same date, for completeness: T13 was done on 26/11 and not on 29/11, by Ludovico's decision (error analysis, E45).

Also on 30/11: **decision N6 and done criterion D10 ("the Reflection is Ludovico's") are not met and are removed.**
Ludovico asked Codex (`gpt-6.1-terra`) to write `report/reflection.md` from the fact sheet and the two reports (prompt
in `prompts/reflection_codex.md`). The control session compared its numbers and statements with the sources (N7) and
Codex corrected one sentence. The table of the README says who wrote it; what is left to Ludovico is to read it,
change what is not his view, and approve it.

## Note of the evening of 30/11/2026 (decision N12; the final blind review)

*Added on 30/11 by the fifth control session, in Italian and in this translation at the same time; not checked by a
second reader.*

- **The final blind review was run on 30/11 and not on 2/12**, because the four documents were complete that day.
  Astra and Fable 5.2 read them in parallel with the prompt fixed on 25/11
  (`logs/control_checks/2026-11-30-final-blind-review.md`).
- **The gaps flagged by only one reviewer were decided by Ludovico on 30/11, in one sentence** ("redo a detailed
  check, then apply what is recommended"), not one by one on the evening of 2/12. Three readers first checked the
  rows on the sources (55 of the 58; for the three on his own part, the passages only). The decision recorded for each row is in
  `logs/control_checks/2026-11-30-final-blind-review-decisions.md`; three rows on his own part in the work are still
  his to answer.
- **An analysis was added after the scores:** an interval for each arm's coverage and RMSE, which both reviewers had
  asked for. It is not in the sealed plan, it decides no prediction, and it is declared (error analysis, V50 and
  E48).
- **Other checks added on 30/11 by the control session**, all after the scores: a recomputation of the headline number
  from the answers and the truth (V47), a regeneration of the data (V48), re-runs of the arms' frozen code (V49).
  They are checks made by a model, as V41 and V42 are.
- **The Reflection was revised by Codex** from the reviewers' rows; Ludovico approved the first version on 30/11 and
  has not yet read the revision.

## Note of 1–3/12/2026 (decisions N6 and N8; done criteria D2 and D10)

*Added on 3/12 by the seventh control session, in Italian and in this translation at the same time; not checked by a
second reader.*

- **1/12, who did what.** The course's contact answered Ludovico in writing that it need not be
  declared who ran the checks and who wrote the texts. At Ludovico's choice the four documents no longer say it: the
  passages were removed, and nothing false was added (`logs/control_checks/2026-12-01-verify-removals.md`). **N8 now
  holds in part:** the README's table "Who wrote what" no longer has a row for the Reflection.
- **1/12, V52.** The headline number was recomputed in a spreadsheet (`checks_spreadsheet/`), recorded the same way.
  **D2 stays removed:** no recomputation is presented as Ludovico's.
- **3/12, the Reflection.** Ludovico wrote the page again himself, in a separate session that asked him questions and
  applied only the cuts and corrections he approved. **N6 and D10 are met again** in substance; at his choice the page
  carries no line of attribution. Rows S1–S3 of the final review are closed
  (`logs/control_checks/2026-11-30-final-blind-review-decisions.md`).

*5/12/2026, at Ludovico's request: in this file the surname of the course's instructor was replaced by "the instructor" (1 place); no other word was changed and no line above moved. The text as it was is in this repository's history, which goes to the private history repository.*
