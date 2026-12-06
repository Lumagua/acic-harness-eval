"""Tests of make_arm.benchmark_mentions. Run: python3 -m pytest -q test_make_arm.py"""

from pathlib import Path

from make_arm import benchmark_mentions


def write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def test_the_two_leaks_seen_on_17_11_are_caught(tmp_path):
    write(tmp_path, "README.md", "# Arm B\n\nACIC harness test, arm B. Start the session with `./analyst`.\n")
    write(tmp_path, "pilot/exposures.py", "x = 1\n    # (16/11, ACIC arm A3: the last one ran in data/raw)\n")
    assert benchmark_mentions(tmp_path) == ["README.md:3", "pilot/exposures.py:2"]


def test_other_names_are_caught_in_any_case(tmp_path):
    write(tmp_path, "plan.md", "Like Dorie et al.\n")
    write(tmp_path, "notes.txt", "the Collaborative PERINATAL Project\nvdorie/aciccomp\n")
    assert benchmark_mentions(tmp_path) == ["notes.txt:1", "notes.txt:2", "plan.md:1"]


def test_folder_names_agent_data_and_git_are_allowed(tmp_path):
    write(tmp_path, ".claude/settings.json", '["Read(~/acic-arms/A1/**)", "Read(~/Documents/acic-eval/**)"]\n')
    write(tmp_path, "README.md", "# Arm B\n\nHarness test, arm B. Start the session with `./analyst`.\n")
    write(tmp_path, "data/raw/README", "acic\n")
    write(tmp_path, ".git/COMMIT_EDITMSG", "ACIC\n")
    write(tmp_path, ".venv/lib/statsmodels/births.html", "perinatal mortality\n")
    (tmp_path / "data/raw/x.csv.gz").write_bytes(b"\x1f\x8b\x00\xffACIC")
    assert benchmark_mentions(tmp_path) == []
