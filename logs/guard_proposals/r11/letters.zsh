t=c-freeze
for L in {a..z} {A..Z}; do
  out=$(zsh -fc 't=c-freeze; print -r -- "$t:'$L'ogs/x"' 2>&1); rc=$?
  out2=$(zsh -fc 't=c-freeze; print -r -- $t:'$L'ogs/x' 2>&1); rc2=$?
  [[ "$out" == "c-freeze:${L}ogs/x" && $rc == 0 && "$out2" == "c-freeze:${L}ogs/x" ]] && st=literal || st=CHANGED
  print -r -- "$L $st | q: rc=$rc [$out] | nq: rc=$rc2 [$out2]"
done
