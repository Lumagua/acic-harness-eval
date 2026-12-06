#!/usr/bin/env python3
"""Tests of prereg_check.py on throwaway git repositories. Run: python3 test_prereg_check.py (exit 0 = all pass).

Each check must pass on an untouched fixture and fail on the tampering it exists to catch.
"""

import datetime
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

import prereg_check as pc

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("PASS" if ok else "FAIL", name, f"| {detail}" if detail else "")


def git(repo, *args):
    p = subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr)
    return p.stdout.strip()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def new_repo(root, name):
    repo = Path(root) / name
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    return repo


def seal_fixture(root, name):
    """A repository with one sealed file, its SHA256SUMS, and a later unrelated commit."""
    repo = new_repo(root, name)
    (repo / "sealed").mkdir()
    (repo / "sealed" / "plan.md").write_text("rule 1\n")
    (repo / "sealed" / "SHA256SUMS").write_text(f"{digest(repo / 'sealed' / 'plan.md')}  plan.md\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "seal")
    commit = git(repo, "rev-parse", "--short=7", "HEAD")
    (repo / "other.txt").write_text("x\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "later work")
    return repo, commit


def arm_fixture(root, name):
    repo = new_repo(root, name)
    (repo / "answers" / "ite").mkdir(parents=True)
    (repo / "answers" / "satt.csv").write_text("dataset_id,estimate,ci_low,ci_high\na,1,0,2\n")
    (repo / "answers" / "ite" / "a.csv").write_text("row,ite\n1,1\n")
    (repo / "notes.txt").write_text("n\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "answers")
    git(repo, "tag", "-a", "freeze", "-m", "frozen")
    return repo, git(repo, "rev-parse", "--short=7", "HEAD")


def reference_fixture(root, name):
    """Answers that git does not track, frozen by a tagged SHA256SUMS, as in this project."""
    repo = new_repo(root, name)
    (repo / ".gitignore").write_text("answers/\n")
    lines = []
    for arm in pc.R_ARMS:
        base = repo / "answers" / arm
        (base / "ite").mkdir(parents=True)
        (base / "satt.csv").write_text(f"dataset_id,estimate,ci_low,ci_high\na,{len(arm)},0,9\n")
        (base / "ite" / "a.csv").write_text("row,ite\n1,1\n")
        for rel in (f"answers/{arm}/satt.csv", f"answers/{arm}/ite/a.csv"):
            lines.append(f"{digest(repo / rel)}  {rel}")
    (repo / "r_freeze").mkdir()
    (repo / pc.R_SUMS).write_text("\n".join(lines) + "\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "freeze R")
    git(repo, "tag", "-a", pc.R_TAG, "-m", "frozen")
    return repo


with tempfile.TemporaryDirectory() as root:
    # --- seals
    repo, commit = seal_fixture(root, "seal_ok")
    check("seal: untouched file passes", pc.check_seal(repo, commit, "sealed", ["plan.md"]) == [])

    repo, commit = seal_fixture(root, "seal_disk")
    (repo / "sealed" / "plan.md").write_text("rule 1, edited\n")
    p = pc.check_seal(repo, commit, "sealed", ["plan.md"])
    check("seal: an edit on disk is caught", any("on disk differs" in x for x in p) and any("does not hash" in x for x in p), p)

    repo, commit = seal_fixture(root, "seal_commit")
    (repo / "sealed" / "plan.md").write_text("rule 2\n")
    (repo / "sealed" / "SHA256SUMS").write_text(f"{digest(repo / 'sealed' / 'plan.md')}  plan.md\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "rewrite the plan and its checksum")
    p = pc.check_seal(repo, commit, "sealed", ["plan.md"])
    check("seal: a committed rewrite with a new checksum is caught", any("changed between" in x for x in p), p)

    repo, commit = seal_fixture(root, "seal_sums")
    (repo / "sealed" / "SHA256SUMS").write_text("0" * 64 + "  plan.md\n")
    p = pc.check_seal(repo, commit, "sealed", ["plan.md"])
    check("seal: a wrong checksum is caught", any("does not hash" in x for x in p), p)

    repo, commit = seal_fixture(root, "seal_ancestor")
    git(repo, "checkout", "-q", "--orphan", "other")
    git(repo, "commit", "-q", "-m", "unrelated history")
    p = pc.check_seal(repo, commit, "sealed", ["plan.md"])
    check("seal: a history without the sealing commit is caught", any("not an ancestor" in x for x in p), p)

    # --- agent arms
    repo, commit = arm_fixture(root, "arm_ok")
    check("arm: frozen answers pass", pc.check_arm(repo, "freeze", commit) == [])
    (repo / "notes.txt").write_text("changed outside answers\n")
    check("arm: a change outside answers/ does not matter", pc.check_arm(repo, "freeze", commit) == [])

    repo, commit = arm_fixture(root, "arm_edit")
    (repo / "answers" / "satt.csv").write_text("dataset_id,estimate,ci_low,ci_high\na,1.5,0,2\n")
    p = pc.check_arm(repo, "freeze", commit)
    check("arm: an edited answer is caught", any("differs from" in x for x in p), p)

    repo, commit = arm_fixture(root, "arm_commit")
    (repo / "answers" / "satt.csv").write_text("dataset_id,estimate,ci_low,ci_high\na,1.5,0,2\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "new answers after the freeze")
    p = pc.check_arm(repo, "freeze", commit)
    check("arm: answers committed after the freeze are caught", any("differs from" in x for x in p), p)

    repo, commit = arm_fixture(root, "arm_extra")
    (repo / "answers" / "ite" / "b.csv").write_text("row,ite\n1,2\n")
    p = pc.check_arm(repo, "freeze", commit)
    check("arm: an extra answer file is caught", any("untracked" in x for x in p), p)

    repo, commit = arm_fixture(root, "arm_moved")
    (repo / "notes.txt").write_text("n2\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "later")
    git(repo, "tag", "-f", "-a", "freeze", "-m", "moved")
    p = pc.check_arm(repo, "freeze", commit)
    check("arm: a moved tag is caught", any("expected" in x for x in p), p)

    repo, commit = arm_fixture(root, "arm_noref")
    check("arm: a missing reference is caught", any("not found" in x for x in pc.check_arm(repo, "no-such-tag", commit)))

    # --- reference arms
    repo = reference_fixture(root, "ref_ok")
    check("reference arms: frozen answers pass", pc.check_reference_arms(repo) == [])

    repo = reference_fixture(root, "ref_edit")
    (repo / "answers" / "R-BART" / "satt.csv").write_text("dataset_id,estimate,ci_low,ci_high\na,7,0,9\n")
    p = pc.check_reference_arms(repo)
    check("reference arms: an edited answer is caught", any("missing or changed" in x for x in p), p)

    repo = reference_fixture(root, "ref_missing")
    (repo / "answers" / "R-OLS" / "ite" / "a.csv").unlink()
    p = pc.check_reference_arms(repo)
    check("reference arms: a missing file is caught", any("missing or changed" in x for x in p), p)

    repo = reference_fixture(root, "ref_extra")
    (repo / "answers" / "R-BART-plain" / "ite" / "b.csv").write_text("row,ite\n1,2\n")
    p = pc.check_reference_arms(repo)
    check("reference arms: an extra answer file is caught", any("not in" in x for x in p), p)

    repo = reference_fixture(root, "ref_sums")
    text = (repo / pc.R_SUMS).read_text()
    (repo / "answers" / "R-BART" / "satt.csv").write_text("dataset_id,estimate,ci_low,ci_high\na,7,0,9\n")
    old = [l for l in text.splitlines() if l.endswith("answers/R-BART/satt.csv")][0]
    (repo / pc.R_SUMS).write_text(text.replace(old, f"{digest(repo / 'answers/R-BART/satt.csv')}  answers/R-BART/satt.csv"))
    p = pc.check_reference_arms(repo)
    check("reference arms: answers and checksums rewritten together are caught", any("differs from the one tagged" in x for x in p), p)

    repo = reference_fixture(root, "ref_notag")
    git(repo, "tag", "-d", pc.R_TAG)
    check("reference arms: a missing tag is caught", any("not found" in x for x in pc.check_reference_arms(repo)))

# --- date and the arms that may be scored
check("date: the day before is refused", pc.check_date(pc.OPEN_NOT_BEFORE - datetime.timedelta(days=1)) != [])
check("date: the day itself is accepted", pc.check_date(pc.OPEN_NOT_BEFORE) == [])
check("scoring: B-try1 is not an arm of the plan", pc.answers_dir("B-try1") is None
      and "not one of the arms" in pc.problems_for_scoring("B-try1", pc.ARMS_ROOT / "B-try1" / "answers")[0])
check("scoring: B read from another folder is refused",
      "is scored from" in pc.problems_for_scoring("B", pc.ARMS_ROOT / "B-try1" / "answers")[0])
check("scoring: the reference arms are scored from answers/<arm>", pc.answers_dir("R-BART") == pc.HERE / "answers" / "R-BART")

print(f"{sum(results)} of {len(results)} tests pass")
sys.exit(0 if all(results) else 1)
