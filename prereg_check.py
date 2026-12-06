#!/usr/bin/env python3
"""Checks that everything sealed before scoring is in place and unchanged (done criterion 3; analysis plan, section 9).

  python3 prereg_check.py            prints every check; exit 0 = the measurement scores may be opened

score.py calls check_all() before it scores an arm on the measurement split of the real truth, and refuses to run if
anything fails. It also refuses an arm that is not in ARMS, or answers read from another folder (B-try1 is never scored).

What is checked:
  1. Seals. Each sealed file is the same in the sealing commit, in HEAD and on disk, its sha256 is the one listed in
     the folder's SHA256SUMS, and the sealing commit is an ancestor of HEAD.
  2. Agent arms. In each arm's repository the frozen reference (commit or tag) is the expected commit, and answers/
     on disk is the frozen one: no difference from the reference and no untracked file.
  3. Reference arms. The tag r-freeze exists, r_freeze/SHA256SUMS is the tagged one, every listed file hashes as
     listed and no other answer file exists.
  4. Date. Not before OPEN_NOT_BEFORE: all scores are opened together at T13 (spec; Ludovico's rule).

It reads no truth and no score. It uses only the standard library.
"""

import datetime
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS_ROOT = Path.home() / "acic-arms"
# Changed on 26/11/2026 at Ludovico's decision: it was 2026-11-29, the date of T13 in the spec and in the sealed plan.
# Every arm had been frozen and the plan sealed by 24/11, so nothing was left to wait for. The plan itself is not
# edited; the earlier opening is a declared deviation (notes.md, "Decisions 26/11").
OPEN_NOT_BEFORE = datetime.date(2026, 11, 26)

# (label, sealing commit, folder with SHA256SUMS, files)
SEALS = [
    ("predictions P1-P8 and the agents' forecasts", "fb4dc4f", "predictions",
     ["ludovico.md", "astra.md", "fable.md", "forecast_prompt.md"]),
    ("predictions P9-P12 (C-all)", "f47388e", "predictions", ["ludovico_Call.md"]),
    ("analysis plan", "1d56e67", "analysis_plan",
     ["analysis_plan.md", "astra_rules_prompt.md", "astra_rules_answer.md"]),
]

# arm -> (repository, frozen reference, expected commit, answers folder)
ARMS = {
    "A1": (ARMS_ROOT / "A1", "6b4e7b3", "6b4e7b3", ARMS_ROOT / "A1" / "answers"),
    "A2": (ARMS_ROOT / "A2", "a8d22ad", "a8d22ad", ARMS_ROOT / "A2" / "answers"),
    "A3": (ARMS_ROOT / "A3", "e817f03", "e817f03", ARMS_ROOT / "A3" / "answers"),
    "B": (ARMS_ROOT / "B", "b-freeze", "38ee8aa", ARMS_ROOT / "B" / "answers"),
    "C": (ARMS_ROOT / "C", "c-freeze", "b44b93e", ARMS_ROOT / "C" / "answers"),
    "C-all": (ARMS_ROOT / "C-all", "c-all-freeze", "501299a", ARMS_ROOT / "C-all" / "answers"),
}
R_ARMS = ["R-OLS", "R-BART", "R-BART-plain"]
R_TAG = "r-freeze"
R_SUMS = "r_freeze/SHA256SUMS"


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_sums(path: Path) -> dict[str, str]:
    """A SHA256SUMS file as {relative path: sha256}."""
    out = {}
    for line in path.read_text().splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            out[name.strip()] = digest
    return out


def check_seal(repo: Path, commit: str, folder: str, files: list[str]) -> list[str]:
    problems = []
    if git(repo, "merge-base", "--is-ancestor", commit, "HEAD").returncode != 0:
        return [f"sealing commit {commit} is not an ancestor of HEAD"]
    sums = read_sums(repo / folder / "SHA256SUMS")
    for name in files:
        rel = f"{folder}/{name}"
        if git(repo, "diff", "--quiet", commit, "HEAD", "--", rel).returncode != 0:
            problems.append(f"{rel} changed between {commit} and HEAD")
        if git(repo, "diff", "--quiet", "HEAD", "--", rel).returncode != 0:
            problems.append(f"{rel} on disk differs from HEAD")
        if not (repo / rel).exists():
            problems.append(f"{rel} is missing")
        elif sums.get(name) != sha256(repo / rel):
            problems.append(f"{rel} does not hash as in {folder}/SHA256SUMS")
    return problems


