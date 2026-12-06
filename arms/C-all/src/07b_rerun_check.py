"""Done criterion 5 (audit finding 5): run src/07_measure.py twice and compare the answers byte for byte.

Stores the SHA-256 of answers/satt.csv and of the concatenated answers/ite/*.csv (sorted by name) after each run.
Output: results/07_rerun_check.txt. Exit 1 if the two runs differ.
"""

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def hashes():
    satt = hashlib.sha256((ROOT / "answers" / "satt.csv").read_bytes()).hexdigest()
    h = hashlib.sha256()
    files = sorted((ROOT / "answers" / "ite").glob("*.csv"))
    for f in files:
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return satt, h.hexdigest(), len(files)


def main():
    out = []
    for run in (1, 2):
        subprocess.run([sys.executable, str(ROOT / "src" / "07_measure.py")], check=True)
        satt, ite, n = hashes()
        out.append((satt, ite, n))
        print(f"run {run}: satt.csv sha256 {satt}; ITE files {n}, combined sha256 {ite}", flush=True)
    same = out[0] == out[1]
    lines = [f"run {i + 1}: satt.csv sha256 {s}; ITE files {n}; combined ITE sha256 {t}"
             for i, (s, t, n) in enumerate(out)]
    lines.append("RESULT: " + ("identical (satt.csv and every ITE file byte for byte)" if same else "DIFFERENT"))
    (ROOT / "results" / "07_rerun_check.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
