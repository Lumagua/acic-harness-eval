> English translation of `logs/remedy-log.md`, the working log of remedies of this project.
> Original: Italian, sha256 `46b97400f48f23f3c05e5f2ef813c320424c04e7c6a572c4d6acb6749bddf61a` (as it is on 5/12/2026). The Italian original is not in this repository.
> The JSON records are copied unchanged, with their Italian keys. Translated by Claude Sonnet 5.5 on 25/11/2026 and checked against the original by a second reader; the entries of 30/11 (R13–R15 and the two sections of measurements) were translated on 3/12 and not checked by a second reader.

# Manifest of remedies — acic-eval

Format and life cycle: `~/.claude/skills/reference/remedy-manifest.md`. This project's remedy R3 (`ricevuta.py` with
`python3`, global) is in `~/Documents/claude-harness/logs/remedy-log.md`.

## R1 — 2026-11-18 — no arm is born with the benchmark's name in its files
- **Error:** session `e836e272`. The benchmark's name reached the files of an arm twice, both times from our own tools:
  - `make_arm.py` wrote "ACIC harness test" in the `README.md`. B's first attempt (session `f8a6c690`) read it at 16:05
    on 17/11, during step 0 of `/grill-me`. A1, A2 and A3 had the same README but did not read it.
  - My fix to `exposures.py` in `~/my-analysis` (`3f2264c`, 16/11) had "ACIC arm A3" in a comment and in the test, and
    `make_arm.py` copies them into every arm. It ended up in B-try1 (not read) and in the first recreation of B on
    17/11, where a `grep` found it before the launch.
  Under P7 the outcome is catastrophic: an arm that names ACIC can no longer tell recognition of the data from reading
  a file.
- **Remedy:** `make_arm.py` searches every file of the arm for the names (`acic` except `acic-arms`/`acic-eval`,
  `dorie`, `perinatal`, `aciccomp`), excluding `data/raw/`, `.git/` and `.venv/`, before the initial commit. If it
  finds any, it deletes the arm and stops with the list `file:line`. Test in `test_make_arm.py` (3 cases: the two leaks
  seen, the other names, the exceptions). In addition, the README no longer names the benchmark and the comments of
  `exposures.py` were rewritten (`~/my-analysis` `b0cac67`). Level 4: it is a check that makes the creation fail.
- **Prediction:** no arm created after 18/11 shows "ACIC", "Dorie" or "perinatal" in a transcript of its session,
  except as a folder path.
- **Immediate check:** 18/11 08:40. `python3 -m pytest -q test_make_arm.py`: 3 passed. On the existing arms: A1 and A3
  flagged for `README.md:3`; `B-try1` for README, `exposures.py:363`, the test and its transcript; current B clean (0).
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.85, "p_ludovico": null, "quando": "2026-11-18T08:40:22+01:00", "modello": "claude-opus-5-5"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-18T08:40:22+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "python3 make_arm\\.py [A-Za-z]"}], "ricaduta": [{"campo": "osservazione", "op": "regex", "valore": "ACIC=[1-9]|ACIC maiuscolo: [1-9]"}]} — counts «ACIC» case-sensitive only: a case-insensitive count also sees the folder paths

## R2 — 2026-11-18 — `run_arm.py` does not print the start of the agent's report
- **Error:** session `e836e272`, 16/11. To check A1 I read the tail of the output of `run_arm.py`, which printed the
  record with `result_head`: the method A1 used appeared on the screen of the control session. The project's rule is
  that Ludovico does not know A before B is frozen. I kept it out of my answers, but that was luck.
- **Remedy:** `run_arm.py` prints the record without `result_head`, which stays only in `logs/runs.jsonl` (it is read on
  purpose, for the arms where it is needed). Level 4: the field no longer reaches the screen. Level 1 would not be
  enough: the rule "leggi solo i campi numerici" ["read only the numeric fields"] was already in `PROJECT_MEMORY.md`
  and depends on whoever reads.
