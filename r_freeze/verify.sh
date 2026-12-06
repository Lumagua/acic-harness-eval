#!/bin/bash
# Verifies the frozen answers of the reference arms: every file hashes as in r_freeze/SHA256SUMS, no extra answer
# file exists, and the format of TASK.md holds. Run from the repository root. Reads the agent data, never the truth.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python3}
shasum -a 256 -c --quiet r_freeze/SHA256SUMS
listed=$(wc -l < r_freeze/SHA256SUMS | tr -d ' ')
present=$(ls answers/R-BART/satt.csv answers/R-BART-plain/satt.csv answers/R-OLS/satt.csv \
             answers/R-BART/ite/*.csv answers/R-BART-plain/ite/*.csv answers/R-OLS/ite/*.csv | wc -l | tr -d ' ')
echo "hashes OK: $listed files listed, $present present"
[ "$listed" = "$present" ]
for arm in R-BART R-BART-plain R-OLS; do
  "$PY" check_R_answers.py "answers/$arm"
done
