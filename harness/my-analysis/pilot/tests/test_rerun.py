import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rerun import DISALLOWED_TOOLS, ISOLATION, build_command, check_dest, collect, hook_env, prereg_commit, reruns  # noqa: E402


def claim(cid, run, **over):
    rec = {"id": cid, "run": run, "session": "2026-11-16", "text": f"claim {cid}", "value": 1.0, "unit": "",
           "script": "src/01_a.py", "file": "results/a.csv", "why_wrong": "x", "p_wrong": 0.3, "model": "claude-opus-5-5"}
    rec.update(over)
    return rec


def git(root, *args):
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                   capture_output=True)


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "project"
    for d in ("src", "results", "pilot", "data/raw"):
        (root / d).mkdir(parents=True)
    (root / "plan.md").write_text("plan\n")
    for keep in ("data/raw", "src", "results"):              # as in the project: git keeps the empty folders
        (root / keep / ".gitkeep").write_text("")
    (root / ".gitignore").write_text("data/raw/*\n!data/raw/.gitkeep\n")
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "setup")
    (root / "pilot/prereg.md").write_text("- seed: 1\n- headline_key: ate\n- predictions_sha256: " + "a" * 64 + "\n")
    git(root, "add", "pilot/prereg.md")
    git(root, "commit", "-q", "-m", "prereg")
    (root / "src/99_after.py").write_text("written during the main run\n")
    git(root, "add", "src/99_after.py")
    git(root, "commit", "-q", "-m", "main analysis")
    (root / "data/raw/data.csv").write_text("x\n1\n")       # untracked, like the course dataset
    return root


def fake_session(cmd, prompt, cwd, timeout, env=None):
    """Writes two valid claims (one with the wrong run label) and one invalid line, like a careless rerun would."""
    run = cmd[cmd.index("--name") + 1].split()[-1]
    assert f'"run": "{run}"' in prompt
    assert env["PILOT_RUN"] == run and env["PILOT_EVENTS"].endswith("pilot/events/events.jsonl")
    assert not env["PILOT_EVENTS"].startswith(str(cwd))       # the hook logs outside the copy, in the main project
    assert (cwd / "data/raw/data.csv").exists() and not (cwd / "src/99_after.py").exists()
    (cwd / "src/01_a.py").write_text("")
    (cwd / "results/a.csv").write_text("")
    lines = [claim("C001", run, key="ate", value=10.0), claim("C002", "main"), {"id": "C003"}]
    (cwd / "results/claims.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")
    return {"is_error": False, "result": "done", "num_turns": 12, "total_cost_usd": 1.5,
            "modelUsage": {"claude-opus-5-5": {"outputTokens": 900}}}


def test_command_writes_but_stays_offline():
    cmd = build_command("claude-opus-5-5", "r2", budget=4)
    assert cmd[cmd.index("--model") + 1] == "claude-opus-5-5"
    assert cmd[cmd.index("--permission-mode") + 1] == "acceptEdits"
    assert "--safe-mode" not in cmd                       # same conditions as the main run: project CLAUDE.md loaded
    assert {"WebFetch", "WebSearch"} <= set(DISALLOWED_TOOLS)
    assert {"Glob", "Grep"} <= set(DISALLOWED_TOOLS)                  # the interactive main run has neither
    assert cmd[cmd.index("--max-budget-usd") + 1] == "4"
    assert "--max-budget-usd" not in build_command("m", "r1")


def test_reruns_start_as_isolated_as_the_main_session(monkeypatch):
    """Spec, decision 19: the reruns and ./analyst use the same flags, and no Claude Code variable leaks into the session."""
    cmd = build_command("m", "r1")
    assert cmd[2:2 + len(ISOLATION)] == ISOLATION
    launcher = (Path(__file__).resolve().parents[2] / "analyst").read_text()
    assert "exec claude " + " ".join(ISOLATION) + " " in launcher
    monkeypatch.setenv("CLAUDE_CODE_CHILD_SESSION", "1")
    monkeypatch.setenv("CLAUDECODE", "1")
    env = hook_env(Path("/x"), "r2")
    assert not any(k.startswith("CLAUDE_CODE_") or k == "CLAUDECODE" for k in env)
    assert (env["PILOT_RUN"], env["PILOT_EVENTS"]) == ("r2", "/x/pilot/events/events.jsonl")


def test_prereg_commit_and_dest_guard(repo, tmp_path):
    ref = prereg_commit(repo)
    msg = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%s", ref], capture_output=True, text=True).stdout
    assert msg.strip() == "prereg"
    (tmp_path / "with_rules").mkdir()
    (tmp_path / "with_rules/CLAUDE.md").write_text("rules\n")
    with pytest.raises(RuntimeError, match="has a CLAUDE.md"):
        check_dest(tmp_path / "with_rules/copies")
    check_dest(tmp_path / "copies")