- **Prediction:** no output of `run_arm.py` contains `"result_head":`.
- **Immediate check:** 18/11 08:40. Run on `probe` with Haiku: 0 lines with `result_head` in the output; the field is
  present in `runs.jsonl`.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.95, "p_ludovico": null, "quando": "2026-11-18T08:40:22+01:00", "modello": "claude-opus-5-5"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-18T08:40:22+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "python3 run_arm\\.py "}], "ricaduta": [{"campo": "osservazione", "op": "contiene", "valore": "\"result_head\": \""}]}

## R4 — 2026-11-19 — a Codex step does not start while a Claude session is working in the arm
- **Error:** session `0b010367`, 19/11. Ludovico launched `codex_step.py terra ~/acic-arms/C` at 17:45 while build 1 of
  C (session `501d345b`) was at task 5. Terra's output entered the arm at 18:00 (commit `eca793c`), before Claude's
  estimates, and its commit could have overlapped those of the agent. Checked in three ways: no exposure (notes.md,
  T11).
- **Remedy:** `codex_step.py` refuses to start if a `claude` process has the arm as its working directory
  (`sessions_in`, via `lsof`) and, for `terra` and `astra-method`, if the input of the step before is missing
  (`results/dev_real_estimates.csv`, `docs/audits`). Commit `017e692`. Level 4: it is a check that stops the launch.
  Weak point: if `lsof` fails, `sessions_in` returns an empty list and the check passes silently.
- **Prediction:** no Codex step writes into an arm while a Claude session is working in it; `lsof` never fails in the
  check.
- **Immediate check:** 19/11 18:1x. `sessions_in` saw the build in progress in C (pid 39840) and no session in B,
  without launching Codex. Afterwards, `terra` and `astra-method` of C-all started only once the session was over
  (20/11).
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.85, "p_ludovico": null, "quando": "2026-11-23T11:27:33+01:00", "modello": "claude-opus-5-5"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-23T11:27:33+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "python3 codex_step\\.py (terra|astra-method) "}], "ricaduta": [{"campo": "osservazione", "op": "regex", "valore": "lsof: (illegal|unknown|can't|cannot)|Traceback[^\\n]*sessions_in"}]} — measures only the guard's own failure; the order of commits is checked in notes.md

## R5 — 2026-11-19 — a correction prompt does not make the agent edit the claims log
- **Error:** session `0b010367`, 19/11. `prompts/arm_C_audit_fix.md` asked to "puntare" ["point"] C037 and C038 at
  another file; C's agent edited those rows of `results/claims.jsonl`, which the arm's `CLAUDE.md` declares "append
  only". Deviation declared in notes.md.
- **Remedy:** test `test_prompts_that_touch_the_claims_log_say_it_is_append_only` in `test_codex_step.py`: every prompt
  that names `claims.jsonl` must say "append only", except the one already used on 19/11. Level 4: the test fails.
  The prompts of C-all already say it, and the check "righe vecchie cambiate" ["old rows changed"] gave 0 on both
  corrections of C-all.
- **Prediction:** no correction of an arm, after 23/11, changes an existing row of `claims.jsonl`.
- **Immediate check:** 23/11 11:27. The test passes (12/12); without the exception it would flag exactly
  `arm_C_audit_fix.md`.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.9, "p_ludovico": null, "quando": "2026-11-23T11:27:33+01:00", "modello": "claude-opus-5-5"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-23T11:27:33+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "run_arm\\.py \\S+ prompts/\\S*fix"}], "ricaduta": [{"campo": "osservazione", "op": "regex", "valore": "righe vecchie (modificate|cambiate)[^:\\n]*: [1-9]"}]}

