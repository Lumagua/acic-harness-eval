# Two rules proposed for the global Bash guard, and one fix at the root

*Note of 5/12: this folder is not part of the experiment (see E40 and R10–R12). It is as committed on 24/11 at 18:49; the root fix below was applied at 18:55 (`logs/remedy-log.md`, R12).*

**For the session that owns `~/Documents/Data_Science/docs/chat/guardia-bash.py`.** Nothing here has been applied: the
guard lives in another repository, and on 24/11/2026 another session was working there. Ludovico decides whether the
rules go in. This folder holds the detection code and tests that three independent verifications (Claude Opus 5.5,
clean context, read-only) wrote and measured on real commands. Their full reports, with prompts, are in
`logs/control_checks/2026-11-24-guard-rule-r10.md`, `-r11.md` and `-r12.md`; the remedies are R10, R11 and R12 in
`logs/remedy-log.md`.

The control session reproduced the three mechanisms in zsh 5.9. It did not redo the counts on the transcripts, and
the wider corpus was only the three newest Data_Science transcripts (about 480 commands).

## What to add to the guard

| Rule | Form | Measured on about 1,180 Bash commands | Code and tests |
|---|---|---|---|
| **R10** `$?` read after a pipeline | **stop**, only when the pipeline ends in an output filter (`tail`, `head`, `grep` without `-q`/`-c`, `cut`, `sed`, `awk`, `sort`, `wc`, `cat`, `tee`, `jq` …) and the next command reads `$?` | 12 distinct commands stopped, all real instances of the error; 0 false positives | `r10/r10.py` (`stato_dopo_una_pipe`), `r10/t_r10.py` (26 cases pass) |
| **R11** `$name:letter` in zsh | **stop**, only for the letters that are zsh modifiers (`a A c e h l P q Q r s t u`, the prefixes `f w g`, `W F` with a delimiter), outside single quotes and quoted heredocs, **inside** double quotes | 9 stopped: 7 real instances and 2 experiments of the verification; 0 false positives | `r11/detect.py` (self-test passes), `r11/letters.zsh` (the letter-by-letter experiment) |

Points the reports insist on:

- **Both rules must read double-quoted text.** The guard's existing helper that blanks quoted strings hides `"exit=$?"`
  and `"$t:logs/x"`, which are exactly the recorded cases. Each code file has its own small scanner for this.
- **R10's message must suggest the file form**, `cmd > "$TMPDIR/out.log" 2>&1; rc=$?; tail -n 40 "$TMPDIR/out.log"; echo
  "exit=$rc"`. `set -o pipefail` and `${pipestatus[1]}` report a failure that is not one when the pipeline ends in
  `head` (SIGPIPE: 141, or 120 from Python).
- **R10 without the filter restriction is wrong:** it stopped `printf … | python3 hook.py; echo "(rc $?)"`, which reads
  on purpose the status of the program at the end of the pipe.
- **R11 on every letter is wrong:** `"$t:mistakes.md"` and `"$t:plan.md"` ran correctly (`:m` and `:p` are not
  modifiers). `$host:dir` is safe, `$host:tmp/x` is not.
- The messages proposed in the reports are in Italian, like the guard's own.
- `r10/scan.py`, `r11/scan.py`, `r12/corpus.py` and `r12/measure.py` are the scripts that ran the detectors over the
  transcripts. They read `~/.claude/projects/…` and are kept to repeat the measure, not to be added to the guard.

## `ls`: fix the cause instead (R12)

In the agent's shell `ls` is an alias for `eza` (`~/.zshrc`, lines 17–21, copied into Claude Code's shell snapshot).
The proposed rule (stop `$(ls …)` and `ls -l | awk`) aimed at the rarer failures. The common one: **`ls` with no folder
prints nothing or hangs**, because eza reads file names from stdin when stdin is not a terminal. 16 commands in the
transcripts were broken this way, one of them for 120 seconds.

- **Root fix, for Ludovico to make in his own profile** (line 17 of `~/.zshrc`):

  ```zsh
  if command -v eza >/dev/null && [[ -z ${CLAUDECODE-} ]]; then
  ```

  His terminal keeps eza; the agent's shell gets the system `ls`. `CLAUDECODE` is set in the agent's shell. **Not
  verified:** that it is already set when Claude Code builds the snapshot of the profile. Check in a new session:
  `type ls` must say `/bin/ls`. With the fix, the guard's existing rule on `ls -t` / `ls -D` is no longer needed.
- **Fallback, only if the root fix does not take:** `r12/r12.py` and `r12/test_r12.py` (56 cases pass): stop `ls`,
  `ll`, `la` with no path operand; stop `ls -l… | awk`; warn on `$(ls …)`. It conflicts with an existing test,
  `test_ls_e_eza_ferma_t_e_D` in `tests/test_guardie.py`, which requires `ls`, `ls -la` and `ls -1` to pass: those
  commands are in fact broken, so that list would have to change.
- `find` and `grep` are also replaced (by `bfs` and `ugrep`), by functions that Claude Code itself appends to the
  snapshot: `~/.zshrc` cannot remove them. `command find` bypasses them.

## What the rules will still miss

- R10: the same mistake without `$?` (`if a | tail; then`, `a | tail || echo FAIL`); pipes inside `bash -c '…'`; a
  filter not in the list. Naming `pipefail` or `pipestatus` anywhere in the command switches the rule off.
- R11: `zsh -c '…$t:l…'`; special parameters (`$?`, `$#`) followed by a modifier; a deliberate unbraced modifier
  (`$f:t`) is stopped and must be written `${f:t}`.
