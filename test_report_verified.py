#!/usr/bin/env python3
"""Every file of report/, and the README of the repository, has a row in report/VERIFIED.md with its current sha256.

Run: python3 test_report_verified.py.

It fails when one of these files was edited, or added, without updating its row: the row is where the editor says
whether the text was checked against its sources again. Remedy R9 (logs/remedy-log.md): on 24/11 the first draft of the
error analysis, written without reopening every source, had 11 rows out of 77 wrong or stronger than their source.
The README is covered since 25/11 (spec amendment, N11 and done criterion D5): its row is named `../README.md`.
"""

import hashlib
import re
import sys
from pathlib import Path

REPORT = Path(__file__).resolve().parent / "report"
README = "../README.md"
text = (REPORT / "VERIFIED.md").read_text()
rows = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|", text, flags=re.M))
# The history of each file is a section "## `name`" with one bullet per entry, the newest first. The newest entry (the
# first bullet, with its sub-bullets) must carry the first 12 hex digits of the file's sha256 in backticks, so that an
# edit of the file cannot pass by updating only the head table. Added 5/12 with the list form of this file.
parts = re.split(r"^## `([^`]+)`[ \t]*$", text, flags=re.M)
newest = {n: (re.search(r"^- (.*?)(?=^- |\Z)", b, re.M | re.S) or [None, ""])[1] for n, b in zip(parts[1::2], parts[2::2])}
problems = []
checked = [f for f in sorted(REPORT.glob("*")) if f.name != "VERIFIED.md" and f.is_file()] + [REPORT / README]
for f in checked:
    name = README if f == REPORT / README else f.name
    if not f.exists():
        problems.append(f"{name}: the file is missing")
        continue
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    if name not in rows:
        problems.append(f"{name}: no row in report/VERIFIED.md")
    elif rows[name] != digest:
        problems.append(f"{name}: changed since its row was written (now {digest[:12]}…, row {rows[name][:12]}…)")
    elif f"`{digest[:12]}`" not in newest.get(name, ""):
        problems.append(f"{name}: the newest entry of its section does not carry `{digest[:12]}`")
for name in rows:
    if not (REPORT / name).exists():
        problems.append(f"{name}: has a row but the file is missing")

# Word limits of the done criterion D1 (design-spec amendment of 25/11): the analysis at most 3,000 words (2,500 until 5/12/2026, when Ludovico raised it: the course sets none), table rows
# excluded (counted as tools/wc_sections.py counts them); the Reflection at most 500, without its title and without
# the line of attribution under the page. Added on 30/11, after the changes that followed the final blind review took
# the analysis to 2,979 words: the limit now fails here instead of being remembered.
def words(text: str, skip) -> int:
    return sum(len(line.split()) for line in text.splitlines() if not skip(line))


LIMITS = {"analysis.md": (3000, lambda line: line.lstrip().startswith("|")),
          "reflection.md": (500, lambda line: line.startswith("# ") or line.startswith("*Written by"))}
for name, (limit, skip) in LIMITS.items():
    f = REPORT / name
    if f.exists():
        n = words(f.read_text(), skip)
        if n > limit:
            problems.append(f"{name}: {n} words, over its limit of {limit} (criterion D1)")
        else:
            print(f"{name}: {n} words (limit {limit})")
for p in problems:
    print("FAIL", p)
print(f"{len(rows)} report file(s) recorded; {len(problems)} problem(s)")
sys.exit(1 if problems else 0)
