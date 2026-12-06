import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prereg_check import main, problems  # noqa: E402
from rerun import prereg_commit  # noqa: E402
from score import remedies  # noqa: E402

PILOT = Path(__file__).resolve().parents[1]
TEMPLATE = (PILOT / "prereg.md").read_text()
PREDICTIONS = (PILOT / "predictions.template.md").read_text()
PLAN = "Question ... quantity key: diff_promo\n"
SHA_LINE = re.compile(r"- predictions_sha256: <[^>\n]+>")


def fill(text):
    return re.sub(r"<(?!!)[^<>\n]+>", "x", text)


def filled(digest="a" * 64, text=TEMPLATE):
    """The template with every placeholder replaced, as a finished pre-registration would be."""
    text = text.replace("- seed: <a number drawn now, e.g. uv run python -c \"import secrets; "
                        "print(secrets.randbelow(10**6))\">", "- seed: 482913")
    text = text.replace("- headline_key: <the key, from plan.md, of the one number the report is about>",
                        "- headline_key: diff_promo")
    if digest:
        text = SHA_LINE.sub(f"- predictions_sha256: {digest}", text)
    return fill(text) if digest else text


def git(root, *args):
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                   capture_output=True)


def test_template_is_not_complete():
    found = problems(TEMPLATE, PLAN)
    assert "seed is not a number" in found and "headline_key is not set" in found
    assert "predictions_sha256 is not a SHA-256" in found
    assert sum("placeholder" in p for p in found) >= 8
    assert not any("<!--" in p for p in found)                 # HTML comments are not placeholders


def test_filled_template_is_complete():
    assert problems(filled(), PLAN) == []
    assert problems(filled(), "plan without the key\n") == ["headline_key 'diff_promo' is not named in plan.md"]


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "pilot").mkdir()
    (tmp_path / "plan.md").write_text(PLAN)
    (tmp_path / ".gitignore").write_text("pilot/predictions.md\n")
    (tmp_path / "pilot/prereg.md").write_text(TEMPLATE)
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "template")
    return tmp_path


def test_rerun_refuses_a_template_commit(repo):
    with pytest.raises(RuntimeError, match="not complete"):
        prereg_commit(repo)


def test_sealed_predictions_hash_commit_and_tamper(repo, capsys):
    (repo / "pilot/predictions.md").write_text(fill(PREDICTIONS))
    digest = hashlib.sha256((repo / "pilot/predictions.md").read_bytes()).hexdigest()
    # prereg filled except the hash: the check prints the line to paste
    (repo / "pilot/prereg.md").write_text(fill(filled(digest=None)).replace("- predictions_sha256: x",
                                                                             "- predictions_sha256: <hash>"))
    assert main([str(repo)]) == 1
    assert f"- predictions_sha256: {digest}" in capsys.readouterr().out
    (repo / "pilot/prereg.md").write_text(filled(digest))
    assert main([str(repo)]) == 1
    assert "uncommitted changes" in capsys.readouterr().out
    git(repo, "commit", "-q", "-am", "prereg")
    assert main([str(repo)]) == 0
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    assert f"cite commit {head}" in capsys.readouterr().out
    assert prereg_commit(repo) == head
    (repo / "pilot/predictions.md").write_text(fill(PREDICTIONS) + "\nchanged my mind\n")
    assert main([str(repo)]) == 1
    assert "has changed since its hash" in capsys.readouterr().out


def test_predictions_must_be_ignored_by_git(repo, capsys):
    (repo / ".gitignore").write_text("")
    (repo / "pilot/predictions.md").write_text(fill(PREDICTIONS))
    digest = hashlib.sha256((repo / "pilot/predictions.md").read_bytes()).hexdigest()
    (repo / "pilot/prereg.md").write_text(filled(digest))
    git(repo, "commit", "-q", "-am", "prereg")
    assert main([str(repo)]) == 1
    assert "not ignored by git" in capsys.readouterr().out


def test_remedy_without_k_uses_the_default():
    row = {"id": "R1", "level": "1", "p_hold": "0.6", "k": "", "exposures": "4", "recurrences": "0"}
    assert remedies([row], default_k=5)["open"] == 1         # 4 exposures < 5: not yet held
    assert remedies([row], default_k=3)["resolved"] == 1
