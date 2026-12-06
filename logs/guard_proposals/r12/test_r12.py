import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from r12 import problemi_ls, MSG_A, MSG_B, MSG_C

STOP_A = ["ls", "ls -la", "ls -1", "ll", "la", "cd docs && ls", "cd x && ls && python3 - <<'EOF'\nprint(1)\nEOF",
          "ls | wc -l", "ls | head", "ls | grep big", "git status; ls; ls logs", "x=$(ls)", 'echo "n=$(ls | wc -l)"',
          "ls 2>/dev/null", "for d in a b; do ls; done", "ls -la && echo ---"]
STOP_C = ["ls -la big.bin | awk '{print $5/1048576}'", "ll big.bin | awk '{print $5}'",
          "ls -la \"$S/x\" | awk '{print $2, $NF}' | sed s/a/b/", "cd d && ls -l f | awk '{s+=$5} END {print s}'"]
WARN_B = ["PY=$(ls ~/v/.venv/bin/python 2>/dev/null || echo python3); $PY x.py", "f=$(ls logs/*.jsonl)",
          'A=$(ls docs/*.md | head -1)', 'echo "files: $(ls -A d | tr \'\\n\' \' \')"', "x=`ls d/*.py`"]
PASS = ["ls .", "ls docs", "ls -la docs", "ls docs | head", "ls docs | wc -l", "ls docs | grep x", "ls -d */",
        "ls -ld .git | cut -c1-60", "/bin/ls", "/bin/ls | wc -l", "command ls", "command ls -la f | awk '{print $5}'",
        "\\ls", "\\ls -l f | awk '{print $5}'", "x=$(/bin/ls d)", "x=$(command ls d)", "git ls-files | head", "lsof -p 1",
        "eza", "echo 'ls -la f | awk'", "echo \"use ls here\"", "cat > n.md <<'EOF'\nls\nls -l f | awk '{print $5}'\nEOF",
        "python3 - <<'EOF'\nimport os; os.system('ls')\nEOF", "python3 -c \"import subprocess; subprocess.run(['ls'])\"",
        'n="$(ls d | wc -l)"', "ls < list.txt", "ls -lt d", "ls -t", "bash -c 'PY=$(ls p)'", "grep -n ls notes.md",
        "also | false"]


def test_stop_a():
    for c in STOP_A:
        s, w = problemi_ls(c)
        assert MSG_A in s, c


def test_stop_c():
    for c in STOP_C:
        s, w = problemi_ls(c)
        assert MSG_C in s, c


def test_warn_b():
    for c in WARN_B:
        s, w = problemi_ls(c)
        assert not s and MSG_B in w, (c, s, w)


def test_pass():
    for c in PASS:
        assert problemi_ls(c) == ([], []), (c, problemi_ls(c))


if __name__ == "__main__":
    for t in (test_stop_a, test_stop_c, test_warn_b, test_pass):
        t()
    print("all passed", len(STOP_A) + len(STOP_C) + len(WARN_B) + len(PASS), "cases")
