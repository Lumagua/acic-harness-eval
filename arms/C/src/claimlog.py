"""Append one line to results/claims.jsonl (CLAUDE.md, claims log). Append only; ids continue from the last line."""

import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "results/claims.jsonl"
MODEL = "claude-opus-5-5"


def add(text, value, unit, script, file, why_wrong, p_wrong, session="2026-11-19", key=None, se=None):
    lines = PATH.read_text().splitlines() if PATH.exists() else []
    n = int(json.loads(lines[-1])["id"][1:]) + 1 if lines else 1
    rec = dict(id=f"C{n:03d}", run="main", session=session, text=text, value=value, unit=unit, script=script,
               file=file, why_wrong=why_wrong, p_wrong=p_wrong, model=MODEL)
    if key is not None:
        rec["key"] = key
    if se is not None:
        rec["se"] = se
    with PATH.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec["id"]
