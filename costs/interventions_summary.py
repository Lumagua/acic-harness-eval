#!/usr/bin/env python3
"""Ludovico's interventions and logged minutes per arm (spec decision 8), from each arm's own interventions log.

  python3 costs/interventions_summary.py        writes costs/interventions.csv and prints it

Reads, through git at the frozen reference and never from the working tree:
  <arm>/logs/interventions.md   the table kept while the arm ran (B, C, C-all at their freeze tags; B-try1 at b-try1)
  B-try1/logs/claude/*.jsonl    only `type`, `timestamp` and the length of Ludovico's typed messages, to time the
                                interview and the spec approval, which the interventions log does not time
The A arms are headless runs with no intervention and have no log.

Rows of type `setup` are recorded, not counted (the log's own rule). The minutes are the ones written in the logs;
for C they are estimates (notes.md, T11). Time spent launching runs and reading output is in no log.
"""

import csv
import json
import subprocess
from collections import Counter
from pathlib import Path

ARMS_ROOT = Path.home() / "acic-arms"
OUT = Path(__file__).resolve().parent / "interventions.csv"
LOGS = {"B-try1": "b-try1", "B": "b-freeze", "C": "c-freeze", "C-all": "c-all-freeze"}
TYPES = ["answer", "approval", "correction", "edit", "exposure", "review", "setup"]


def show(arm: str, ref: str, path: str) -> str:
    return subprocess.run(["git", "-C", str(ARMS_ROOT / arm), "show", f"{ref}:{path}"], capture_output=True, text=True,
                          check=True).stdout


def table_rows(text: str) -> list[dict]:
    """Rows of the interventions table: | Date | Start | End | Min | Phase | Type | What | Why |"""
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 8 and cells[0][:2].isdigit() and "/" in cells[0]:
            rows.append({"date": cells[0], "min": int(cells[3]) if cells[3].isdigit() else 0, "type": cells[5]})
    return rows


def interview_span() -> dict:
    """Typed messages of Ludovico in B-try1's session, from the first to the spec approval ("ok")."""
    files = [f for f in subprocess.run(["git", "-C", str(ARMS_ROOT / "B-try1"), "ls-tree", "-r", "--name-only", "b-try1",
                                        "logs/claude"], capture_output=True, text=True, check=True).stdout.split()
             if f.endswith(".jsonl")]
    typed = []
    for f in files:
        for line in show("B-try1", "b-try1", f).splitlines():
            o = json.loads(line)
            if o.get("type") != "user" or o.get("isMeta") or o.get("isSidechain"):
                continue
            c = (o.get("message") or {}).get("content")
            if isinstance(c, str):
                typed.append((o["timestamp"], len(c)))
            elif isinstance(c, list) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                typed.append((o["timestamp"], sum(len(b.get("text", "")) for b in c if isinstance(b, dict))))
    typed.sort()
    first = typed[0][0]
    approval = next(t for t, n in typed[1:] if n <= 3)  # the two-character "ok" that approved the spec
    return {"first_typed_utc": first[:19], "spec_approved_utc": approval[:19], "typed_messages_in_session": len(typed)}


def main():
    rows = []
    for arm in ("A1", "A2", "A3"):
        rows.append({"arm": arm, "log": "none (headless run)", "interventions_counted": 0, "minutes_logged": 0,
                     **{t: 0 for t in TYPES}})
    for arm, ref in LOGS.items():
        table = table_rows(show(arm, ref, "logs/interventions.md"))
        by_type = Counter(r["type"] for r in table)
        unknown = set(by_type) - set(TYPES)
        if unknown:
            raise SystemExit(f"{arm}: intervention types not in the list: {unknown}")
        counted = [r for r in table if r["type"] != "setup"]
        rows.append({"arm": arm, "log": f"logs/interventions.md at {ref}", "interventions_counted": len(counted),
                     "minutes_logged": sum(r["min"] for r in counted), **{t: by_type.get(t, 0) for t in TYPES}})
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['arm']:7s} counted {r['interventions_counted']}  minutes {r['minutes_logged']:2d}  "
              + " ".join(f"{t}={r[t]}" for t in TYPES if r[t]))
    span = interview_span()
    print("interview and spec (B-try1 session, shared by B, C and C-all):", span)


if __name__ == "__main__":
    main()
