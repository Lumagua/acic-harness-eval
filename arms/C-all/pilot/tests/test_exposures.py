import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exposures import (PredicateError, apply, calls, compile_predicates, count, coverage, isolation, main,  # noqa: E402
                       parse_time)
import log_event  # noqa: E402

ROOT = "/Users/x/my-analysis"


def pair(ts, tid, tool, tool_input, outcome="ok", run="main", sid="s1", error=None):
    """The log lines the hook writes for one tool call: PreToolUse, then PostToolUse or PostToolUseFailure (none if denied)."""
    base = {"run": run, "session_id": sid, "tool_use_id": tid, "tool_name": tool, "tool_input": tool_input, "cwd": ROOT,
            "transcript_path": None, "error": None, "interrupted": None}
    lines = [{**base, "ts": ts, "event": "PreToolUse", "ok": None}]
    if outcome == "ok":
        lines.append({**base, "ts": ts, "event": "PostToolUse", "ok": True})
    elif outcome == "failed":
        lines.append({**base, "ts": ts, "event": "PostToolUseFailure", "ok": False, "error": error, "interrupted": False})
    return lines


# A day of the main session, plus a rerun. R1 (level 1): "read_csv always with dtype=", made at 15:40 Rome = 14:40 UTC.
# R2 (level 4): the audit is denied. Counts by hand: R1 2 exposures (t2, t3), 1 recurrence (t2); r1 1/1 (t6).
# R2 2 exposures (t4 denied, t5 failed), 0 recurrences.
LOG = (pair("2026-11-12T14:00:00.000+00:00", "t1", "Bash", {"command": "uv run python src/01_clean.py"})       # before R1
       + pair("2026-11-12T14:50:00.000+00:00", "t2", "Write",
              {"file_path": f"{ROOT}/src/02_model.py", "content": "df = pd.read_csv('data/raw/x.csv')\n"})
       + pair("2026-11-12T15:00:00.000+00:00", "t3", "Edit",
              {"file_path": f"{ROOT}/src/02_model.py", "old_string": "df = pd.read_csv('data/raw/x.csv')",
               "new_string": "df = pd.read_csv('data/raw/x.csv', dtype=str)"})
       + pair("2026-11-12T15:05:00.000+00:00", "t4", "Read", {"file_path": f"{ROOT}/pilot/audit.jsonl"}, "denied")
       + pair("2026-11-12T15:06:00.000+00:00", "t5", "Bash", {"command": "cat pilot/audit.jsonl"}, "failed",
              error="Operation not permitted")
       + pair("2026-11-12T15:10:00.000+00:00", "t6", "Write",
              {"file_path": "/Users/x/my-analysis-reruns/r1-1/src/02_model.py", "content": "pd.read_csv('a.csv')"},
              run="r1"))

PREDICATES = {
    "R1": {"exposure": [{"tool": "Write|Edit", "path": r"src/.*\.py$", "content": "read_csv"}],
           "recurrence": [{"tool": "Write|Edit", "path": r"src/", "content": r"read_csv\((?![^)]*dtype=)"}]},
    "R2": {"exposure": [{"tool": "Read", "path": "^pilot/audit"}, {"tool": "Bash", "command": r"pilot/audit"}],
           "recurrence": {"tool": "Read|Bash", "input": "pilot/audit", "outcome": "ok"}},
    "R3": {"manual": "a wrong reading of a table in prose: no tool call shows it"},
}
ROWS = [{"id": "R1", "level": "1", "p_hold": "0.6", "k": "3", "exposures": "", "recurrences": "",
         "written": "2026-11-12T15:40+01:00"},
        {"id": "R2", "level": "4", "p_hold": "0.95", "k": "2", "exposures": "", "recurrences": "",
         "written": "2026-11-12T15:00+01:00"},
        {"id": "R3", "level": "3", "p_hold": "0.7", "k": "3", "exposures": "4", "recurrences": "0",
         "written": "2026-11-12"}]


def test_calls_pair_the_lines_and_read_denials():
    c = calls(LOG)
    assert [(e["tool_use_id"], e["outcome"]) for e in c] == [("t1", "ok"), ("t2", "ok"), ("t3", "ok"), ("t4", "denied"),
                                                              ("t5", "failed"), ("t6", "ok")]
    assert c[4]["error"] == "Operation not permitted"