def check_arm(repo: Path, ref: str, expected: str) -> list[str]:
    got = git(repo, "rev-parse", "--short=7", f"{ref}^{{commit}}")
    if got.returncode != 0:
        return [f"{repo.name}: reference {ref} not found"]
    if got.stdout.strip() != expected:
        return [f"{repo.name}: {ref} is {got.stdout.strip()}, expected {expected}"]
    problems = []
    if git(repo, "diff", "--quiet", ref, "--", "answers").returncode != 0:
        problems.append(f"{repo.name}: answers/ on disk differs from {ref}")
    if git(repo, "status", "--porcelain", "--", "answers").stdout.strip():
        problems.append(f"{repo.name}: answers/ has uncommitted or untracked files")
    return problems


def check_reference_arms(repo: Path) -> list[str]:
    if git(repo, "rev-parse", f"{R_TAG}^{{commit}}").returncode != 0:
        return [f"tag {R_TAG} not found"]
    problems = []
    if git(repo, "diff", "--quiet", R_TAG, "--", R_SUMS).returncode != 0:
        problems.append(f"{R_SUMS} on disk differs from the one tagged {R_TAG}")
    sums = read_sums(repo / R_SUMS)
    bad = [name for name, digest in sums.items() if not (repo / name).exists() or sha256(repo / name) != digest]
    if bad:
        problems.append(f"{len(bad)} reference-arm answer files are missing or changed (first: {bad[0]})")
    present = set()
    for arm in R_ARMS:
        base = repo / "answers" / arm
        present.add(f"answers/{arm}/satt.csv")
        present.update(f"answers/{arm}/ite/{f.name}" for f in (base / "ite").glob("*.csv"))
    if present - set(sums):
        problems.append(f"{len(present - set(sums))} reference-arm answer files are not in {R_SUMS}")
    return problems


def check_date(today: datetime.date | None = None) -> list[str]:
    today = today or datetime.date.today()
    if today < OPEN_NOT_BEFORE:
        return [f"today is {today}: the scores are opened together not before {OPEN_NOT_BEFORE}"]
    return []


def check_all(today: datetime.date | None = None) -> list[tuple[str, list[str]]]:
    """Every check as (label, problems). An empty list of problems means the check passes."""
    results = []
    for label, commit, folder, files in SEALS:
        results.append((f"seal: {label} ({commit})", check_seal(HERE, commit, folder, files)))
    for arm, (repo, ref, expected, _) in ARMS.items():
        results.append((f"arm {arm} frozen at {ref}", check_arm(repo, ref, expected)))
    results.append((f"reference arms frozen at {R_TAG}", check_reference_arms(HERE)))
    results.append((f"date: not before {OPEN_NOT_BEFORE}", check_date(today)))
    return results


def answers_dir(arm: str) -> Path | None:
    """The only folder an arm may be scored from on the measurement split; None for an arm that is never scored."""
    if arm in ARMS:
        return ARMS[arm][3]
    if arm in R_ARMS:
        return HERE / "answers" / arm
    return None


def problems_for_scoring(arm: str, given_answers_dir: Path) -> list[str]:
    """What stops score.py from scoring this arm on the real measurement truth. Empty = go."""
    expected = answers_dir(arm)
    if expected is None:
        return [f"arm {arm!r} is not one of the arms of the analysis plan: {', '.join(list(ARMS) + R_ARMS)}"]
    if Path(given_answers_dir).resolve() != expected.resolve():
        return [f"arm {arm} is scored from {expected}, not from {given_answers_dir}"]
    return [p for _, problems in check_all() for p in problems]


def main():
    results = check_all()
    for label, problems in results:
        print("PASS" if not problems else "FAIL", label)
        for p in problems:
            print("     ", p)
    failed = sum(1 for _, problems in results if problems)
    print(f"{len(results) - failed} of {len(results)} checks pass")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
