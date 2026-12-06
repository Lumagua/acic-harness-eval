"""Tests of codex_step.py without calling any model. Run: python3 -m pytest -q test_codex_step.py"""

from pathlib import Path

import codex_step as cs


def write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def test_stage_copies_only_the_listed_files(tmp_path):
    arm, dest = tmp_path / "arm", tmp_path / "stage"
    write(arm, "docs/specs/s.md", "spec\n")
    write(arm, "TASK.md", "task\n")
    write(arm, "src/aipw.py", "code\n")
    write(arm, "logs/claude/t.jsonl", "transcript\n")
    given = cs.stage(arm, cs.STEPS["astra-spec"]["files"], dest)
    assert sorted(given) == ["TASK.md", "docs/specs/s.md"]
    assert sorted(str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file()) == ["TASK.md", "docs/specs/s.md"]
    assert given["TASK.md"] == cs.sha256(arm / "TASK.md")


def test_terra_never_gets_the_code_or_the_measurement_files(tmp_path):
    arm, dest = tmp_path / "arm", tmp_path / "stage"
    for rel in ["docs/specs/s.md", "TASK.md", "pyproject.toml", "uv.lock", "data/raw/dev/a.csv.gz",
                "data/raw/measure/b.csv.gz", "src/aipw.py", "results/report.md", "plan.md"]:
        write(arm, rel, "x\n")
    given = cs.stage(arm, cs.STEPS["terra"]["files"], dest)
    assert sorted(given) == ["TASK.md", "data/raw/dev/a.csv.gz", "docs/specs/s.md", "pyproject.toml", "uv.lock"]


def test_profile_is_an_allow_list_and_only_terra_writes(tmp_path):
    ro = " ".join(cs.command("astra-spec", tmp_path, tmp_path / "l.md", "p"))
    rw = " ".join(cs.command("terra", tmp_path, tmp_path / "l.md", "p"))
    assert f'":minimal"="read", "{tmp_path}"="read"' in ro
    assert f'"{tmp_path}"="write"' in rw
    for c in (ro, rw):
        assert 'default_permissions="carm"' in c and "--ignore-user-config" in c
        assert "--ephemeral" not in c  # the rollout is the full record (code mode calls are not in --json)
        assert 'web_search="disabled"' in c and "--disable apps" in c and "-s " not in c
        assert "skills.include_instructions=false" in c and "skills.bundled.enabled=false" in c


def test_each_step_uses_its_model():
    got = {s: cs.command(s, Path("/x"), Path("/x/l"), "p")[3] for s in cs.STEPS}
    assert got == {"probe": "gpt-6.1-sol", "astra-spec": "gpt-6-astra", "terra": "gpt-6.1-terra",
                   "astra-method": "gpt-6-astra"}


def test_produced_lists_new_and_changed_files_but_not_the_venv(tmp_path):
    write(tmp_path, "TASK.md", "task\n")
    write(tmp_path, "docs/specs/s.md", "spec\n")
    given = {"TASK.md": cs.sha256(tmp_path / "TASK.md"), "docs/specs/s.md": cs.sha256(tmp_path / "docs/specs/s.md")}
    write(tmp_path, "docs/specs/s.md", "spec edited\n")
    write(tmp_path, "out/estimates.csv", "a,b\n")
    write(tmp_path, ".venv/lib/x.py", "pkg\n")
    assert [str(p) for p in cs.produced(tmp_path, given)] == ["docs/specs/s.md", "out/estimates.csv"]


def test_rollouts_of_other_sessions_are_never_taken_from_the_shared_home(tmp_path):
    for home in (tmp_path / ".codex", tmp_path / ".codex-armc"):
        write(home, "sessions/2026/11/18/rollout-a-THREAD1.jsonl", "{}\n")
        write(home, "sessions/2026/11/18/rollout-b-OTHER.jsonl", "{}\n")
    events = '{"type":"thread.started","thread_id":"THREAD1"}\n{"type":"turn.started"}\n'
    tid = cs.thread_id(events)
    assert [p.name for p in cs.new_rollouts(tmp_path / ".codex", 0, tid)] == ["rollout-a-THREAD1.jsonl"]
    assert len(cs.new_rollouts(tmp_path / ".codex-armc", 0, tid)) == 2


def test_the_error_codex_reports_is_kept():
    events = ('{"type":"thread.started","thread_id":"T"}\n{"type":"turn.started"}\n'
              '{"type":"error","message":"You’ve hit your usage limit. Try again at Nov 19th, 2026 4:04 PM."}\n'
              '{"type":"turn.failed","error":{"message":"You’ve hit your usage limit. Try again at Nov 19th, 2026 4:04 PM."}}\n')
    assert cs.error_message(events).startswith("You’ve hit your usage limit")
    assert cs.error_message('{"type":"turn.completed"}\n') is None


def test_prompts_that_touch_the_claims_log_say_it_is_append_only():
    # 19/11: arm_C_audit_fix.md asked to "point" claims C037/C038 elsewhere, and the agent edited those lines of an
    # append-only log (remedy R5). That prompt was already used, so it stays as the record of the deviation.
    used_before_the_rule = {"arm_C_audit_fix.md"}
    for p in sorted((cs.HERE / "prompts").glob("*.md")):
        text = p.read_text(encoding="utf-8")
        if "claims.jsonl" in text and p.name not in used_before_the_rule:
            assert "append only" in text.lower(), p.name


def test_prompts_for_c_do_not_name_the_benchmark():
    for p in sorted((cs.HERE / "prompts").glob("arm_C*.md")):
        assert not cs.BENCHMARK_NAMES.search(p.read_text(encoding="utf-8")), p.name
