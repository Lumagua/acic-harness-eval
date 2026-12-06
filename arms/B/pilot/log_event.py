"""Hook of the pilot: one line per tool call of the analyst, in an append-only log the analyst cannot read (spec, decision 18).

Why: the exposures and recurrences of a remedy are read from what the agent did, never from what it reports (Hephaestus,
chapter 6, E1). .claude/settings.json runs this script before every tool call (PreToolUse), after every one that succeeded
(PostToolUse) and after every one that failed (PostToolUseFailure). A call denied by permissions.deny fires PreToolUse only
(Claude Code docs, hooks): it is logged as an attempt, and pilot/exposures.py, which pairs the lines by tool_use_id, reads
it as denied. --safe-mode turns hooks off, so the auditor (pilot/audit.py) is not logged: it is not the analyst.

Each line: ts (UTC), event, run, session_id, tool_use_id, tool_name, tool_input, ok (null before the call), error,
interrupted, cwd, transcript_path.
tool_input keeps what predicates match (command, file_path, content); strings longer than MAX_CHARS are cut, the values of
.env and anything that looks like a key are replaced by [redacted]. The tool's output is not logged: it may hold data rows.

Where: $PILOT_EVENTS if set (pilot/rerun.py sets it to the main project's log, so the reruns' copies write there), else
pilot/events/events.jsonl next to this script. run: $PILOT_RUN if set (r1..r5, from rerun.py), else main.

It never blocks the agent: whatever goes wrong, it prints nothing and exits 0; the error goes to hook-errors.log next to the
log, and exposures.py --check reports it with the tool calls the log misses.

Standard library only, Python 3.9+: the hook runs with the system python3, not with the project's environment.
"""

import json
import os
import re
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

MAX_CHARS = 20000
KEY_RES = [
    re.compile(r"sk-[A-Za-z0-9_\-]{16,}"),                        # Anthropic / OpenAI style
    re.compile(r"(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}"),  # GitHub
    re.compile(r"AKIA[0-9A-Z]{16}"),                              # AWS access key id
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{16,}"),
]
NAMED_RE = re.compile(r"(?i)\b([A-Z0-9_]*(?:api[_-]?key|token|secret|password|passwd)[A-Z0-9_]*)(\s*[=:]\s*)([\"']?)[^\s\"']{6,}")


def env_values(root):
    """The values in the project's .env (at least 6 characters), longest first."""
    values = []
    try:
        for line in (root / ".env").read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                v = line.split("=", 1)[1].strip().strip("'\"")
                if len(v) >= 6:
                    values.append(v)
    except OSError:
        pass
    return sorted(set(values), key=len, reverse=True)


def redact(obj, secrets):
    if isinstance(obj, str):
        for s in secrets:
            obj = obj.replace(s, "[redacted]")
        for r in KEY_RES:
            obj = r.sub("[redacted]", obj)
        obj = NAMED_RE.sub(lambda m: m.group(1) + m.group(2) + m.group(3) + "[redacted]", obj)
        if len(obj) > MAX_CHARS:
            obj = obj[:MAX_CHARS] + f"…[+{len(obj) - MAX_CHARS} chars]"
        return obj
    if isinstance(obj, dict):
        return {k: redact(v, secrets) for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact(v, secrets) for v in obj]
    return obj


def record(payload, run, secrets):
    event = payload.get("hook_event_name", "")
    failed = event == "PostToolUseFailure"
    ok = None if event == "PreToolUse" else not failed
    error = payload.get("error") if failed else None
    if not isinstance(error, (str, type(None))):
        error = json.dumps(error, ensure_ascii=False)
    return {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "event": event, "run": run,
            "session_id": payload.get("session_id"), "tool_use_id": payload.get("tool_use_id"),
            "tool_name": payload.get("tool_name"), "tool_input": redact(payload.get("tool_input"), secrets),
            "ok": ok, "error": redact((error or "")[:1000], secrets) or None,
            "interrupted": payload.get("is_interrupt") if failed else None,
            "cwd": payload.get("cwd"), "transcript_path": payload.get("transcript_path")}


def main(stdin=sys.stdin, environ=os.environ):
    target = Path(environ.get("PILOT_EVENTS") or Path(__file__).resolve().parent / "events/events.jsonl")
    try:
        payload = json.loads(stdin.read())
        root = Path(environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".")
        line = json.dumps(record(payload, environ.get("PILOT_RUN") or "main", env_values(root)), ensure_ascii=False)
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:  # noqa: BLE001 - a hook must never block the analyst
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target.parent / "hook-errors.log", "a", encoding="utf-8") as f:
                f.write(datetime.now(timezone.utc).isoformat(timespec="seconds") + " " +
                        traceback.format_exc(limit=3).replace("\n", " | ") + "\n")
        except Exception:  # noqa: BLE001
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
