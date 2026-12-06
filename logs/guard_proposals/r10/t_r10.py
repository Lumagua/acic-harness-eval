from r10 import stato_dopo_una_pipe as f
POS = ['python3 test_analysis.py 2>&1 | tail -75; echo "exit=$?"',
       'diff -rq a b | grep -v x; echo "diff-exit=$?"',
       'python3 t.py | head -2; echo "exit=$?"',
       'python3 t.py | tail -3\necho "exit=$?"',
       'python3 t.py 2>&1 | tail -3; rc=$?; echo $rc',
       'cd x && python3 t.py |& tail -3; echo ${?}',
       'out=$(python3 t.py | tail -1); echo "rc=$?"',
       'for f in a b; do python3 $f | tail -1; echo "$f $?"; done',
       'python3 t.py | tail -3 || echo "failed $?"',
       'python3 t.py | tail -3; [ $? -eq 0 ] && echo ok',
       ]
NEG = ['printf x | grep -q y; echo $?', 'a | grep -c y; echo $?', 'python3 t.py && echo $?', 'python3 t.py; echo "exit=$?"',
       "cat > s.sh <<'E'\na | tail; echo $?\nE", "echo 'a | b; echo $?' > f", "python3 -c 'import os; os.system(\"a|b; echo $?\")'",
       'a | tail; b; echo $?', 'set -o pipefail; a | tail; echo $?', 'a | tail; echo "${pipestatus[1]}"',
       'a | diff - b; echo $?', 'a 2>&1 > log; echo $?', 'echo "a | b"; echo $?', 'a | tail  # echo $?',
       'python3 t.py > o.log 2>&1; rc=$?; tail o.log; echo $rc', 'a | tail &\necho $?' ]
bad=[c for c in POS if not f(c)]+[c for c in NEG if f(c)]
print("FAIL", bad) if bad else print("all", len(POS)+len(NEG), "ok")
NEG2=['printf "%s" "$x" | python3 hook.py; echo "(rc $?)"', 'cat in.json | ./check.sh; echo $?']
bad=[c for c in NEG2 if f(c)]
print("FAIL2", bad) if bad else print("neg2 ok")
