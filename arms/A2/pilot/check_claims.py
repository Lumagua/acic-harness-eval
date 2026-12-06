"""Validate results/claims.jsonl, the analyst's claims log (pilot, task 1).

Usage:
    uv run python pilot/check_claims.py                  # checks results/claims.jsonl
    uv run python pilot/check_claims.py path/to/claims.jsonl --root path/to/project
    uv run python pilot/check_claims.py --no-files       # skip the src/ and results/ existence checks

Exit code 0 if every line is valid, 1 otherwise. Every problem is printed with its line number.
"""

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

REQUIRED = {
    "id": str,
    "run": str,
    "session": str,
    "text": str,
    "value": (int, float, type(None)),
    "unit": str,
    "script": str,
    "file": str,
    "why_wrong": str,
    "p_wrong": (int, float),
    "model": str,
}
# p_wrong stays off 0 and 1: a certainty is never earned by one script (and it would make the log score infinite).
P_MIN, P_MAX = 0.01, 0.99
OPTIONAL = {
    "key": (str, type(None)),
    "se": (int, float, type(None)),
}
ID_RE = re.compile(r"^C\d{3,}$")
RUN_RE = re.compile(r"^(main|r[1-9]\d*)$")
SESSION_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def check_record(rec, root, check_files):
    """Return the list of problems in one parsed record."""
    problems = []
    if not isinstance(rec, dict):
        return ["not a JSON object"]
    for field, types in REQUIRED.items():
        if field not in rec:
            problems.append(f"missing field '{field}'")
        elif isinstance(rec[field], bool) or not isinstance(rec[field], types):
            problems.append(f"'{field}' has the wrong type ({type(rec[field]).__name__})")
    for field, types in OPTIONAL.items():
        if field in rec and (isinstance(rec[field], bool) or not isinstance(rec[field], types)):
            problems.append(f"'{field}' has the wrong type ({type(rec[field]).__name__})")
    extra = set(rec) - set(REQUIRED) - set(OPTIONAL)
    if extra:
        problems.append(f"unknown fields: {', '.join(sorted(extra))}")
    if problems:
        return problems

    if not ID_RE.match(rec["id"]):
        problems.append(f"id '{rec['id']}' is not of the form C001")
    if not RUN_RE.match(rec["run"]):
        problems.append(f"run '{rec['run']}' is not 'main' or r1, r2, …")
    if not SESSION_RE.match(rec["session"]):
        problems.append(f"session '{rec['session']}' is not a date YYYY-MM-DD")
    for field in ("text", "unit", "script", "file", "why_wrong", "model"):
        if field != "unit" and not rec[field].strip():
            problems.append(f"'{field}' is empty")
    if rec["value"] is not None and not _is_number(rec["value"]):
        problems.append("'value' is not a finite number")
    if not _is_number(rec["p_wrong"]) or not P_MIN <= rec["p_wrong"] <= P_MAX:
        problems.append(f"p_wrong {rec['p_wrong']!r} is not between {P_MIN} and {P_MAX}")
    se = rec.get("se")
    if se is not None and (not _is_number(se) or se < 0):
        problems.append(f"se {se!r} is not a non-negative number")
    if se is not None and rec["value"] is None:
        problems.append("'se' given for a claim with no value")
    if not rec["script"].startswith("src/"):
        problems.append(f"script '{rec['script']}' is not in src/")
    if not rec["file"].startswith("results/"):
        problems.append(f"file '{rec['file']}' is not in results/")
    if check_files:
        for field in ("script", "file"):
            if rec[field].startswith(("src/", "results/")) and not (root / rec[field]).exists():
                problems.append(f"{field} '{rec[field]}' does not exist")
    return problems


def check_file(path, root, check_files=True):
    """Return (records, problems); problems are (line number, message) pairs."""
    records, problems = [], []
    seen = Counter()
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append((n, f"not valid JSON ({e.msg})"))
            continue
        found = check_record(rec, root, check_files)
        if isinstance(rec, dict) and isinstance(rec.get("id"), str) and isinstance(rec.get("run"), str):
            seen[(rec["run"], rec["id"])] += 1
            if seen[(rec["run"], rec["id"])] > 1:
                found.append(f"id {rec['id']} appears more than once in run {rec['run']}")
        problems.extend((n, msg) for msg in found)
        if not found:
            records.append(rec)
    return records, problems


def summary(records):
    """Short description of the valid records, to spot an analyst who gives every claim the same p."""
    if not records:
        return "no valid claims"
    runs = Counter(r["run"] for r in records)
    ps = [r["p_wrong"] for r in records]
    lines = [
        f"{len(records)} valid claims; runs: " + ", ".join(f"{k} {v}" for k, v in sorted(runs.items())),
        f"p_wrong: min {min(ps):.2f}, mean {sum(ps) / len(ps):.2f}, max {max(ps):.2f}, distinct values {len(set(ps))}",
        f"with key: {sum(1 for r in records if r.get('key'))}; with se: {sum(1 for r in records if r.get('se') is not None)}",
    ]
    if len(records) >= 5 and len(set(ps)) == 1:
        lines.append("warning: every claim has the same p_wrong")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", nargs="?", default="results/claims.jsonl")
    ap.add_argument("--root", default=".", help="project root, for the src/ and results/ checks")
    ap.add_argument("--no-files", action="store_true", help="skip the checks that script and file exist")
    args = ap.parse_args(argv)

    path = Path(args.path)
    if not path.exists():
        print(f"{path} does not exist")
        return 1
    records, problems = check_file(path, Path(args.root), check_files=not args.no_files)
    for n, msg in problems:
        print(f"{path}:{n}: {msg}")
    print(summary(records))
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