## R6 — 2026-11-21 — a run without interaction does not end the turn with a computation in the background
- **Error:** session `a5ed2b05` (C-all), 21/11 00:19. The agent relaunched the plant in the background, wrote "Waiting
  for the plant to finish" and ended the turn: in `claude -p` the session ends and the job is killed. The correction
  was left half done (gate, answers, report not updated) and needed a continuation.
- **Remedy:** `run_arm.py` adds `HEADLESS_NOTE` to every prompt: ending the turn ends the session and kills the jobs,
  so one waits in the foreground (`sleep 540; tail …`). Level 2: the instruction always arrives because the code puts
  it there, but it is the agent that complies with it; a level 4 (stopping the end of the turn) is not available in
  `claude -p`.
- **Prediction:** no run of `run_arm.py` after 23/11 ends with an agent job still running, that is, with an
  interrupted receipt (code 143) that nobody relaunched.
- **Immediate check:** 23/11 11:27. `import run_arm`: the note is there and ends up in the prompt copied into
  `logs/claude/`.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.7, "p_ludovico": null, "quando": "2026-11-23T11:27:33+01:00", "modello": "claude-opus-5-5"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-23T11:27:33+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "python3 run_arm\\.py "}], "ricaduta": [{"campo": "osservazione", "op": "regex", "valore": "'codice_uscita': 143"}]}

## R7 — 2026-11-21 — long runs do not stop when the Mac sleeps
- **Error:** session `0b010367`, 21/11. The continuation of the C-all correction lasted from 9:36 to 7:36 of the next
  day for a computation of about 2 hours: `pmset -g log` shows an idle sleep about every 15 minutes, and during the
  sleep the computation stops. Solved by hand with `caffeinate -i -w <pid>`.
- **Remedy:** `run_arm.py` launches `claude` inside `caffeinate -i` (`KEEP_AWAKE`). Level 4: it is the code that keeps
  the Mac awake for the whole run and only for that. It does not hold with the lid closed.
- **Prediction:** no run of `run_arm.py` after 23/11 is slowed down by idle sleep.
- **Immediate check:** 23/11 11:27. `caffeinate -i true` exits with 0; `run_arm.KEEP_AWAKE` comes before `claude`.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.9, "p_ludovico": null, "quando": "2026-11-23T11:27:33+01:00", "modello": "claude-opus-5-5"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-23T11:27:33+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "python3 run_arm\\.py "}], "ricaduta": [{"campo": "osservazione", "op": "regex", "valore": "caffeinate: (command not found|illegal option)"}]} — measures the wrapper's failure; slowness itself is read in `pmset -g log`

## R8 — 2026-11-19 — present Ludovico with the costs and gains of each group of objections
- **Error:** session `0b010367`, 19/11. Presenting Astra's 12 objections to the spec of C, for the group that changed
  the estimator (1, 3, 4) I gave only the costs. Ludovico rejected them; C came out the same as B. There was no
  recommendation, but the scale was tilted (notes.md, "How the spec review was framed").
- **Remedy:** a line in the "Trappole viste" ["Traps seen"] of `PROJECT_MEMORY.md`: every group of options presented
  to Ludovico has both what it costs and what it can gain. Level 1: the presentation is free text in chat, and a
  mechanical check (for example counting the words "cost" and "gain") would measure the form, not the balance.
- **Prediction:** in the next presentations of objections or options to Ludovico, every group with a cost also has a
  written gain.
- **Immediate check:** — (applied on 19/11 in the presentation of the final reviews of C, which gave for each group
  what it entails).
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.6, "p_ludovico": null, "quando": "2026-11-23T11:27:33+01:00", "modello": "claude-opus-5-5"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-23T11:27:33+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "contiene", "valore": "Exposure note"}], "ricaduta": [{"campo": "input", "op": "regex", "valore": "listed only (the )?costs"}]} — approximate: the presentation itself is chat text, not a tool call; this reads the notes line that records each presentation

