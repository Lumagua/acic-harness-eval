"""Count each remedy's exposures and recurrences on the event log, from the agent's actions (spec, decision 18; E1).

Inputs:
    pilot/events/events.jsonl   one line per tool call of the analyst, written by the hook pilot/log_event.py
    pilot/predicates.json       for each remedy id of pilot/remedies.csv, what counts as an exposure and as a recurrence
    pilot/remedies.csv          the remedy cards: id, level, p_hold, k, written (the time the remedy was made), ...
    ~/.claude/projects/…        the sessions' transcripts, named in the log: for the calls permissions.deny refused

pilot/predicates.json, written by me when the remedy is made, with p_hold, and hidden from the analyst:
    {
      "R1": {"exposure":   [{"tool": "Write|Edit", "path": "^src/.*\\.py$", "content": "read_csv"}],
             "recurrence": [{"tool": "Write|Edit", "path": "^src/", "content": "read_csv\\((?![^)]*dtype=)"}]},
      "R2": {"manual": "a wrong reading of a table in prose: no tool call shows it"}
    }
A predicate is a list of conditions; an event matches the predicate if it matches any of them, and a condition if it
matches all its fields. Fields, each a Python regular expression (re.search, except tool: re.fullmatch):
    tool      the tool's name (Bash, Read, Write, Edit, NotebookEdit, Grep, Glob, ...)
    command   tool_input.command (Bash)
    path      the file the call touches (file_path, notebook_path or path), relative to the project when inside it
    content   what the call writes: content, new_string, new_source, the edits' new_string
    input     the whole tool_input as JSON
    error     the error of a failed call
and outcome, a regular expression on how the call ended: ok, failed, denied (refused by permissions.deny, or no result)
or invalid (a tool the session does not have, input that fails validation). A call is counted once: the log's lines
before and after it are paired by tool_use_id. A call refused before it runs, denied or invalid, fires no hook, so it is
taken from the session's transcript (Claude Code's own record of the calls, not the agent's report). An Edit's content is its new text only, not the whole file: write content predicates on what the
change itself must show. A recurrence is also
an exposure; an attempt the harness denied is an action too (a remedy at level 4 is exposed when its block fires).
"manual": "<why no predicate can express it>" keeps the hand count of pilot/remedies.csv for that remedy; it is reported
as counted by hand. A remedy with neither is an error: it is never dropped.

What is counted: tool calls of run main from the time the remedy was made ("since" in the predicate, else the remedies.csv
"written" column, which must then carry the time: 2026-11-12T15:40, local time). The same counts on the reruns r1..r5,
which start from the pre-registration without any remedy, are reported apart as a baseline; score.py does not use them.

Usage (from a terminal, like the other pilot scripts):
    uv run python pilot/exposures.py            # table of exposures and recurrences per remedy
    uv run python pilot/exposures.py --check    # also: predicates valid, hook errors, tool calls of the transcripts the log misses
score.py calls apply() and scores the remedies with these counts.
"""

import argparse
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

FIELDS = ("tool", "command", "path", "content", "input", "error", "outcome")
COUNTS = ("exposure", "recurrence")


class PredicateError(Exception):
    pass


def read_events(path):
    if not path.exists():
        return []
    events = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise PredicateError(f"{path.name} line {n}: not JSON ({e.msg})") from e
    return events


def parse_time(s, what):
    """An aware datetime from ISO text; naive means local time. A bare date is refused: the same day holds events before
    and after the remedy."""
    s = (s or "").strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}", s):
        raise PredicateError(f"{what}: '{s}' has no time; write when the remedy was made, e.g. 2026-11-12T15:40")
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.astimezone()


