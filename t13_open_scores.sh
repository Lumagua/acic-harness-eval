#!/bin/bash
# T13: open the scores of all arms together and write every table of the analysis plan (plan, section 9).
# Run by Ludovico, not by an agent:   bash t13_open_scores.sh
#
# Order:
#   1. prereg_check.py: seals, frozen arms, reference arms, date. If anything fails, nothing is scored.
#   2. R-OLS first and alone: its errors are the fill for an unanswered dataset, so it has no fallback itself.
#   3. Every other arm with --fallback R-OLS. score.py repeats the check of step 1 before each arm.
#   4. The confirmatory comparison with the command of the plan (section 3).
#   5. The transcript search for P7, then analysis.py.
# Everything printed is also kept in scores/t13_log.txt. Ludovico's own recomputation of the headline number
# (recompute_headline.py, done criterion 2) is run after this, by him.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
ARMS_ROOT="$HOME/acic-arms"

"$PY" prereg_check.py

mkdir -p scores
{
  echo "T13 started $(date '+%Y-%m-%d %H:%M:%S %z'); acic-eval at $(git rev-parse --short HEAD)"
  "$PY" score.py score R-OLS answers/R-OLS
  for arm in R-BART R-BART-plain; do
    "$PY" score.py score "$arm" "answers/$arm" --fallback R-OLS
  done
  for arm in A1 A2 A3 B C C-all; do
    "$PY" score.py score "$arm" "$ARMS_ROOT/$arm/answers" --fallback R-OLS
  done
  "$PY" score.py compare B A1 A2 A3 --reps 10000 --seed 20261116
  "$PY" p7_search.py
  "$PY" analysis.py
  echo "T13 ended $(date '+%Y-%m-%d %H:%M:%S %z')"
} 2>&1 | tee scores/t13_log.txt