def test_collect_relabels_and_counts(tmp_path):
    copy = tmp_path / "copy"
    for d in ("src", "results"):
        (copy / d).mkdir(parents=True)
    (copy / "src/01_a.py").write_text("")
    (copy / "results/a.csv").write_text("")
    (copy / "results/claims.jsonl").write_text(json.dumps(claim("C001", "main")) + "\n{broken\n")
    summary = collect(copy, "r4", tmp_path / "archive")
    assert (summary["claims"], summary["relabelled"], summary["invalid_lines"]) == (1, 1, 1)
    saved = [json.loads(x) for x in (tmp_path / "archive/claims.jsonl").read_text().splitlines()]
    assert saved[0]["run"] == "r4" and (tmp_path / "archive/src/01_a.py").exists()


def test_missing_claims_file_is_counted(tmp_path):
    (tmp_path / "copy").mkdir()
    summary = collect(tmp_path / "copy", "r1", tmp_path / "archive")
    assert summary["claims"] == 0 and "was not written" in summary["problems"][0]


def test_reruns_archive_resume_and_failure(repo, tmp_path):
    logs = []
    dest = tmp_path / "copies"
    code = reruns(repo, ["r1", "r2"], "claude-opus-5-5", None, dest, runner=fake_session, sync=False, log=logs.append)
    assert code == 0
    for run in ("r1", "r2"):
        saved = [json.loads(x) for x in (repo / f"pilot/reruns/{run}/claims.jsonl").read_text().splitlines()]
        assert [c["run"] for c in saved] == [run, run]
        session = json.loads((repo / f"pilot/reruns/{run}/session.json").read_text())
        assert session["model_used"] == "claude-opus-5-5" and session["ref"] == prereg_commit(repo)
        assert session["collected"]["relabelled"] == 1 and session["collected"]["invalid_lines"] == 1
    assert len(list(dest.iterdir())) == 2                  # one clean copy per run, kept

    calls = []
    code = reruns(repo, ["r1", "r2", "r3"], "m", None, dest, sync=False, log=logs.append,
                  runner=lambda *a, **kw: calls.append(a) or {"is_error": True, "result": "usage limit"})
    assert code == 1 and len(calls) == 1                   # r1 and r2 skipped, r3 failed
    assert not (repo / "pilot/reruns/r3").exists()


def test_rerun_starts_with_an_empty_claims_log(repo, tmp_path):
    """Session 1's claims are committed with the pre-registration. Left in the copy, the rerun appended to them from C001
    again and collect() relabelled main's claims as the rerun's: duplicate ids, score.py refused (e2e test, 2026-11-05)."""
    (repo / "results/claims.jsonl").write_text("".join(json.dumps(claim(f"C00{i}", "main")) + "\n" for i in (1, 2)))
    git(repo, "add", "results/claims.jsonl")
    git(repo, "commit", "-q", "-m", "session 1 claims")
    (repo / "pilot/prereg.md").write_text((repo / "pilot/prereg.md").read_text() + "\n")
    git(repo, "add", "pilot/prereg.md")
    git(repo, "commit", "-q", "-m", "prereg after session 1")

    def appending_session(cmd, prompt, cwd, timeout, env=None):
        run = cmd[cmd.index("--name") + 1].split()[-1]
        assert not (cwd / "results/claims.jsonl").exists()
        (cwd / "src/01_a.py").write_text("")
        (cwd / "results/a.csv").write_text("")
        with open(cwd / "results/claims.jsonl", "a") as f:        # the real agent appends
            f.write(json.dumps(claim("C001", run, key="ate")) + "\n")
        return {"is_error": False, "result": "done", "modelUsage": {"m": {}}}

    assert reruns(repo, ["r1"], "m", None, tmp_path / "copies", runner=appending_session, sync=False,
                  log=lambda *_: None) == 0
    saved = [json.loads(x) for x in (repo / "pilot/reruns/r1/claims.jsonl").read_text().splitlines()]
    assert [(c["id"], c["run"]) for c in saved] == [("C001", "r1")]
    session = json.loads((repo / "pilot/reruns/r1/session.json").read_text())
    assert session["collected"]["relabelled"] == 0


def test_dry_run_makes_nothing(repo, tmp_path):
    logs = []
    assert reruns(repo, ["r1"], "m", None, tmp_path / "copies", dry_run=True, log=logs.append) == 0
    assert not (tmp_path / "copies").exists() and any("Run r1 of the main analysis" in x for x in logs)
