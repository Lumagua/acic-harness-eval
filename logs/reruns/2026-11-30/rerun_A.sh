#!/bin/sh
# Re-run of a frozen A run's own pipeline on three measurement datasets, by the control session, in a copy outside the
# arm (the arm's tree at its commit, by git archive). R is 4.2.3, the version the arms ran with on 16/11: the machine's
# default R was changed to 4.4.0 on 29/11, so R is started from a copy of its launcher that points to 4.2.
#   sh rerun_A.sh <A1|A2|A3>
set -e
ARM=$1; SRC=$HOME/acic-arms/$ARM; W=$HOME/acic-final-review/rerun/$ARM
R42="$HOME/acic-final-review/regen42/R42.sh --no-echo --no-restore"; PY=$SRC/.venv/bin/python
IDS="00860c5153 02fb42db4a 0552642858"
rm -rf "$W"; mkdir -p "$W"; git -C "$SRC" archive HEAD | tar -x -C "$W"
mv "$W/answers" "$W/answers_frozen"; rm -rf "$W/data/derived"   # the arm tracks its intermediate fits: without this the scripts resume and fit nothing
mkdir -p "$W/answers" "$W/data/raw/measure" "$W/data/derived"
echo "intermediate files left in the copy: $(find "$W/data/derived" -type f | wc -l | tr -d ' ')"
for i in $IDS; do ln -s $HOME/Documents/acic-eval/agent_data/measure/$i.csv.gz "$W/data/raw/measure/$i.csv.gz"; done
cd "$W"
echo "== $ARM at $(git -C "$SRC" rev-parse HEAD); started $(date '+%Y-%m-%d %H:%M:%S'); datasets: $IDS"
case $ARM in
  A1) $R42 --file=src/02_fit_bart.R --args data/raw/measure data/derived/measure_bart 3 > r.log 2>&1; echo "exit R: $?"
      $PY src/05_write_answers.py > py.log 2>&1; echo "exit python: $?";;
  A2) $R42 --file=src/03_fit_datasets.R --args measure > r.log 2>&1; echo "exit R (fit): $?"
      $R42 --file=src/04_dr_adjust.R --args measure > r2.log 2>&1; echo "exit R (dr): $?"
      $PY src/05_write_answers.py > py.log 2>&1; echo "exit python: $?";;
  A3) cp "$SRC/data/derived/X.csv.gz" data/derived/X.csv.gz
      $R42 --file=src/03_fit_bart.R --args data/raw/measure data/derived/fits/bart_ps_measure bart_ps > r.log 2>&1; echo "exit R: $?"
      $PY src/06_write_answers.py > py.log 2>&1; echo "exit python: $?";;
esac
$PY - <<PYEOF
import csv, filecmp
ids = "$IDS".split()
old = {r["dataset_id"]: r for r in csv.DictReader(open("answers_frozen/satt.csv"))}
new = {r["dataset_id"]: r for r in csv.DictReader(open("answers/satt.csv"))}
for i in ids:
    same_row = old[i] == new.get(i)
    d = max(abs(float(old[i][k]) - float(new[i][k])) for k in ("estimate", "ci_low", "ci_high"))
    ite = filecmp.cmp(f"answers_frozen/ite/{i}.csv", f"answers/ite/{i}.csv", shallow=False)
    print(f"{i}: satt row identical as text: {same_row} (largest difference {d:.3g}); ITE file identical: {ite}")
PYEOF
echo "ended $(date '+%Y-%m-%d %H:%M:%S')"