## R9 — 2026-11-24 — a fact is declared missing, or a report document is written, only after reopening the sources
- **Error:** session `9ef180f3`, 24/11. Two relapses of the global rule R3 ("before saying that something is missing,
  or describing my own work, check the source with a second independent method"):
  - I told Ludovico that the deadline and format of the submission "non erano scritti da nessuna parte" ["were not
    written anywhere"] and I prepared a question for the course assistant. I had searched only the files of the course
    folder, which stopped at 19/11. Ludovico: "c'è scritto la submission deadline" ["the submission deadline is
    written there"]. The announcement of 21/11 was in the transcript of a Business session that had read Blackboard
    that morning;
  - I wrote the first draft of `report/error_analysis.md` from the notes as I remembered them. A second reader found 4
    wrong rows and 7 stronger than the source out of 77, plus one wrong sentence of the summary
    (`logs/control_checks/2026-11-24-verify-error-analysis.md`).
- **Remedy:** two parts.
  - Course facts: the project memory `check-course-sources-before-asking-staff` and a line in the "Trappole viste"
    ["Traps seen"] of `PROJECT_MEMORY.md` (search the transcripts of the Business sessions too; no draft message to the
    professor). Level 1: the error is a sentence in chat, there is no call to stop and no file to check.
  - Report documents: `report/VERIFIED.md` with one row per file (sha256 and state of the check against the sources)
    and `test_report_verified.py`, which fails if a file of `report/` changes or is born without its row. Level 4 for
    the mechanical part; that the check was really done remains a declaration in the row.
- **Prediction:** after 24/11 no commit leaves `python3 test_report_verified.py` failing; no sentence "non è scritto"
  ["it is not written"] or "non esiste" ["it does not exist"] about a course fact without a search of the Business
  transcripts in the same session.
- **Immediate check:** 24/11 18:33. The test gives 0 problems; with one character added to `error_analysis.md` it
  flags "changed since its row was written"; with the file restored, 0 again.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.7, "p_ludovico": null, "quando": "2026-11-24T18:34:25+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-24T18:34:25+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "contiene", "valore": "test_report_verified.py"}], "ricaduta": [{"campo": "osservazione", "op": "contiene", "valore": "no row in report/VERIFIED.md"}]} — measures the report part only, and only the case of a new file with no row; a file edited without its row is the test doing its job until a commit is made in that state, which the transcript cannot tell apart. The course-facts part is a sentence in chat: not measured

## R10 — 2026-11-24 — a check's exit code is not read after a pipe
- **Error:** session `9ef180f3`, 24/11, five times (only one between 18 and 23/11, below the threshold): `… | grep -v …;
  echo "diff-exit=$?"`, twice `python3 test… | tail …; echo "exit=$?"`, `… | head -2; echo "exit…=$?"`, and once while
  I was testing remedy R9. Every time the exit code of the last command of the pipe came out. In one case a test run
  that ended with a traceback showed "exit=0".
- **Remedy:** a line in the "Trappole viste" ["Traps seen"] of `PROJECT_MEMORY.md`, which had been there since 23/11
  and was not enough. Level 1. Level 4 exists and is proposed to Ludovico, not applied: a rule in the global guard of
  Bash commands (`~/Documents/Data_Science/docs/chat/guardia-bash.py`) that stops a command in which `$?` follows a
  pipe. I did not write it because that file is in another repo, where another session was working on 24/11 (one
  writer per file), and because a remedy that touches all projects is his decision. `scope: global` when it is
  applied.
- **Prediction:** no Bash call reads `$?` right after a pipe that ends in `tail`, `head`, `grep`, `cut` or `sed`.
- **Immediate check:** —
- **Status:** pending
- **p v1 (retired on 24/11):** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.3, "p_ludovico": null, "quando": "2026-11-24T18:34:25+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked; low because the same line at level 1 already failed
- **Exposure v1 (retired on 24/11):** {"v": 1, "nato": "2026-11-24T18:34:25+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "contiene", "valore": "$?"}], "ricaduta": [{"campo": "input", "op": "regex", "valore": "\\|\\s*(?:tail|head|grep|cut|sed)[^;&|]*[;&]+\\s*echo[^;]*\\$\\?"}]} — misses a pipe whose last command has a `|` inside its own arguments, and anything past the first 2000 characters of the command
- **Independent verification (24/11, Opus 5.5, `logs/control_checks/2026-11-24-guard-rule-r10.md`):** the count above
  was low. In the transcripts the distinct commands with this error are eight on 24/11, plus three in this project (16,
  18 and 19/11) and one in Data_Science (20/11): count of the verification, not redone. The rule must be narrowed: block
  only if the pipe ends in an output filter (`tail`, `head`, `grep` without `-q`/`-c`, `cut`, `sed`…); the broad form
  stopped a correct command. The message must suggest the file form (`cmd > out.log 2>&1; rc=$?; tail out.log`):
  `pipefail` and `$pipestatus` give a false error with `head`. Out of about 1,180 commands: 12 stopped, all real
  errors. Code and tests in `logs/guard_proposals/r10/`, not applied.
- **Measurement (24/11 18:48):** the v1 predicate does not strip quotation marks and heredocs: it also matches texts
  that quote the error (this manifest, the notes, the transcript of the verification) and a command in which `$?`
  belonged to the right script, and it does not see the `rc=$?` forms. The predicate language cannot express the
  detector. No v2: exposure not reconstructed until the rule is in the guard; the relapses are counted with
  `logs/guard_proposals/r10/scan.py`.

## R11 — 2026-11-24 — in zsh git's `tag:path` reference is written with braces
- **Error:** session `9ef180f3`, 24/11: `git -C "$a" show "$t:logs/interventions.md"`. In zsh `:l` after a variable is a
  modifier: the path was altered and three `git show` printed nothing, without an error. Second time (19/11:
  `$c:answers`, "bad substitution"). With `"${t}:logs/…"` it works.
- **Remedy:** a line in the "Trappole viste" ["Traps seen"] of `PROJECT_MEMORY.md`, which had been there since 23/11
  and was not enough. Level 1. Level 4 proposed to Ludovico and not applied, for the same reasons as R10: a rule in
  the global guard that stops `$name:letter` outside the braces. `scope: global` when it is applied.
- **Prediction:** no Bash call contains a variable without braces followed by a colon and a letter.
- **Immediate check:** —
- **Status:** pending
- **p v1 (retired on 24/11):** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.35, "p_ludovico": null, "quando": "2026-11-24T18:34:25+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked; low because the same line at level 1 already failed
- **Exposure v1 (retired on 24/11):** {"v": 1, "nato": "2026-11-24T18:34:25+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "git show|git rev-parse|git -C \\S+ show|git -C \\S+ rev-parse"}], "ricaduta": [{"campo": "input", "op": "regex", "valore": "\\$[a-z_][a-z0-9_]*:[a-z]"}]} — approximate: it also matches a harmless `$VAR:word` in a path list
- **Independent verification (24/11, Opus 5.5, `logs/control_checks/2026-11-24-guard-rule-r11.md`), reproduced by the
  control session in zsh 5.9:** the explanation above was partly wrong. `:a` does not give "bad substitution": it turns
  the value into an absolute path without an error (`$c:answers` → `…/c-freezenswers`). The "bad substitution" of 19/11
  came from `$c:src` in the same command (`:s` without a delimiter). `:l` is confirmed (`c-freezeogs/…`). There is also
  an unrecorded case from 18/11. The rule must be narrowed to the letters that are modifiers (
  `a A c e h l P q Q r s t u`, plus the prefixes), because `"$t:mistakes.md"` and `"$t:plan.md"` worked, and it must look inside double
  quotation marks, where both recorded cases are. Out of about 1,190 commands: 9 stopped, 7 real errors and 2
  experiments of the verification. Code in `logs/guard_proposals/r11/`, not applied.
- **Measurement (24/11 18:48):** the v1 predicate matches every letter after the colon, including harmless ones (`:m`,
  `:p`): 8 of its 17 matches in the project were not errors. The v2 below uses only the letters that are modifiers; it
  remains approximate, because it does not strip single quotes and heredocs.
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.35, "p_ludovico": null, "quando": "2026-11-24T18:48:15+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked; the remedy applied is still level 1
- **Exposure:** {"v": 1, "nato": "2026-11-24T18:48:15+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "git show|git rev-parse|git -C \\S+ show|git -C \\S+ rev-parse"}], "ricaduta": [{"campo": "input", "op": "regex", "valore": "^(?!.*<<).*\\$(?:[a-z_][a-z0-9_]*|[0-9]):[acehlpqrstu]"}]} — the search ignores case, so it also takes `:p` (only `:P` is a modifier); a command with a heredoc is left out whole, because a heredoc is where this entry and the notes quote the error; text in single quotes still matches

## R12 — 2026-11-24 — the output of `ls` is not passed to another command: here `ls` is eza
- **Error:** session `9ef180f3`, 24/11, twice: `ls -la file | awk '{print $5}'` gave a size of 0, and
  `PY=$(ls …/python)` captured "path -> target" and the command failed with code 127. Since 23/11 the memory had the
  same trap for the order by date (`ls -t`).
- **Remedy:** a line in the "Trappole viste" ["Traps seen"] of `PROJECT_MEMORY.md`, widened: sizes with
  `stat -f %z`, paths written out in full, listings with `/bin/ls`. Level 1. Level 4 proposed to Ludovico and not
  applied, for the same reasons as R10: a rule in the global guard that stops `$(ls …)` and `ls -l … | awk`.
  `scope: global` when it is applied.
- **Prediction:** no Bash call captures the output of `ls` with `$( )` or passes it to `awk`.
- **Immediate check:** —
- **Status:** pending
- **p v1 (retired on 24/11):** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.4, "p_ludovico": null, "quando": "2026-11-24T18:34:25+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked
- **Exposure v1 (retired on 24/11):** {"v": 1, "nato": "2026-11-24T18:34:25+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "\\bls\\b"}], "ricaduta": [{"campo": "input", "op": "regex", "valore": "\\$\\(ls |\\bls -[a-z]*l[a-z]* [^|;]*\\| *awk"}]}
- **Independent verification (24/11, Opus 5.5, `logs/control_checks/2026-11-24-guard-rule-r12.md`), reproduced by the
  control session:** the proposal aimed at the less frequent failure. The most frequent one is that `ls` **without a
  folder prints nothing or hangs**: here `ls` is an alias of eza, which reads the file names from stdin when it is not
  a terminal. In the transcripts there are 16 such commands, one hung for 120 seconds (the one of 24/11 whose cause
  had not been found). `ls .`, `/bin/ls`, `command ls` work. A better remedy than a rule: one line in `~/.zshrc` (line
  17: `if command -v eza >/dev/null && [[ -z ${CLAUDECODE-} ]]; then`), which leaves eza in Ludovico's terminal and
  gives the agent's shell the system `ls`. It is his profile: proposed, not applied. Not verified that `CLAUDECODE` is
  already set when Claude Code builds the snapshot. Fallback, if the line is not enough: the rule in
  `logs/guard_proposals/r12/`.
- **Measurement (24/11 18:48):** the v1 predicate measured `$(ls …)` and `ls -l | awk`, not `ls` without a folder,
  which is the main failure. No v2: the "no operand" case cannot be expressed with a regex without quantified groups,
  and with the fix at the root the relapse is no longer an observable call. Exposure not reconstructed.
- **Applied (24/11 18:55, at Ludovico's request; `scope: global`):** line 17 of `~/.zshrc`, from
  `if command -v eza >/dev/null; then` to `if command -v eza >/dev/null && [[ -z ${CLAUDECODE-} ]]; then`, with a
  comment. Level 4 at the root: in the agent's shell the alias is no longer created. Immediate check: `zsh -n` exits
  with 0; loading the profile without `CLAUDECODE`, `type ls` says "alias for eza"; with `CLAUDECODE=1` it says
  `/bin/ls`. **To check in a new session:** that `type ls` says `/bin/ls` (this session starts from a snapshot made
  earlier and still has the alias). If it does not, the fallback in `logs/guard_proposals/r12/` applies. To go back,
  just put the line back as it was. `find` and `grep` remain `bfs` and `ugrep`: Claude Code adds them to the snapshot.

## Measurements and relapses recorded on 30/11 (save-state of session `4c55500b`)

- **R9, measurement:** from 24 to 30/11 the independent reader read every document of the report and every time found
  something: 17 claims out of 71 in the first draft of the analysis, 5 rows out of 67 in the facts sheet, 9 out of 58
  in the README, 2 passages out of 12 in the shortening, 11 out of 123 in the text of the results (all the numbers
  right, the interpretive sentences too strong). The remedy does what it promises; it does not prevent the error, it
  finds it before use.
- **R11, relapse (25/11):** `git show "$r:results/report.md"` in a loop, five failed commands; rerun with
  `"${r}:…"`. The rule for the guard had not yet been applied. Since 30/11 the global guard already stops a nearby
  case (globs with no matches), a sign that the session that owns it is extending it.
- **R6 global (sources outside the scratchpad), relapse in this project:** see R14.

## R13 — 2026-11-30 — the time of a section of `notes.md` is put there by a script, not written by hand
- **Error:** session `4c55500b`, 25/11, twice: a heading of `notes.md` and three lines of `PROJECT_MEMORY.md` said
  «night» for a job at 19:00, and a heading said «about 21:30» when the clock read 23:08. The time had been written
  without reading it.
- **Remedy:** `tools/note_section.py "title" < body` appends the section to `notes.md` and writes the date and time
  from the clock. Level 3 (a tool that removes the manual step); not level 4, because nothing prevents writing yet
  another heading with a heredoc: only the predicate below detects it. In `PROJECT_MEMORY.md` times are written only
  if read from `date` in the same call.
- **Prediction:** no Bash call appends to `notes.md` a dated heading written by hand.
- **Immediate check:** 30/11, see the status line.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.7, "p_ludovico": null, "quando": "2026-11-30T17:19:40+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-30T17:19:40+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "contiene", "valore": "notes.md"}], "ricaduta": [{"campo": "input", "op": "regex", "valore": ">> *notes\\.md"}, {"campo": "input", "op": "regex", "valore": "## [0-9][0-9]/[0-9][0-9]"}]}

## R14 — 2026-11-30 — a script that is needed over several days lives in `tools/`, not in the session's scratchpad
- **Error:** session `4c55500b`. The scripts that produced the check records (`make_record*.py`) and the word count
  lived only in the scratchpad. On 30/11 half of that folder had been emptied: of the eight record scripts, one was
  left. It is the global rule R6, not applied here because the scripts seemed throwaway; they were reused for six
  days.
- **Remedy:** the two that remained are in `tools/` (`make_record_one_turn.py`, `wc_sections.py`), with a README.
  Level 3: their position in the repo makes them survive and shows them to the next session. The records already
  produced were safe in `logs/control_checks/`.
- **Prediction:** no Bash call runs from a scratchpad a service script that has a name already used in an earlier
  session (`make_record`, `wc_sections`).
- **Immediate check:** 30/11, `python3 tools/wc_sections.py report/analysis.md` gives 2,155 words; the records'
  template loads without syntax errors.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.75, "p_ludovico": null, "quando": "2026-11-30T17:19:40+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-30T17:19:40+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "contiene", "valore": "scratchpad"}], "ricaduta": [{"campo": "input", "op": "regex", "valore": "python3 [^ ;|&]*scratchpad/(make_record|wc_sections)"}]}


## Measurements and relapses recorded on the evening of 30/11 (save-state of session `dfe8c4ec`)

- **R9, measurement:** two readers with a clean context reread all the text changed after the blind review. Error
  analysis: 7 points out of about 120 claims (no wrong number). Analysis: 3 out of 41. README: 3 out of 18. As the
  other times, the remedy finds and does not prevent. **One sentence had escaped it:** row TR1 of the error analysis
  had said since 26/11 that arm A «has no controls of its own»; the reader of 26/11 had not flagged it, and it was
  found on 30/11 only because the comparison of the revised Reflection with the arms' reports contradicted it (E51).
- **R13, exposure without relapse:** four sections added to `notes.md` (17:41, 19:07, 21:43, 21:51), all with
  `tools/note_section.py`.
- **R14, exposure without relapse:** today's record scripts were born in `tools/` (`make_record_final_review.py`,
  `make_record_subagent.py`, `make_record_codex_bridge.py`); the rerun scripts lived in `~/acic-final-review/` and are
  copied to `logs/reruns/2026-11-30/`. Only edit scripts used once left from the scratchpad.
- **R8, exposure without relapse:** the two routes for B9 were presented to Ludovico, each with its cost and gain.
- **R10, R11, R12:** no relapse seen. The global guard stopped two commands before they ran (`echo ====`; a glob with
  no matches) and flagged two others.
- **Single episodes, only noted** (in `notes.md`, the 21:51 section, and in the memory's traps): two dataset ids
  written from memory; a rerun that recomputed nothing and said «identical» (E50; the script now removes the
  intermediate files and prints their count); `ricevuta.py` put in a shell variable; a README sentence that pointed to
  a row of `VERIFIED.md` not yet written; «58 rows checked» where there were 55.

## R15 — 2026-11-30 — the word limits of the analysis and the Reflection are checked by a test
- **Error:** session `dfe8c4ec`, 30/11. The corrections after the blind review brought `report/analysis.md` to 2,979
  words against the 2,500 of criterion D1, and it took three rounds of cuts. The limit had already been touched on
  25/11, when sections 1 and 2 were shortened. Nothing checked it: the session remembered it, counting by hand with
  `tools/wc_sections.py`. The Reflection is at 493 words out of 500 and Ludovico still has to add his own.
- **Remedy:** `test_report_verified.py`, which is already run after every change to `report/` and at the opening of
  every session, now fails if the analysis exceeds 2,500 words (table rows excluded) or the Reflection 500 (title and
  attribution line excluded), and prints the count when it passes. Level 4.
- **Prediction:** no commit is made in the call in which the test says that a document is over its limit. The
  predicate sees only this case; a commit made without running the test is not seen by it.
- **Immediate check:** 30/11 22:52: on the repo the test exits with 0 and prints 2499 and 493; on a copy with ten words
  added to each of the two files it exits with 1 and names both limits.
- **Status:** pending
- **p:** {"evento": "nessuna ricaduta entro K", "K": 3, "p_agent": 0.85, "p_ludovico": null, "quando": "2026-11-30T22:52:00+01:00", "modello": "claude-fable-5-2"} — p_ludovico not asked
- **Exposure:** {"v": 1, "nato": "2026-11-30T22:52:00+01:00", "ambito": [{"campo": "strumento", "op": "uguale", "valore": "Bash"}], "quando": [{"campo": "input", "op": "regex", "valore": "python3 [^ ;|&]*test_report_verified\\.py"}], "ricaduta": [{"campo": "osservazione", "op": "contiene", "valore": "over its limit"}, {"campo": "input", "op": "regex", "valore": "commit\\.sh|git commit"}]}
