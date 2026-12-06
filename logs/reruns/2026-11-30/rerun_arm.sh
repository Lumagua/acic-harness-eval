#!/bin/sh
# Re-run of a frozen arm's measurement script by the control session, in a copy outside the arm.
#   sh rerun_arm.sh <arm> <tag> [args of 07_measure.py]
# The copy is the arm's tree at its freeze tag (git archive); the input files are the evaluator's agent_data/measure;
# the interpreter is the arm's own virtual environment. The frozen answers are set aside and compared with the new ones.
set -e
ARM=$1; TAG=$2; shift 2
SRC=$HOME/acic-arms/$ARM; W=$HOME/acic-final-review/rerun/$ARM
rm -rf "$W"; mkdir -p "$W"
git -C "$SRC" archive "$TAG" | tar -x -C "$W"
mv "$W/answers" "$W/answers_frozen"; mkdir -p "$W/answers" "$W/data/raw"
ln -s $HOME/Documents/acic-eval/agent_data/measure "$W/data/raw/measure"
cd "$W"
echo "arm $ARM at $TAG ($(git -C "$SRC" rev-parse "$TAG^{commit}")); started $(date '+%Y-%m-%d %H:%M:%S')"
"$SRC/.venv/bin/python" --version
/usr/bin/time -p "$SRC/.venv/bin/python" src/07_measure.py "$@" > rerun_stdout.txt 2>&1; echo "exit of 07_measure.py: $?"
tail -3 rerun_stdout.txt
echo "files: frozen $(find answers_frozen -type f ! -name .gitkeep | wc -l | tr -d ' '), rerun $(find answers -type f | wc -l | tr -d ' ')"
if diff -r -x .gitkeep answers_frozen answers > diff.txt; then echo "RERUN IDENTICAL to the frozen answers (diff -r)"; else echo "DIFFERENT: $(wc -l < diff.txt) lines of diff"; head -5 diff.txt; fi
echo "ended $(date '+%Y-%m-%d %H:%M:%S')"