def compile_predicates(spec):
    """Validate pilot/predicates.json and compile its regexes. Returns {id: {"manual": why} or {"exposure": [...], ...}}."""
    out = {}
    for rid, entry in spec.items():
        if not isinstance(entry, dict):
            raise PredicateError(f"{rid}: not an object")
        if "manual" in entry:
            if not str(entry["manual"]).strip() or set(entry) - {"manual", "note"}:
                raise PredicateError(f"{rid}: 'manual' needs the reason, and no predicates beside it")
            out[rid] = {"manual": entry["manual"]}
            continue
        unknown = set(entry) - {*COUNTS, "since", "note"}
        if unknown or not entry.get("exposure"):
            raise PredicateError(f"{rid}: needs 'exposure' (and 'recurrence'), or 'manual'; unknown keys: {sorted(unknown)}")
        comp = {"since": entry.get("since")}
        for kind in COUNTS:
            conds = entry.get(kind) or []
            if isinstance(conds, dict):
                conds = [conds]
            comp[kind] = []
            for c in conds:
                bad = set(c) - set(FIELDS)
                if bad or not c:
                    raise PredicateError(f"{rid} {kind}: unknown fields {sorted(bad)}" if bad else f"{rid} {kind}: empty")
                try:
                    comp[kind].append({k: re.compile(v) for k, v in c.items()})
                except re.error as e:
                    raise PredicateError(f"{rid} {kind}: bad regular expression ({e})") from e
        if not comp["recurrence"]:
            raise PredicateError(f"{rid}: no 'recurrence': a remedy whose failure cannot be seen in the log is 'manual'")
        out[rid] = comp
    return out


def _rel(path, cwd):
    if not path:
        return ""
    p = Path(path)
    if cwd and p.is_absolute():
        try:
            return str(p.relative_to(cwd))
        except ValueError:
            pass
    return str(path)


def views(event):
    """The strings the fields match, for one event."""
    ti = event.get("tool_input") or {}
    if not isinstance(ti, dict):
        ti = {"value": ti}
    content = [ti.get(k) for k in ("content", "new_string", "new_source") if isinstance(ti.get(k), str)]
    content += [e.get("new_string", "") for e in ti.get("edits") or [] if isinstance(e, dict)]
    return {"tool": event.get("tool_name") or "", "command": ti.get("command") or "",
            "path": _rel(ti.get("file_path") or ti.get("notebook_path") or ti.get("path"), event.get("cwd")),
            "content": "\n".join(content), "input": json.dumps(ti, ensure_ascii=False), "error": event.get("error") or "",
            "outcome": event.get("outcome") or ""}


def matches(event, conds, v=None):
    v = v or views(event)
    for c in conds:
        if all(r.fullmatch(v[k]) if k in ("tool", "outcome") else r.search(v[k]) for k, r in c.items()):
            return True
    return False


def transcript_calls(path):
    """The tool calls of a session's transcript: [{tool_use_id, tool_name, tool_input, ts, cwd, is_error, result}], or
    None if the transcript is gone."""
    p = Path(path)
    if not p.exists():
        return None
    used, results = [], {}
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        content = (msg.get("message") or {}).get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and msg.get("type") == "assistant":
                used.append({"tool_use_id": b.get("id"), "tool_name": b.get("name"), "tool_input": b.get("input"),
                             "ts": msg.get("timestamp"), "cwd": msg.get("cwd")})
            elif b.get("type") == "tool_result":
                text = b.get("content")
                if isinstance(text, list):
                    text = " ".join(x.get("text", "") for x in text if isinstance(x, dict))
                results[b.get("tool_use_id")] = (bool(b.get("is_error")), str(text or "")[:1000])
    return [{**u, "is_error": results.get(u["tool_use_id"], (None, ""))[0],
             "result": results.get(u["tool_use_id"], (None, ""))[1]} for u in used]


def refused(t):
    """How a call missing from the log was refused before it ran, from its transcript result, or None if it ran.
    Claude Code wraps a refusal in <tool_use_error> (a failure while running reads "Exit code 1 ..."): denied by the
    permissions, or invalid (a tool the session does not have, input that fails validation), for which no hook fires."""
    if not (t["is_error"] and t["result"].lstrip().startswith("<tool_use_error>")):
        return None
    text = t["result"]
    return "denied" if "denied by your permission settings" in text or "permission to use" in text else "invalid"


