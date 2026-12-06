#!/bin/bash
# Repeats the comparison of the two transcriptions of the paper's figures (task T7) without touching the tracked files:
# compare.py runs on copies in a temporary folder, and its two outputs must be byte-identical to baseline/agreed.csv and
# baseline/to_check.csv. Run from the repository root, under a receipt:
#   python3 ~/.claude/skills/reference/ricevuta.py esegui --id transcription --input baseline -- bash baseline/verify_transcription.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python3}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp baseline/claude_subagent.csv baseline/codex_sol.csv "$tmp/"
"$PY" baseline/compare.py "$tmp/claude_subagent.csv" "$tmp/codex_sol.csv"
cmp "$tmp/agreed.csv" baseline/agreed.csv
cmp "$tmp/to_check.csv" baseline/to_check.csv
agreed=$(($(wc -l < baseline/agreed.csv) - 1))
to_check=$(($(wc -l < baseline/to_check.csv) - 1))
echo "outputs identical to the tracked files: $agreed reads agreed, $to_check to check"
