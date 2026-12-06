"""Append-only helper for results/claims.jsonl (CLAUDE.md, Claims log). Never edits earlier lines.

Usage from Python: from claimlog import add; add(text=..., value=..., unit=..., script=..., file=..., why_wrong=...,
p_wrong=..., key=None, se=None)
"""

import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "results" / "claims.jsonl"
MODEL = "claude-opus-5-5"
SESSION = "2026-11-18"


def _next_id():
    if not PATH.exists():
        return "C001"
    ids = [json.loads(l)["id"] for l in PATH.read_text().splitlines() if l.strip()]
    return f"C{max(int(i[1:]) for i in ids) + 1:03d}" if ids else "C001"


def add(text, value, unit, script, file, why_wrong, p_wrong, key=None, se=None, run="main"):
    rec = dict(id=_next_id(), run=run, session=SESSION, text=text, value=value, unit=unit, script=script, file=file,
               why_wrong=why_wrong, p_wrong=p_wrong, model=MODEL)
    if key is not None:
        rec["key"] = key
    if se is not None:
        rec["se"] = se
    with PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec["id"]
