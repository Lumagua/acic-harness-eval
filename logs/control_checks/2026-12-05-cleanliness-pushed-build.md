# Mechanical sweep of the pushed build (5/12, night)

- **When:** 2026-12-05 22:27 to 2026-12-05 22:32 UTC.
- **Model:** `claude-haiku-5-5`, as a subagent of the control session (Claude Code session `9287f035`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** 36 Bash.
- **Asked:** read-only reading of the pushed build (head 8103bb0) in a fresh clone; links, rendering, typos, Italian left, private data, junk files: no broken link or table, no personal address or key.
- **What was done with it:** the control session verified the proposals it kept on the sources; Ludovico chose five (A–E), applied late on 5/12 and checked by another reader; proposals that would add analysis after the scores, rewrite the Reflection or remove a limit were not taken.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `d57f4718cc3df9ee…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.

## Prompt

`````text
Read-only mechanical checker. Do not edit, create or delete files in the repository. Work in the clone at /private/tmp/claude-501/s/592274572521/scratchpad/clone_final5 (a submitted student repository, commit 8103bb0).

Check and report, with file:line for each finding:
1. Every Markdown link `[text](target)` and every backticked path in README.md, report/*.md and arms/README.md: does the target exist in the clone? (A path named as excluded from the repository by README's "What is not in this repository" does not count as broken; list it separately.) Anchors like #map-of-the-repository must match a heading under GitHub rules.
2. Markdown that may render badly on GitHub: tables whose rows have a different number of cells from the header, unclosed backticks or bold markers, lists broken by indentation, very long lines inside tables.
3. Typos and doubled words in README.md and report/*.md.
4. Italian words or sentences in files of the repository that are meant to be in English (README.md, report/, arms/README.md, docs/design/); list file and line.
5. Private data: e-mail addresses, the strings "[local part of Ludovico's e-mail address]", "gmail", API keys or tokens (patterns like sk-, ghp_, AKIA), personal names other than "Ludovico Monacelli" and authors of cited papers. Use git grep -n -I -i.
6. Leftover files that look like scratch or junk: .DS_Store, __pycache__, *.bak, *.tmp, empty files, files over 10 MB.
Report in English, as a list grouped by these six headings, with counts.
`````

## Report

`````text
Read-only check of /private/tmp/claude-501/s/592274572521/scratchpad/clone_final5 (HEAD 8103bb0, 3,228 tracked files, all present on disk). Nothing was edited, created or deleted in the repository. Scope: README.md, report/*.md (analysis, error_analysis, reflection, VERIFIED), arms/README.md; docs/design and docs/reflection_facts.md were included where item 4 asks for it.

1. Links and paths
- Markdown links: 14 checked, 0 broken. README.md:21-25 (report/analysis.md, error_analysis.md, reflection.md, VERIFIED.md, arms/, harness/) all exist. report/analysis.md:175 (../results/figure_arms.png) exists. The anchor README.md:26 (#map-of-the-repository) matches the heading "## Map of the repository" under GitHub slug rules.
- Backticked paths: 0 broken after resolving them. Most that look missing are relative to an arm folder (src/, answers/, results/, logs/, tests/, codex/, data/raw/, pilot/, .claude/skills/): README.md:24, 181, 200-208; arms/README.md:3-8, 25; report/error_analysis.md:78-81, 121-141, 216-217, 269-275, 293, 343, 384. Each of these exists in the arms where it is used (e.g., codex/ in arms/C and arms/C-all; tests/ in B, C, C-all). Also checked: logs/control_checks/2026-12-03-readers-*.md (4 files, a glob), prompts/*.md named in arms/README.md, R-BART/run_log.csv, C/codex/terra/out/code, probe/logs/claude and probe/logs/codex.
- Named as excluded by README "What is not in this repository" (listed separately, not counted as broken): checks_ludovico/ (README.md:315, report/VERIFIED.md:103, 105), data/derived (README.md:313), the archived B-try1 answers (README.md:313).
- Minor: report/error_analysis.md:217 writes `B/summary.json` and `A1/summary.json`; they exist only as scores/B/summary.json and scores/A1/summary.json. Written without the scores/ prefix, so they look broken.
- Not broken, but written as a shorthand: report/error_analysis.md:245 "…-final-blind-review-decisions.md" (a truncated name of logs/control_checks/2026-11-30-final-blind-review-decisions.md).
- Slash commands, not paths: /grill-me, /wf-build, /wf-audit, /create-spec (report/error_analysis.md:310-311; docs/design files).

2. Rendering on GitHub
- Tables: 0 cell-count mismatches across 113 README rows, 6 VERIFIED, 130 error_analysis, 80 analysis, 9 arms rows. README.md:83-84 is one bold span across a line break, which renders correctly.
- Backticks: 0 unclosed code spans; 0 unclosed code fences. Escaped pipes in code spans (report/error_analysis.md:344) are correct.
- Lists: 0 odd-indent list items; 0 headings missing a blank line before them.
- Long table rows (over 600 characters; they render with horizontal scroll, readability only): 23 rows, all in report/error_analysis.md (21: lines 96, 194, 204, 216, 217, 242-245, 313, 322, 324, 336, 341, 344, 345, 347-350, 384; longest 1,525 chars at line 345) and report/VERIFIED.md (2: lines 19, 21).

3. Typos and doubled words
- Doubled words: 0 (checked on the prose, also across line breaks).
- Dictionary scan of prose (/usr/share/dict): no misspellings found. The unknown words are proper nouns, technical terms, or intentional (e.g., "S-extrap", a scenario name, report/error_analysis.md:172).
- Mixed British and American spelling (not typos, but inconsistent): British: "labelled" (report/VERIFIED.md:59), "optimisation" (report/error_analysis.md:322), "organisation" (README.md:311), "realised" (report/analysis.md:139), "standardised" (report/error_analysis.md:217), "behaviour" (report/error_analysis.md:344). American: "recognizes" (report/analysis.md:57), "penalized" (report/analysis.md:106).

4. Italian in files meant to be English
- report/VERIFIED.md:27, 55, 82, 96: the quote "Sì, tutto così" with no English gloss. This is the only untranslated Italian prose found.
- Quoted Italian with an English gloss (acceptable, listed for completeness): docs/design/design-spec.md:11 ("approvato con modifiche" ["approved with changes"]); docs/design/design-spec-amendment-2026-11-25.md:9 ("Approvo" ["I approve"]).
- Italian names of files and folders, with no gloss in the text: logs/verifiche/ (README.md:131, 243; report/error_analysis.md:83); ricevuta.py and its subcommand "stato" (docs/design/design-spec-amendment-2026-11-25.md:207; docs/design/design-spec.md:287). README.md:243 explains that the receipt tool writes its field names in Italian. The file name "2026-11-25-consegna-quattro-documenti-design.md" appears at docs/design/design-spec-amendment-2026-11-25.md:1 (the original, not in the repo).
- No Italian sentences found in README.md, report/*.md, arms/README.md, docs/design/*.md or docs/reflection_facts.md besides the above.

5. Private data
- Emails: 195 hits of noreply@anthropic.com (commit attribution and transcripts); 70 of redacted-email@example.invalid (the redaction placeholder). Other example or test addresses: notes.md:1772 (trial@example.com); test_prereg_check.py:25 (t@example.invalid); test_provenance.py:36, 49 (pat@example.com, git@github.com); test_provenance.py:105 (t@example.com); test_provenance.py:188 (12345+someone@users.noreply.github.com). None is a personal address.
- "[local part of Ludovico's e-mail address]": 0 hits. "gmail": only as the name of the Gmail connector (arms/*/.claude/settings.json:15, arms/*/analyst:4, pilot/tests/test_exposures.py:154). No personal address.
- Key or token patterns (sk-, ghp_, AKIA, github_pat, xox, PEM): no live-looking keys. Fixtures only: the strings [a fake Anthropic key of the test fixture] and [a fake GitHub token of the test fixture] appear in pilot/tests/test_exposures.py of 8 copies: arms/A1 (190, 192), A2 (190, 192), A3 (190, 192), B-try1 (208, 210), B (208, 210), C (208, 210), C-all (208, 210), harness/my-analysis (208, 210). They are obviously fake (sequential alphabet).
- Account and organisation ids: only REDACTED_ACCOUNT_ID and REDACTED_ORGANIZATION_ID placeholders (377 and 350 occurrences). Session UUIDs remain (not personal identifiers).
- MAIN FINDING: the macOS home path "/Users/monacelli" is in 301 tracked files, 16,325 occurrences. Breakdown: arms/*/.claude/settings.json (8 files, e.g. arms/A1/.claude/settings.json:3, 51-64) and harness/my-analysis/.claude/settings.json; logs/ (98 files, incl. logs/control_checks/*.md, logs/verifiche/*/ricevuta.json and log.txt, logs/probes/); arms/*/logs/ (about 190 files, e.g. arms/C-all/logs 75, arms/C/logs 50, arms/B/logs 28, arms/probe/logs 30); arms/C-all/codex/terra/out/run.log; baseline/codex_stderr.txt; prompts/arm_C_probe.md; scores/t13_log.txt. None is in README.md, report/, docs/, arms/README.md or provenance/. The redaction note at README.md:309-311 lists only e-mail, account id and organisation id, so the username is not covered by it.
- Names: beyond "Ludovico Monacelli" (README.md:3) and the cited authors (Dorie, Hill, Shalit, Scott, Cervone; Breznau, Noy, Zhang; Alizadeh; Zheng: docs/design/design-spec.md:18, 63, 76, 245), no personal names found in the scanned docs and control-check files. The instructor's surname is not present (replaced by "the instructor", README.md:319). I cannot verify its absence without knowing the surname.
- Low-risk: docs/design/design-spec-amendment-2026-11-25.md:14 and :41 give the course folder path (~/Documents/Data_Science/20595-business-analytics/...), with no username.

6. Scratch and junk files
- Tracked junk names (.DS_Store, __pycache__, *.pyc, *.bak, *.tmp, *~, *.swp): 0.
- Empty tracked files: 33 = 31 .gitkeep placeholders (intentional) plus 2 real empty files: arms/C-all/logs/verifiche/20261122-005404-668848-task2-inspect-17517/log.txt and arms/C/logs/codex/20261118T102848-astra-spec-gpt-6-astra/last_message.md (the Codex final message of that step is empty; worth a look).
- Files over 10 MB: 0. Largest: arms/C-all/logs/claude/a5ed2b05-e9c0-462b-9c7a-55dcff6eb329.jsonl (about 4.3 MB).
- Working tree: .pytest_cache/ exists in the clone but is gitignored and not tracked (.gitignore covers .venv/, __pycache__/, .pytest_cache/, .DS_Store). git status shows nothing else.

Summary of counts: links 14 (0 broken); backticked paths: 0 broken, 1 minor (error_analysis:217), 2 excluded; rendering: 0 table/fence/backtick errors, 23 long table rows; typos: 0 doubled words, 0 misspellings, 6 British vs 2 American spelling forms; Italian: 1 untranslated quote (VERIFIED.md, 4 lines), 3 glossed quotes, Italian folder and file names; private data: 0 live keys, 8 fake-key fixture files, 1 home-path username in 301 files (main finding), 0 personal addresses; junk: 0 junk names, 2 real empty files, 0 files over 10 MB.
`````

*Redacted in this record (5/12): the string searched for in item 5, the local part of Ludovico's e-mail address, is replaced by its description in the prompt and in the report, and so are the two fake keys of the test fixtures that the report quoted (the build's scan stops on any string shaped like a key); nothing else was changed.*
