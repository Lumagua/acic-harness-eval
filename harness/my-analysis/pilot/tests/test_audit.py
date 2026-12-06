import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audit import (DISALLOWED_TOOLS, SHOWN_STAGE2, audit, build_command, build_prompt, make_workspace,  # noqa: E402
                   model_used, parse_output, parse_stage2)


def claim(cid, **over):
    rec = {"id": cid, "run": "main", "session": "2026-11-12", "text": f"claim {cid}", "value": 1.0,
           "unit": "", "script": "src/01_a.py", "file": "results/a.csv", "why_wrong": "WHY-SECRET", "p_wrong": 0.37,
           "model": "claude-opus-5-5"}
    rec.update(over)
    return rec


def project(tmp_path, claims):
    for d in ("src", "results", "pilot", "data/raw"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "src/01_a.py").write_text("")
    (tmp_path / "results/a.csv").write_text("")
    (tmp_path / "data/raw/toy.csv").write_text("x\n1\n")
    (tmp_path / "data/README.md").write_text("columns\n")
    (tmp_path / "plan.md").write_text("plan\n")
    (tmp_path / "results/claims.jsonl").write_text("\n".join(json.dumps(c) for c in claims) + "\n")
    return tmp_path


def answer(cid, verdict="agree", p=0.1, recomputed=1.0):
    return json.dumps({"id": cid, "verdict": verdict, "recomputed": recomputed, "p_wrong": p, "evidence": "mean = 1.0"})


def explanation(cid, after="analyst_wrong"):
    return json.dumps({"id": cid, "cause": "filter", "verdict_after": after, "evidence": "line 3"})


def listed(prompt, marker):
    return [json.loads(line) for line in prompt.split(marker, 1)[1].strip().splitlines() if line.startswith("{")]


def test_stage1_prompt_hides_p_why_model_and_the_analysts_files():
    prompt = build_prompt("TEMPLATE", [claim("C001", key="ate", se=0.2)])
    for hidden in ("p_wrong", "0.37", "claude-opus", "WHY-SECRET", "src/01_a.py", "results/a.csv"):
        assert hidden not in prompt
    assert json.loads(prompt.strip().splitlines()[-1]) == {"id": "C001", "text": "claim C001", "value": 1.0, "unit": "",
                                                           "se": 0.2, "key": "ate"}


def test_stage2_prompt_shows_the_files_and_the_auditors_own_numbers():
    prompt = build_prompt("T", [claim("C002")], SHOWN_STAGE2, {"C002": {"your_recomputed": 2.0, "your_evidence": "e"}})
    row = json.loads(prompt.strip().splitlines()[-1])
    assert row["script"] == "src/01_a.py" and row["your_recomputed"] == 2.0
    assert "p_wrong" not in row and "why_wrong" not in row


def test_command_is_isolated_and_read_only():
    cmd = build_command("claude-sonnet-5-5")
    assert "--safe-mode" in cmd and "--no-session-persistence" in cmd
    assert cmd[cmd.index("--model") + 1] == "claude-sonnet-5-5"
    for tool in ("Edit", "Write"):
        assert tool in DISALLOWED_TOOLS
    assert "Bash" not in cmd  # Bash only through the uv run python pattern
    assert "Bash(uv run python:*)" in cmd


def test_workspace_holds_only_data_readme_and_plan(tmp_path):
    root = project(tmp_path / "project", [claim("C001")])
    ws = make_workspace(root, sync=False)
    assert (ws / "data/raw/toy.csv").exists() and (ws / "plan.md").exists() and (ws / "data/README.md").exists()
    for absent in ("src", "results", "pilot"):
        assert not (ws / absent).exists()
    sandbox = json.loads((ws / ".claude/settings.json").read_text())["sandbox"]
    assert sandbox["enabled"] and not sandbox["allowUnsandboxedCommands"]
    assert str(root) in sandbox["filesystem"]["denyRead"] and sandbox["network"]["allowedDomains"] == []