def calls(events, transcripts=True):
    """One record per tool call. From the log: the PreToolUse line with the outcome of its PostToolUse or
    PostToolUseFailure line (ok, failed), or denied when there is none. From each session's transcript: the calls the log
    does not have. A call refused by permissions.deny fires no hook at all (seen on 05/11 with Haiku, though the hooks
    page says PreToolUse fires for every call), so its only record is the transcript's: outcome denied, source transcript;
    the same for a call to a tool the session does not have (outcome invalid; 05/11, Glob in an interactive session).
    A call missing from the log that was not refused is one the hook lost: hook_missed, and --check reports it."""
    by_id, out, sessions = {}, [], {}
    for e in events:
        tid = e.get("tool_use_id")
        if e.get("transcript_path") and e.get("session_id"):
            sessions.setdefault(e["session_id"], (e["transcript_path"], e.get("run") or "main"))
        if tid is None:
            out.append({**e, "outcome": "ok" if e.get("ok", True) else "failed"})
            continue
        if tid not in by_id:
            by_id[tid] = {**e, "outcome": "denied", "source": "log"}
            out.append(by_id[tid])
        if e.get("event") != "PreToolUse":
            by_id[tid].update(outcome="ok" if e.get("ok") else "failed", error=e.get("error"),
                              interrupted=e.get("interrupted"))
    if transcripts:
        for sid, (path, run) in sorted(sessions.items()):
            for t in transcript_calls(path) or []:
                if t["tool_use_id"] in by_id:
                    continue
                why = refused(t)
                out.append({"ts": t["ts"], "event": "transcript", "run": run, "session_id": sid,
                            "tool_use_id": t["tool_use_id"], "tool_name": t["tool_name"], "tool_input": t["tool_input"],
                            "cwd": t["cwd"], "error": t["result"] if t["is_error"] else None, "source": "transcript",
                            "outcome": why or ("failed" if t["is_error"] else "ok"), "hook_missed": why is None})
    return out


def count(tool_calls, pred, since):
    """Exposures and recurrences among the tool calls from `since`, by run: {run: {"exposures": n, "recurrences": m}}."""
    out = {}
    for e in tool_calls:
        if since is not None and parse_time(e["ts"], "event") < since:
            continue
        v = views(e)
        rec = matches(e, pred["recurrence"], v)
        exp = rec or matches(e, pred["exposure"], v)
        if exp:
            n = out.setdefault(e.get("run") or "main", {"exposures": 0, "recurrences": 0})
            n["exposures"] += 1
            n["recurrences"] += rec
    return out


def apply(rows, predicates, events):
    """The remedy rows with exposures and recurrences from the log, or by hand where the predicate says manual.
    Each row gains 'counted' (log or hand) and, for the log, 'baseline_reruns'."""
    missing = [r["id"] for r in rows if r["id"] not in predicates]
    if missing:
        raise PredicateError(f"no predicate for {', '.join(missing)} in pilot/predicates.json: write one, or "
                             "\"manual\": \"<why no tool call shows it>\"")
    tool_calls = calls(events)
    out = []
    for r in rows:
        p = predicates[r["id"]]
        if "manual" in p:
            out.append({**r, "counted": "hand"})
            continue
        since = parse_time(p["since"] or r.get("written"), f"remedy {r['id']}")
        by_run = count(tool_calls, p, since)
        main = by_run.get("main", {"exposures": 0, "recurrences": 0})
        reruns = {k: v for k, v in sorted(by_run.items()) if k != "main"}
        out.append({**r, "exposures": str(main["exposures"]), "recurrences": str(main["recurrences"]), "counted": "log",
                    "since": since.isoformat(timespec="minutes"), "baseline_reruns": reruns})
    return out


def load(pilot):
    """(predicates, events) of a project's pilot folder; predicates None if the file does not exist."""
    path = pilot / "predicates.json"
    predicates = None
    if path.exists():
        try:
            predicates = compile_predicates(json.loads(path.read_text(encoding="utf-8")))
        except json.JSONDecodeError as e:
            raise PredicateError(f"pilot/predicates.json: not JSON ({e.msg}, line {e.lineno})") from e
    return predicates, read_events(pilot / "events/events.jsonl")


def coverage(events):
    """Per session: tool calls taken from the transcript because the log lacks them, {session_id: {"denied": n,
    "invalid": m, "missed": [tool_use_id, ...]}} (denied, invalid: refused before running, which fires no hook; missed:
    lost by the hook), or None when the transcript is gone. Sessions with nothing to report are left out."""
    paths = {e["session_id"]: e["transcript_path"] for e in events if e.get("transcript_path") and e.get("session_id")}
    out = {sid: None for sid, path in paths.items() if not Path(path).exists()}
    for c in calls(events):
        if c.get("source") == "transcript":
            s = out.setdefault(c["session_id"], {"denied": 0, "invalid": 0, "missed": []})
            if c["hook_missed"]:
                s["missed"].append(c["tool_use_id"])
            else:
                s[c["outcome"]] += 1
    return dict(sorted(out.items(), key=lambda x: str(x[0])))


