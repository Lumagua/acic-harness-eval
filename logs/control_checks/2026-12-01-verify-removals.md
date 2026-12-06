# Source check of the removals of 1/12 in the four documents

- **When:** 2026-12-01 09:47 to 2026-12-01 09:48 UTC.
- **Model:** `claude-sonnet-5-5`, as a subagent of the control session (Claude Code session `dfe8c4ec`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 13 Bash, 3 Read.
- **Used for:** the removals of 1/12 in the four documents (who had been expected to run a check; who wrote the
  Reflection). 16 points: no sentence contradicted by the sources, no number changed apart from the count of errors
  (51 to 50, row E47 removed), no dangling reference, the Reflection still supported sentence by sentence (475
  words). Two problems, both in `report/VERIFIED.md`: a sentence pointed to a record that did not exist yet (this
  file), and the rows' earlier text still names E47 and the attributions. One sentence of the error analysis ("A
  check run by a model on a model's work is not the same as a check run by a person") was left for a decision.
- **What was done with it:** the sentence of `report/VERIFIED.md` now names this record, and says that the earlier
  text of each row is the history of the file. The sentence of the error analysis was kept. Not checked again.
- **Not checked by the reader:** its own list is at the end; in particular whether the course's message of 28/11
  exists and says what Ludovico reports.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `dd8ebab7d99f89a9…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
You are an independent source checker. Write your report in English.

**Setting.** The repository `/Users/monacelli/Documents/acic-eval` holds a student's project. Four documents will be handed in: `README.md`, `report/analysis.md`, `report/error_analysis.md`, `report/reflection.md`. Today (1/12/2026) passages were removed from them: those that said who had been expected to run certain checks (they had been planned as the student's own and were run by models) and those that said who wrote the Reflection. The stated rule of the change: only removals; nothing false may be added; no number may change; a check is still described by who actually ran it (the columns "By, when" stay).

**You are strictly read-only.** Do not create, edit or delete any file; no git command that changes anything; no script that writes files (`python3 test_report_verified.py` and `python3 tools/wc_sections.py <file>` only read and may be run). In this shell `ls` needs a path (`/bin/ls <dir>`).

**What to do.** Run `git -C /Users/monacelli/Documents/acic-eval diff HEAD -- README.md report/` and check, on the four documents as they are now:
1. Every change is a removal or a neutral rewording; list any sentence that now states something the repository's sources contradict (sources: `logs/model_calls.csv`, `logs/control_checks/`, `notes.md`, the receipts in `logs/verifiche/`).
2. No number changed, and no dangling reference was left: every row id cited (V.., E.., L.., TR..) exists; E47 no longer exists and must be cited nowhere except where its removal is stated; the count "50 errors" and "Fifteen of the 50" agree with the tables; section titles cited elsewhere still exist (for instance references to "1.6").
3. What remains in the four documents about who ran or wrote something: list every remaining sentence or cell that says who had been expected to do a check, that a check is or is not the student's own, or who wrote the Reflection. (Cells that say who actually ran a check are expected to remain: do not list those, only count them.)
4. The Reflection (`report/reflection.md`): after the removals, is every sentence still supported by `report/error_analysis.md` and `report/analysis.md`, and does any sentence now imply that the student himself ran a check or did something he did not, according to the sources? Count its words (title excluded).
5. `report/VERIFIED.md`: do its four rows describe truthfully what was done today, and does `python3 test_report_verified.py` exit 0?
6. Anything in `README.md` (map, table "Who wrote what", "Reproduce") that became inconsistent with the files that exist.

**Output.** A table: `#`, `file and place`, `finding`, `verdict` (OK / PROBLEM), `source`. Then "To correct", only the problems, each with the fact. Then "Not checked". Be exact: OK means you looked.
`````

## Report

`````text
Source check of the 1/12 removals (read-only). Four documents plus VERIFIED.md and the fact sheet were read against the diff, `notes.md` (section 01/12 10:46), `logs/model_calls.csv` and `logs/control_checks/`.

Commands run: `git diff HEAD -U0` on README and report/, `python3 test_report_verified.py` (exit 0, "4 report file(s) recorded; 0 problem(s)"), and `python3 tools/wc_sections.py` on `report/reflection.md` and `report/analysis.md`.

| # | file and place | finding | verdict | source |
|---|---|---|---|---|
| 1 | README, Reproduce (line 93) | "at Ludovico's request" dropped. Codex wrote the script, and that is still stated. | OK | `model_calls.csv` rows for Terra 30/11 |
| 2 | README map: `docs/reflection_facts.md`, `prompts/`, `checks_v42/` | Removals plus one neutral rewording ("the prompts used for the Reflection"). `prompts/reflection_codex.md` and `reflection_codex_revision.md` exist, as do `checks_v42/` and `docs/reflection_facts.md`. | OK | `/bin/ls` |
| 3 | README, "Who wrote what" | The column "What Ludovico did himself" is gone, along with the rows for `reflection.md` and the Reflection's authorship. The remaining rows say who wrote or ran each item: control sessions, Codex for `recompute_headline.py`, the fifth control session for the other two scripts. | OK | `notes.md` 1/12, `model_calls.csv` |
| 4 | README, line after the table ("`report/error_analysis.md` says for each check who ran it") | Still true: the "By, when" columns remain. | OK | `error_analysis.md` |
| 5 | analysis.md, last limit (about line 252) | "by models and not by Ludovico" and E47 removed. The sentence now says "recomputed twice, both times after the scores", and the second recomputation is dated 30/11, which V47 supports. Cited V41 and V47 exist. | OK | V41, V47 rows |
| 6 | error_analysis header (lines 3-6) and 1.6 | Header now says "V41 and V42 were run on 30/11 (1.6)" without naming who. Section 1.6 is retitled "The headline number recomputed, and a second sample of claims". The V41 and V42 rows lose only "at Ludovico's request"; the "By, when" cells (Codex Terra, 30/11; Codex Terra then the control session) remain and are correct. The paragraph on whose checks these were is removed, and the orphaned "V41 starts from the per-dataset files…" now opens a standalone paragraph. | OK | `model_calls.csv`, receipts |
| 7 | error_analysis, row E47 | Removed. The only mention left is in the header: "E47 was removed on 1/12: ids are not renumbered". No other file among the four cites it. The table runs E1..E46, E48..E51, which is 50 rows. | OK | grep, row count 50 |
| 8 | error_analysis, E-count | "Fifteen of the 51" became "Fifteen of the 50". The count of harness errors is 15, as before. The 50 is the count after removing E47. No other "51 errors" appears in the four documents. | OK, but see note A | table count |
| 9 | error_analysis, V51 | The clause "Astra of the same lab as the author of the Reflection" is removed. Nothing else changed. | OK | diff |
| 10 | Section titles and dangling ids | The only section title that changed is 1.6. The only references to 1.6 remaining are the header, the line "Every check in 1.1 to 1.6…" and the header's list of edits. Every V, E, L and TR id cited in the four documents exists (V1-V51, E1-E46 and E48-E51, L1, L2, TR1-TR4). | OK | grep and id table |
| 11 | reflection.md, diff | Three clauses removed ("but models ran both, not me", "I have not independently checked them myself", "perform my assigned checks myself") plus the closing attribution line. Nothing was added. | OK | diff, `notes.md` 1/12 |
| 12 | reflection.md, remaining text | Every sentence is supported by `error_analysis.md` and `analysis.md`. I read each of its ten paragraphs. "Both agreed with the scorer (V41, V47)" matches V41 and V47. "I followed its recommendation (E29)" and "I rejected the three that would have changed the estimator (E28)" match E28, E29 and analysis lines 98-100. "Its own checks did not identify which run" matches E51 and TR1. No sentence now says the student ran a check he did not run. Words, title excluded: 475 (`tools/wc_sections.py`, 475 after the heading). The limit is 500. | OK | `error_analysis.md`, `analysis.md` |
| 13 | VERIFIED.md, test | Exit 0. The hashes of `error_analysis.md`, `analysis.md`, `reflection.md` and README are recorded and match. | OK | `test_report_verified.py` |
| 14 | VERIFIED.md, four "Changed on 1/12" rows | They truthfully say what was removed: attributions, the line under the Reflection and three clauses. They say no number changed and nothing was added, and that Ludovico's reading of the Reflection is not done. They also say the removal follows the course message "as Ludovico reports it", which matches `notes.md`, where the message is "taken as true on his word". | OK, except #15 and #16 | `notes.md` line 1671 onward |
| 15 | VERIFIED.md, last sentence of each of the three rows (error analysis, analysis, README) | "Whether this text was read again is in the record named last." No record dated 1/12 exists in `logs/control_checks/`; the last file is dated 2026-11-30, and no such 1/12 reading was done (`notes.md`: "Open: a reader for today's changes"). | PROBLEM | `/bin/ls logs/control_checks`, `notes.md` "Open" |
| 16 | VERIFIED.md, old text left in the rows | The rows for the error analysis, analysis and README still say "at Ludovico's indication… V41 and V42 are stated as checks run by Codex at his request, not as his own". The error analysis row also says "The same day E47 was extended to the Reflection", which cites a row that no longer exists. The Reflection row says "written by Codex… at Ludovico's request" in the old text only if it was kept; the new Reflection row no longer does. VERIFIED.md is not one of the four handed-in documents, and it is a historical log, so this is lower severity. It does leave a dangling E47 and an attribution in the same file that says the attributions were removed. | PROBLEM (minor) | `report/VERIFIED.md` |

**Remaining sentences about who was expected to do a check, or whether it is the student's own** (the same pass as item 3 of your list):
- `report/error_analysis.md` line 26: "A check run by a model on a model's work is not the same as a check run by a person, and the table keeps them apart." This is the only sentence of this kind left in the four documents. It does not say any check was or was not the student's own, and it is consistent with the "By, when" columns. It sits close to what was removed, so it needs a decision.
- `report/error_analysis.md` line 167: "Ludovico ran the script that opens the scores on 26/11 (receipt `score`)." This says who actually ran something and is true, so it is not a problem.
- README "Who wrote what" last cell: "no independent reader of the code" for the two scripts. This is a statement about review, not authorship.
- `report/reflection.md`: no attribution statement remains. Its "I" statements are decisions and predictions (rejecting findings, following a recommendation, comparing arms), which E28, E29 and the analysis support.
- Cells that say who actually ran a check ("By, when") remain, as expected. I did not list them. Their number was not counted separately. Row V51 was checked above.
- Outside the four documents (not changed by the removals): the amendment and spec in `docs/design/` still describe the headline recomputation as Ludovico's own. README line 113 lists these as part of the repository. This conflicts with the removal only if those files are handed in.

**Notes**
- A: The count "51 → 50 errors" is a numeric change that follows from removing row E47. The fact sheet changed in step (the errors listed are now 16, 15 and 19 for the three categories, 50 in all). Say so if "no number changed" must be literally true.
- B: README "Reproduce" commands still cover three scripts that exist (`recompute_headline.py`, `recompute_from_answers.py`, `posthoc_intervals.py`), and the line "written by a control session on 30/11" matches the model-calls index. No inconsistency with existing files. The README map still names `checks_v42/`, which exists; it does not name the untracked `checks_ludovico/`. That is correct if it is not meant to be handed in, but `GUIDE.md` is for a recomputation Ludovico has said he will do himself.

**To correct**
1. `report/VERIFIED.md`, last sentence of the 1/12 additions to the error analysis, analysis and README rows ("Whether this text was read again is in the record named last"). No record of a reading of the 1/12 text exists, so the sentence points to nothing. Reword to say the 1/12 changes were not read by a reader (`notes.md`: "a reader for today's changes" is open), or add the record once a reader has done it.
2. `report/VERIFIED.md`, same three rows. The old 30/11 text still names "E47" ("The same day E47 was extended to the Reflection") and says V41 and V42 are "checks run by Codex at his request, not as his own". Either leave it as history and say it is history, or cut it. Not one of the four handed-in documents.
3. Decide on `report/error_analysis.md` line 26 ("A check run by a model on a model's work is not the same as a check run by a person, and the table keeps them apart"). It is true, but it is the one sentence that still distinguishes model checks from person checks.

**Not checked**
- Whether the course message of 28/11 exists or says what Ludovico reports. `notes.md` says the control session could not verify it.
- The numbers of the unchanged text in the four documents (only the diff and the cited ids were checked, plus the reflection's sentences against their sources).
- The untracked `checks_ludovico/` files, and whether they should be in the submission tree.
- `docs/reflection_facts.md` beyond its diff (its three changed rows are consistent with the error-analysis table counts).
- The README's "Reproduce" commands in a fresh clone (VERIFIED.md says they are still untried, and I did not try them).
- Whether any file I did not grep for attribution wording (for example `docs/design/*`, `PROJECT_MEMORY.md`) still carries the removed attributions.
`````