def test_parse_output_good_bad_and_missing():
    text = "\n".join([
        "Here are the results:",
        answer("C001"),
        answer("C002", verdict="maybe"),
        answer("C003", p=1.4),
        answer("C009"),
        answer("C001", verdict="disagree"),
        "{broken",
    ])
    records, problems = parse_output(text, {"C001", "C002", "C003", "C004"})
    assert [r["id"] for r in records] == ["C001"]
    assert records[0]["verdict"] == "agree"
    joined = " | ".join(problems)
    for expected in ("C002: verdict 'maybe'", "C003: p_wrong 1.4", "unexpected id 'C009'",
                     "C001: answered twice", "unparsable line", "C004: no valid answer"):
        assert expected in joined


def test_parse_stage2():
    records, problems = parse_stage2("\n".join([explanation("C002"), explanation("C003", after="maybe")]),
                                     {"C002", "C003"})
    assert records == [{"id": "C002", "cause": "filter", "verdict_after": "analyst_wrong", "evidence": "line 3"}]
    assert any("verdict_after 'maybe'" in p for p in problems)


def test_model_used_reads_metadata():
    meta = {"modelUsage": {"claude-haiku-5-5": {"outputTokens": 10}, "claude-sonnet-5-5": {"outputTokens": 900}}}
    assert model_used(meta, "fallback") == "claude-sonnet-5-5"
    assert model_used({}, "fallback") == "fallback"


def test_two_stages_batches_resume_and_writes(tmp_path):
    root = project(tmp_path / "project", [claim(f"C00{i}") for i in range(1, 6)] + [claim("C001", run="r1")])
    calls, skip = [], {"C004"}      # C004 gets no answer the first time

    def fake(cmd, prompt, cwd):
        if "## Disagreements to explain" in prompt:
            ids = [r["id"] for r in listed(prompt, "## Disagreements to explain")]
            calls.append(("stage 2", ids, cwd == root))
            return {"result": "\n".join(explanation(i) for i in ids), "is_error": False}
        ids = [r["id"] for r in listed(prompt, "## Claims to audit")]
        calls.append(("stage 1", ids, (cwd / "plan.md").exists() and not (cwd / "src").exists()))
        result = "\n".join(answer(i, verdict="disagree" if i == "C002" else "agree") for i in ids if i not in skip)
        return {"result": result, "is_error": False, "modelUsage": {"claude-sonnet-5-5": {"outputTokens": 5}}}

    out = root / "pilot/audit.jsonl"
    logs = []
    code = audit(root, root / "results/claims.jsonl", "main", "claude-sonnet-5-5", 2, out, runner=fake, sync=False,
                 log=logs.append)
    assert code == 1  # C004 missing
    assert calls == [("stage 1", ["C001", "C002"], True), ("stage 1", ["C003", "C004"], True),
                     ("stage 1", ["C005"], True), ("stage 2", ["C002"], True)]
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert [r["id"] for r in rows] == ["C001", "C002", "C003", "C005"]
    assert all(r["run"] == "main" and r["model"] == "claude-sonnet-5-5" for r in rows)
    assert rows[1]["verdict"] == "disagree"
    stage2 = [json.loads(line) for line in (root / "pilot/audit_stage2.jsonl").read_text().splitlines()]
    assert [(r["id"], r["verdict_after"]) for r in stage2] == [("C002", "analyst_wrong")]
    assert all("disagree" not in line and "analyst_wrong" not in line for line in logs)  # the log never shows verdicts

    calls.clear()
    skip.clear()
    code = audit(root, root / "results/claims.jsonl", "main", "claude-sonnet-5-5", 2, out, runner=fake, sync=False,
                 log=logs.append)
    assert code == 0 and calls == [("stage 1", ["C004"], True)]   # only the missing claim; C002 already explained


def test_audit_stops_on_invalid_claims(tmp_path):
    root = project(tmp_path, [claim("C001", p_wrong=3)])
    logs = []
    code = audit(root, root / "results/claims.jsonl", "main", "m", 5, root / "pilot/audit.jsonl",
                 runner=lambda *a: {}, sync=False, log=logs.append)
    assert code == 1 and "fix them first" in logs[0]
    assert not (root / "pilot/audit.jsonl").exists()


def test_failed_session_is_retried_later(tmp_path):
    root = project(tmp_path, [claim("C001")])
    out = root / "pilot/audit.jsonl"
    code = audit(root, root / "results/claims.jsonl", "main", "m", 5, out, sync=False,
                 runner=lambda *a: {"is_error": True, "result": "rate limited"}, log=lambda s: None)
    assert code == 1 and not out.exists()