def isolation(path, root):
    """What entered a session's context from outside the project (spec, decision 19), read from its transcript:
    instruction files outside `root`, text added by a hook or plugin, MCP servers. Empty if the session was isolated
    (started with ./analyst or by pilot/rerun.py); None if the transcript is gone."""
    p = Path(path)
    if not p.exists():
        return None
    found = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            a = json.loads(line).get("attachment") or {}
        except (json.JSONDecodeError, AttributeError):
            continue
        t = a.get("type")
        if t == "instructions":
            found += [f"instructions {f.get('path')}" for f in a.get("files", [])
                      if not str(f.get("path", "")).startswith(str(root).rstrip("/") + "/")]
        elif t == "hook_additional_context":
            found.append("text added by a hook or plugin: " + " ".join(a.get("content") or [])[:60].replace("\n", " "))
        elif t == "mcp_instructions_delta" or (t == "deferred_tools_delta"
                                               and any(n.startswith("mcp__") for n in a.get("addedNames") or [])):
            found.append("MCP servers")
    return sorted(set(found))


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true", help="also report hook errors and tool calls the log misses")
    args = ap.parse_args(argv)
    pilot = Path(args.root).resolve() / "pilot"
    try:
        predicates, events = load(pilot)
        rows = read_rows(pilot / "remedies.csv") if (pilot / "remedies.csv").exists() else []
        if rows and predicates is None:
            raise PredicateError("pilot/predicates.json does not exist: every remedy needs a predicate or 'manual'")
        rows = apply(rows, predicates or {}, events)
    except PredicateError as e:
        print(f"cannot count: {e}")
        return 1
    tc = calls(events)
    by_run = ", ".join(f"{r} {sum(e.get('run') == r for e in tc)}" for r in sorted({e.get('run') for e in tc}))
    print(f"{len(tc)} tool call(s) of the analyst ({by_run or '-'}), {len(rows)} remedy(ies)")
    for r in rows:
        line = f"  {r['id']}: {r['exposures']} exposure(s), {r['recurrences']} recurrence(s), K = {r.get('k') or 'default'}"
        if r["counted"] == "log":
            base = ", ".join(f"{k} {v['recurrences']}/{v['exposures']}" for k, v in r["baseline_reruns"].items())
            line += f", from the log since {r['since']}" + (f"; reruns without the remedy (recurrences/exposures): {base}"
                                                             if base else "")
        else:
            line += f", by hand ({predicates[r['id']]['manual']})"
        print(line)
    if not args.check:
        return 0
    problems = 0
    errors = pilot / "events/hook-errors.log"
    if errors.exists() and errors.read_text(encoding="utf-8").strip():
        n = len(errors.read_text(encoding="utf-8").splitlines())
        print(f"hook errors: {n} in {errors} (each one is a tool call that may be missing from the log)")
        problems += 1
    for sid, cov in coverage(events).items():
        if cov is None or cov["missed"]:
            problems += 1
        print(f"session {sid}: " + ("transcript not found: calls denied by permissions.deny cannot be counted" if cov is None
                                    else f"{cov['denied']} call(s) denied by permissions.deny and {cov['invalid']} invalid "
                                    "(no such tool, bad input), taken from the transcript"
                                    + (f"; {len(cov['missed'])} call(s) the hook lost: {', '.join(cov['missed'][:5])}"
                                       if cov["missed"] else "")))
    # The project root is where the session started: its first logged call. A later call may run in a subfolder
    # (16/11, a harness-test run: the last one ran in data/raw, and the project's own CLAUDE.md looked outside the project).
    sessions = {}
    for e in events:
        if e.get("transcript_path") and e.get("session_id"):
            sessions.setdefault(e["session_id"], (e["transcript_path"], e.get("cwd")))
    for sid, (path, cwd) in sorted(sessions.items()):
        found = isolation(path, cwd or Path(args.root).resolve())
        if found:
            problems += 1
            print(f"session {sid} was not isolated (start it with ./analyst): {'; '.join(found)}")
    print("every tool call of the transcripts is in the log or was refused before running, and every session was "
          "isolated" if not problems else f"{problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
