#!/usr/bin/env python3
"""Appends a dated section to notes.md, with the date and the time read from the clock.

  python3 tools/note_section.py "title of the section" [--session ID] < body.md

The heading is written as `## DD/MM, HH:MM — title (session `ID`)`. The time is never typed: on 25/11/2026 two
headings of notes.md carried a time of day written from memory, one of them wrong by an hour and a half (remedy R13).
The body is read from the standard input and copied as it is.
"""

import argparse
import datetime
import sys
from pathlib import Path

NOTES = Path(__file__).resolve().parent.parent / "notes.md"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("title")
    p.add_argument("--session", default="")
    p.add_argument("--file", default=str(NOTES), help="another notes file (used by the test)")
    args = p.parse_args()
    now = datetime.datetime.now()
    heading = f"## {now:%d/%m}, {now:%H:%M} — {args.title}" + (f" (session `{args.session}`)" if args.session else "")
    body = sys.stdin.read().strip("\n")
    target = Path(args.file)
    text = target.read_text() if target.exists() else ""
    target.write_text(text.rstrip("\n") + "\n\n" + heading + "\n\n" + body + "\n")
    print("added:", heading)


if __name__ == "__main__":
    main()