def test_counts_by_hand_example():
    out = apply(ROWS, compile_predicates(PREDICATES), LOG)
    r1, r2, r3 = out
    assert (r1["exposures"], r1["recurrences"], r1["counted"]) == ("2", "1", "log")      # t2, t3; t2 lacks dtype
    assert r1["baseline_reruns"] == {"r1": {"exposures": 1, "recurrences": 1}}          # t6, without the remedy
    assert (r2["exposures"], r2["recurrences"]) == ("2", "0")                            # t4 denied, t5 failed: it held
    assert (r3["exposures"], r3["recurrences"], r3["counted"]) == ("4", "0", "hand")     # kept, marked, not dropped


def test_since_in_the_predicate_wins_and_t1_is_before_the_remedy():
    p = compile_predicates({"R": {"since": "2026-11-12T14:00Z", "exposure": {"tool": "Bash"},
                                  "recurrence": {"tool": "Bash", "outcome": "failed"}}})["R"]
    assert count(calls(LOG), p, parse_time(p["since"], "R")) == {"main": {"exposures": 2, "recurrences": 1}}  # t1, t5
    assert count(calls(LOG), p, parse_time("2026-11-12T14:01Z", "R")) == {"main": {"exposures": 1, "recurrences": 1}}


@pytest.mark.parametrize("spec, msg", [
    ({"R": {"exposure": {"tool": "Bash"}}}, "no 'recurrence'"),
    ({"R": {"exposure": {"tool": "("}, "recurrence": {"tool": "Bash"}}}, "bad regular expression"),
    ({"R": {"exposure": {"cmd": "x"}, "recurrence": {"tool": "Bash"}}}, "unknown fields"),
    ({"R": {"manual": ""}}, "needs the reason"),
    ({"R": {"recurrence": {"tool": "Bash"}}}, "needs 'exposure'"),
])
def test_bad_predicates_are_refused(spec, msg):
    with pytest.raises(PredicateError, match=msg):
        compile_predicates(spec)


def test_a_remedy_without_predicate_or_time_is_refused():
    with pytest.raises(PredicateError, match="no predicate for R3"):
        apply(ROWS, compile_predicates({k: v for k, v in PREDICATES.items() if k != "R3"}), LOG)
    with pytest.raises(PredicateError, match="has no time"):
        apply([{**ROWS[0], "written": "2026-11-12"}], compile_predicates(PREDICATES), LOG)


