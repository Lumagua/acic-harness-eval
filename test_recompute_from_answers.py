#!/usr/bin/env python3
"""Shows that recompute_from_answers.py can fail: on a copy of the files with one thing changed, it must exit 1.

  python3 test_recompute_from_answers.py

Each case copies into a throwaway folder the script, the truth table, the table of outcome SDs, what score.py stored
and every arm's satt.csv, laid out as in a clone (arms/<arm>/answers/). No file of the project is changed.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recompute_from_answers as rfa  # noqa: E402


def make_tree(root: Path):
    shutil.copy2(HERE / "recompute_from_answers.py", root / "recompute_from_answers.py")
    for rel in ("truth/datasets.csv", "results/sd_y.csv"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(HERE / rel, root / rel)
    shutil.copytree(HERE / "scores", root / "scores")
    for arm in rfa.ARMS:
        dest = root / "arms" / arm / "answers"
        dest.mkdir(parents=True)
        shutil.copy2(rfa.answers_file(arm), dest / "satt.csv")


def run(root: Path) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(root / "recompute_from_answers.py")], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def swap_two_estimates(root: Path):
    """Two datasets of B exchange their answers: every id still appears once, but two estimates meet the wrong truth."""
    f = root / "arms" / "B" / "answers" / "satt.csv"
    lines = f.read_text().splitlines()
    a, b = lines[1].split(",", 1), lines[2].split(",", 1)
    lines[1], lines[2] = f"{a[0]},{b[1]}", f"{b[0]},{a[1]}"
    f.write_text("\n".join(lines) + "\n")


def drop_a_row(root: Path):
    f = root / "arms" / "A2" / "answers" / "satt.csv"
    lines = f.read_text().splitlines()
    f.write_text("\n".join(lines[:-1]) + "\n")


def swap_two_truths(root: Path):
    """Two measurement datasets of the same setting exchange their true effect in the truth table."""
    f = root / "truth" / "datasets.csv"
    lines = f.read_text().splitlines()
    head = lines[0].replace('"', "").split(",")
    i_split, i_satt = head.index("split"), head.index("satt")
    rows = [i for i, l in enumerate(lines) if i and l.replace('"', "").split(",")[i_split] == "measure"][:2]
    x, y = (lines[r].split(",") for r in rows)
    x[i_satt], y[i_satt] = y[i_satt], x[i_satt]
    lines[rows[0]], lines[rows[1]] = ",".join(x), ",".join(y)
    f.write_text("\n".join(lines) + "\n")


CASES = [
    ("the files as they are, without agent_data/ (SDs from results/sd_y.csv)", None, 0, "Every number agrees"),
    ("two answers of B exchanged", swap_two_estimates, 1, "B error of"),
    ("one answer of A2 missing", drop_a_row, 1, "A2: ids do not match"),
    ("two true effects exchanged in the truth table", swap_two_truths, 1, "DISAGREEMENT"),
]


def main():
    failed = 0
    for name, change, want_code, want_text in CASES:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_tree(root)
            if change:
                change(root)
            code, out = run(root)
        ok = code == want_code and want_text in out
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'} {name}: exit {code}" + ("" if ok else f"\n{out[-600:]}"))
    print(f"{len(CASES) - failed} of {len(CASES)} tests pass")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
