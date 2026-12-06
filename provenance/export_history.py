#!/usr/bin/env python3
"""Exports the commit log of the original repositories, with their times, into provenance/original_history/.

  python3 provenance/export_history.py

The repository that is handed in has a new history, so the times at which the predictions and the plan were sealed
and the arms frozen are not in its own log. This script writes, for the evaluator's repository and for each arm's
repository as they are on the machine where the project was run, one line per commit: hash, committer time, author
time, the tags and branches that point to it, and the first line of the message. No author name or address is written.

What these files are worth: they are local commit times, written by the machine's clock. They show the order the
project claims; they are not a third party's record. The record of a third party is GitHub's activity log of the
private repository to which the histories were pushed on 24/11/2026, two days before the scores were opened
(`report/error_analysis.md`, V20); `github_activity_private_repo.json`, in the same folder, is its export when present.
"""
import datetime
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "original_history"
ARMS = Path.home() / "acic-arms"
REPOS = {"acic-eval": HERE.parent} | {f"arm-{a}": ARMS / a for a in
                                        ["A1", "A2", "A3", "B-try1", "B", "C", "C-all", "probe"]}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


def main():
    OUT.mkdir(exist_ok=True)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    for name, repo in REPOS.items():
        head = git(repo, "rev-parse", "HEAD").strip()
        log = git(repo, "log", "--all", "--date-order", "--format=%H%x09%cI%x09%aI%x09%D%x09%s")
        lines = [l for l in log.splitlines() if l]
        text = (f"# {name}: {len(lines)} commits; exported {now}; HEAD {head}\n"
                "# commit\tcommitter time\tauthor time\ttags and branches\tfirst line of the message\n" + "\n".join(lines) + "\n")
        (OUT / f"{name}.tsv").write_text(text, encoding="utf-8")
        print(f"{name}: {len(lines)} commits, first {lines[-1].split(chr(9))[1]}, last {lines[0].split(chr(9))[1]}")


if __name__ == "__main__":
    main()
