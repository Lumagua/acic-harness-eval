"""Check the pre-registration and print the commit to cite (pilot, task 6).

The pre-registration is complete when no <placeholder> is left, the seed is a number, the headline key is set (and named in
plan.md), and the sealed predictions match: pilot/predictions.md (untracked, unreadable by the agent) is filled and its
SHA-256 is the predictions_sha256 written in pilot/prereg.md. It counts only once prereg.md is committed with no later
changes: the hash printed here is the one the report cites, and the commit pilot/rerun.py copies.

Usage:
    uv run python pilot/prereg_check.py          # exit 0 and the hash if complete and committed, 1 otherwise
"""

import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_truth import _parse_prereg, prereg_params  # noqa: E402

PLACEHOLDER = re.compile(r"<(?!!)[^<>\n]+>")   # <question>, <0–1>; not HTML comments


def placeholders(text):
    return [f"line {n}: placeholder {m.group(0)[:60]}" for n, line in enumerate(text.splitlines(), start=1)
            for m in PLACEHOLDER.finditer(line)]


def problems(text, plan_text=None):
    """Return the reasons why a pre-registration text is not complete (the sealed predictions are checked in main)."""
    found = placeholders(text)
    seed, headline = _parse_prereg(text)
    if seed is None:
        found.append("seed is not a number")
    if not headline:
        found.append("headline_key is not set")
    elif plan_text is not None and headline not in plan_text:
        found.append(f"headline_key '{headline}' is not named in plan.md")
    if not re.fullmatch(r"[0-9a-f]{64}", prereg_params(text).get("predictions_sha256", "")):
        found.append("predictions_sha256 is not a SHA-256")
    return found


def sealed(prereg_text, predictions_path):
    """Problems with the sealed predictions, and their SHA-256 (None if the file is missing)."""
    if not predictions_path.exists():
        return ["pilot/predictions.md does not exist: copy pilot/predictions.template.md and fill it"], None
    data = predictions_path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    found = [f"predictions.md {p}" for p in placeholders(data.decode("utf-8"))]
    declared = prereg_params(prereg_text).get("predictions_sha256", "")
    if re.fullmatch(r"[0-9a-f]{64}", declared) and declared != digest:
        found.append("predictions.md has changed since its hash was written in prereg.md")
    return found, digest


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True).stdout.strip()


def main(argv=None):
    root = Path(argv[0] if argv else ".").resolve()
    path, plan = root / "pilot/prereg.md", root / "plan.md"
    text = path.read_text(encoding="utf-8")
    found = problems(text, plan.read_text(encoding="utf-8") if plan.exists() else None)
    seal_problems, digest = sealed(text, root / "pilot/predictions.md")
    found += seal_problems
    for p in found:
        print(p)
    if digest and not seal_problems and "predictions_sha256 is not a SHA-256" in found:
        print(f"write this line in pilot/prereg.md:  - predictions_sha256: {digest}")
    if found:
        print(f"{len(found)} thing(s) to fill before committing the pre-registration")
        return 1
    if git(root, "check-ignore", "pilot/predictions.md") != "pilot/predictions.md":
        print("pilot/predictions.md is not ignored by git: it must never be committed")
        return 1
    if git(root, "status", "--porcelain", "--", "pilot/prereg.md", "plan.md"):
        print("complete, but pilot/prereg.md or plan.md has uncommitted changes: commit them, then run this again")
        return 1
    commit = git(root, "log", "-1", "--format=%H %cI", "--", "pilot/prereg.md")
    print(f"complete and committed: cite commit {commit.split()[0]} ({commit.split()[1]}); "
          f"sealed predictions sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