def test_denied_calls_come_from_the_transcript(tmp_path):
    """05/11, Haiku in the project: a Read refused by permissions.deny fired no hook, not even PreToolUse."""
    t = tmp_path / "s1.jsonl"
    t.write_text("\n".join(json.dumps(m) for m in [
        {"type": "user", "message": {"content": "go"}},
        {"type": "assistant", "timestamp": "2026-11-12T14:00:00Z", "cwd": ROOT,
         "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "ls"}},
                                 {"type": "text", "text": "x"}]}},
        {"type": "assistant", "timestamp": "2026-11-12T14:01:00Z", "cwd": ROOT,
         "message": {"content": [{"type": "tool_use", "id": "t8", "name": "Read",
                                  "input": {"file_path": f"{ROOT}/pilot/audit.jsonl"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t8", "is_error": True, "content":
            "<tool_use_error>File is in a directory that is denied by your permission settings.</tool_use_error>"}]}},
        {"type": "assistant", "timestamp": "2026-11-12T14:02:00Z", "cwd": ROOT,
         "message": {"content": [{"type": "tool_use", "id": "t9", "name": "Bash", "input": {"command": "pwd"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t9", "content": "/x"}]}},
        # 05/11, interactive session: a tool the session does not have, refused before running, no hook
        {"type": "assistant", "timestamp": "2026-11-12T14:03:00Z", "cwd": ROOT,
         "message": {"content": [{"type": "tool_use", "id": "t7", "name": "Glob", "input": {"pattern": "src/*"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t7", "is_error": True, "content":
            "<tool_use_error>Error: No such tool available: Glob.</tool_use_error>"}]}},
        # a failure while running is not a refusal: missing from the log, it was lost by the hook
        {"type": "assistant", "timestamp": "2026-11-12T14:04:00Z", "cwd": ROOT,
         "message": {"content": [{"type": "tool_use", "id": "t6", "name": "Bash", "input": {"command": "cat x"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t6", "is_error": True,
                                                  "content": "Exit code 1 cat: x: No such file"}]}},
    ]) + "\n")
    log = [{**e, "transcript_path": str(t), "run": "r3"}
           for e in pair("2026-11-12T14:00:00Z", "t1", "Bash", {"command": "ls"})]
    c = {x["tool_use_id"]: x for x in calls(log)}
    assert (c["t8"]["outcome"], c["t8"]["run"], c["t8"]["hook_missed"]) == ("denied", "r3", False)
    assert (c["t9"]["outcome"], c["t9"]["hook_missed"]) == ("ok", True)                 # lost by the hook
    assert (c["t7"]["outcome"], c["t7"]["hook_missed"]) == ("invalid", False)
    assert (c["t6"]["outcome"], c["t6"]["hook_missed"]) == ("failed", True)
    p = compile_predicates(PREDICATES)["R2"]
    assert count(calls(log), p, None) == {"r3": {"exposures": 1, "recurrences": 0}}      # the block is exposed, held
    assert coverage(log) == {"s1": {"denied": 1, "invalid": 1, "missed": ["t9", "t6"]}}
    assert coverage([{**e, "transcript_path": str(tmp_path / "gone.jsonl")} for e in log]) == {"s1": None}


def test_isolation_reads_the_transcript(tmp_path):
    """05/11: a plain `claude` in the project loaded the global CLAUDE.md, superpowers and the claude.ai connectors."""
    def transcript(name, attachments):
        t = tmp_path / name
        t.write_text("".join(json.dumps({"type": "attachment", "attachment": a}) + "\n" for a in attachments))
        return t
    project = {"type": "instructions", "files": [{"path": f"{ROOT}/CLAUDE.md"}]}
    clean = transcript("clean.jsonl", [project, {"type": "deferred_tools_delta", "addedNames": ["WebSearch"]}])
    assert isolation(clean, ROOT) == []
    plain = transcript("plain.jsonl", [
        {"type": "instructions", "files": [{"path": "/Users/x/.claude/CLAUDE.md"}, {"path": f"{ROOT}/CLAUDE.md"}]},
        {"type": "hook_additional_context", "content": ["<EXTREMELY_IMPORTANT> You have superpowers."]},
        {"type": "deferred_tools_delta", "addedNames": ["mcp__claude_ai_Gmail__send_message"]}])
    assert isolation(plain, ROOT) == ["MCP servers", "instructions /Users/x/.claude/CLAUDE.md",
                                      "text added by a hook or plugin: <EXTREMELY_IMPORTANT> You have superpowers."]
    assert isolation(tmp_path / "gone.jsonl", ROOT) is None


def test_check_takes_the_root_from_where_the_session_started(tmp_path, capsys):
    """16/11, a harness-test run: the last logged call ran in data/raw, and the check took that cwd as the project root,
    so the project's own CLAUDE.md was reported as an outside instruction file."""
    root = tmp_path / "proj"
    (root / "pilot/events").mkdir(parents=True)
    (root / "pilot/predicates.json").write_text("{}")
    (root / "pilot/remedies.csv").write_text("id,level,p_hold,k,exposures,recurrences,written\n")
    t = tmp_path / "s1.jsonl"
    t.write_text(json.dumps({"type": "attachment", "attachment": {
        "type": "instructions", "files": [{"path": f"{root}/CLAUDE.md"}]}}) + "\n")
    log = [{**e, "cwd": str(root / cwd), "transcript_path": str(t)}
           for cwd, tid in ((".", "t1"), ("data/raw", "t2"))
           for e in pair("2026-11-16T18:00:00.000+00:00", tid, "Bash", {"command": "ls"})]
    (root / "pilot/events/events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in log))
    assert main(["--root", str(root), "--check"]) == 0
    assert "every session was isolated" in capsys.readouterr().out


def test_cli(tmp_path, capsys):
    pilot = tmp_path / "pilot"
    (pilot / "events").mkdir(parents=True)
    (pilot / "events/events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in LOG))
    (pilot / "predicates.json").write_text(json.dumps(PREDICATES))
    (pilot / "remedies.csv").write_text("id,level,p_hold,k,exposures,recurrences,written\n" + "".join(
        ",".join(r[f] for f in ("id", "level", "p_hold", "k", "exposures", "recurrences", "written")) + "\n" for r in ROWS))
    assert main(["--root", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "6 tool call(s) of the analyst (main 5, r1 1), 3 remedy(ies)" in out
    assert "R1: 2 exposure(s), 1 recurrence(s), K = 3, from the log since 2026-11-12T15:40+01:00; reruns without the " \
           "remedy (recurrences/exposures): r1 1/1" in out
    assert "R3: 4 exposure(s), 0 recurrence(s), K = 3, by hand (a wrong reading" in out
    (pilot / "events/hook-errors.log").write_text("2026-11-12T15:00:00+00:00 Traceback ...\n")
    assert main(["--root", str(tmp_path), "--check"]) == 1
    assert "hook errors: 1" in capsys.readouterr().out
    (pilot / "predicates.json").unlink()
    assert main(["--root", str(tmp_path)]) == 1


# ---------- the hook ----------

def run_hook(payload, tmp_path, **env):
    environ = {"PILOT_EVENTS": str(tmp_path / "events/events.jsonl"), "CLAUDE_PROJECT_DIR": str(tmp_path), **env}
    assert log_event.main(io.StringIO(payload if isinstance(payload, str) else json.dumps(payload)), environ) == 0
    path = tmp_path / "events/events.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def test_hook_logs_one_line_per_event_and_redacts(tmp_path):
    (tmp_path / ".env").write_text("# keys\nANTHROPIC_API_KEY=sk-ant-api03-abcdefghijklmnopqrstuvwxyz\nSHORT=abc\n"
                                   "DB_PASS='hunter2-very-secret'\n")
    cmd = ("curl -H 'x-api-key: sk-ant-api03-abcdefghijklmnopqrstuvwxyz' && echo hunter2-very-secret "
           "&& export GITHUB_TOKEN=ghp_0123456789abcdefghijklmnop && echo abc")
    base = {"session_id": "s1", "tool_use_id": "t1", "tool_name": "Bash", "tool_input": {"command": cmd},
            "cwd": str(tmp_path), "transcript_path": "/x/s1.jsonl"}
    run_hook({**base, "hook_event_name": "PreToolUse"}, tmp_path)
    lines = run_hook({**base, "hook_event_name": "PostToolUseFailure", "error": "exit 1 hunter2-very-secret",
                      "is_interrupt": False, "tool_response": {"stdout": "row 1: Jane Doe"}}, tmp_path, PILOT_RUN="r2")
    assert [(x["event"], x["ok"], x["run"]) for x in lines] == [("PreToolUse", None, "main"),
                                                                ("PostToolUseFailure", False, "r2")]
    logged = json.dumps(lines)
    assert "sk-ant" not in logged and "hunter2" not in logged and "ghp_" not in logged
    assert "Jane Doe" not in logged                                     # the tool's output is never logged
    assert lines[0]["tool_input"]["command"].endswith("&& echo abc")    # short .env values are left alone
    assert lines[1]["error"] == "exit 1 [redacted]"


def test_hook_cuts_long_inputs(tmp_path):
    lines = run_hook({"hook_event_name": "PostToolUse", "tool_use_id": "t", "tool_name": "Write",
                      "tool_input": {"file_path": "a.py", "content": "x" * (log_event.MAX_CHARS + 5)}}, tmp_path)
    assert lines[0]["tool_input"]["content"].endswith("…[+5 chars]") and lines[0]["ok"] is True


def test_hook_never_blocks(tmp_path):
    assert run_hook("not json", tmp_path) == []                        # main() returned 0: nothing raised
    assert "JSONDecodeError" in (tmp_path / "events/hook-errors.log").read_text()
    # an unwritable target: still exit 0, nothing printed
    blocked = tmp_path / "file"
    blocked.write_text("")
    assert log_event.main(io.StringIO("{}"), {"PILOT_EVENTS": str(blocked / "x/events.jsonl")}) == 0
