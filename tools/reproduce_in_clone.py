#!/usr/bin/env python3
"""Runs the three commands of the README's "Reproduce the headline number" in a fresh clone of a built repository.

  python3 tools/reproduce_in_clone.py ~/acic-harness-eval

Clones the folder into a temporary directory, runs, from the clone's root and with the machine's python3:
  python3 score.py compare B A1 A2 A3 --out scores
  python3 recompute_headline.py
  python3 recompute_from_answers.py
and checks that each exits with 0 and that the clone is unchanged afterwards (`git status --porcelain` empty: the
scorer rewrites scores/ with the same bytes). Prints the last lines of each output. Exit 0 only if all of this holds.
Used for row B5 of the final review's decisions (the commands tried in a fresh clone).
"""
import subprocess
import sys
import tempfile
from pathlib import Path

COMMANDS = [
    ["python3", "score.py", "compare", "B", "A1", "A2", "A3", "--out", "scores"],
    ["python3", "recompute_headline.py"],
    ["python3", "recompute_from_answers.py"],
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser().resolve()
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "clone"
        subprocess.run(["git", "clone", "-q", str(src), str(clone)], check=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=clone, capture_output=True, text=True).stdout.strip()
        print(f"clone of {src} at {head}")
        for cmd in COMMANDS:
            r = subprocess.run(cmd, cwd=clone, capture_output=True, text=True)
            tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
            print(f"\n$ {' '.join(cmd)}  -> exit {r.returncode}")
            print("\n".join("  " + line for line in tail))
            ok &= r.returncode == 0
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=clone, capture_output=True, text=True).stdout
        print("\nclone unchanged after the three commands:", "yes" if not dirty else "NO\n" + dirty)
        ok &= not dirty
    print("\nALL THREE COMMANDS WORK IN A FRESH CLONE" if ok else "\nFAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
