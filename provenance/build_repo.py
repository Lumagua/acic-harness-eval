#!/usr/bin/env python3
"""Builds the tree of the submission repository in a separate folder (spec amendment of 25/11, N13-N14; repo_structure.md).

  python3 provenance/build_repo.py --out ~/acic-harness-eval [--clean] [--allow-dirty]
  python3 provenance/build_repo.py --out ~/acic-harness-eval --stage commit --author-name NAME --author-email ADDRESS
  python3 provenance/build_repo.py --out ~/acic-harness-eval --stage zips --zips-dir DIR
  python3 provenance/build_repo.py --out ~/acic-harness-eval --stage clone-test

The stage `build` (the default) does, in this order:
  1. evaluator   the tracked files of acic-eval at HEAD, without EXCLUDE_EVAL (the paper, the Italian memory and spec);
                 with --allow-dirty, a trial: the files as they are on disk, uncommitted ones included;
  2. arms        each agent arm at its frozen reference (git archive), without data/derived; B-try1 also without
                 answers/; of the probe arm only logs/;
  3. references  the answers of R-BART, R-BART-plain and R-OLS, checked against the hashes of r-freeze;
  4. harness     the analyst's project template at its commit, the skills as the arms ran them, the two reference files;
  5. redaction   provenance/redact_transcripts.py on arms/*/logs and logs/probes, then provenance/scan_tree.py on all;
  6. checks      the git tree hash of answers/, src/ and results/ of every arm equals the one at its frozen reference;
  7. records     provenance/FREEZE.md, freeze_manifest.csv, r_answers.sha256, redaction_log.csv, build_report.json,
                 harness/README.md and harness/SHA256SUMS.
  8. agent data  provenance/agent_data_sha256.csv: the hashes of the 308 files the arms could read, which are not in the
                 repository (generate.R rebuilds them from seeds.json);
  9. scores      only if the scores were opened (scores/OPENED.json exists): scores/ and truth/datasets.csv are copied.
                 The per-unit truth (truth/units/) never enters. Before 29/11 this step does nothing and reads nothing.

The other stages work on a tree already built:
  commit      the new history (amendment, N13): one commit per part, with a no-reply address as author. It refuses a
              folder that already has commits, and an author address that is not a no-reply or example address.
  zips        the full zip (git archive of HEAD) and a reduced one without the individual-effect files (N16).
  clone-test  clones the folder and checks the clone: tree hashes against the manifest, reference answers, seals, scan.
Nothing is pushed by any stage. Exit 0 only if every check passes. Standard library and git only.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "provenance"))
import prereg_check  # noqa: E402  (the seals and the expected commits of the arms)
import redact_transcripts  # noqa: E402
import scan_tree  # noqa: E402

ARMS_ROOT = Path.home() / "acic-arms"
HARNESS_REPO = Path.home() / "my-analysis"
HARNESS_COMMIT = "b0cac67"
INSTRUCTOR_AS_COMMITTED = "Prof. " + "".join(chr(c) for c in (80, 97, 110, 100, 101, 121))  # not spelled in the submission
SKILLS_ROOT = Path.home() / ".claude" / "skills"
SKILLS = ["grill-me", "create-spec", "wf-build", "wf-audit", "check-data"]
REFERENCE_FILES = ["reference/wf-modes.md", "reference/ricevuta.py"]
# The files the skills read live from ~/.claude, as they were when the harness arms ran. The sha256 prefixes were
# recorded on 17/11 at 15:56, when the skills were copied into the arm (message of commit a8a7ae1 of B-try1).
AS_RUN = HERE / "provenance" / "harness_as_run"
AS_RUN_SHA12 = {"reference/wf-modes.md": "b451afe9b068", "reference/ricevuta.py": "4edf6b56c8e1",
                "skills/check-data/SKILL.md": "d2908be6a8e2"}
MARKER = ".built_by_build_repo"
# checks_ludovico/: a working folder (a guide and an empty worksheet); the inputs it held are in checks_spreadsheet/.
EXCLUDE_EVAL = ["paper", "PROJECT_MEMORY.md", "docs/specs", ".gitignore", "provenance/harness_as_run", "checks_ludovico",
                "prompts/reflection_codex.md", "prompts/reflection_codex_revision.md"]
TRANSLATED = {"logs/remedy-log.md": "logs/remedy-log.en.md"}  # public path -> its checked English translation
# (commit message, top-level paths); None = everything that no other part names. Committed in this order.
PARTS = [
    ("Evaluator: seed plan, data generator, scorer, analysis code, sealed predictions and plan, notes, logs", None),
    ("Arms: the agent arms at their frozen references and the reference arms' answers", ["arms"]),
    ("Harness: the analyst's project template, the skills as the arms ran them, their reference files", ["harness"]),
    ("Truth per dataset, scores and result tables", ["truth", "scores", "results"]),
    ("Documents: README, report, design spec", ["README.md", "report", "docs"]),
]
ITE = re.compile(r"^arms/[^/]+/answers/ite/")
ZIP_NOTE = """This zip is the repository without the individual-effect files (`arms/<arm>/answers/ite/`, one file per
dataset and arm), which make up about half of its size. Everything else is here, including every `satt.csv`.
The full repository, with those files, is at the link submitted with this zip; PEHE can be recomputed only from it.
"""
GITIGNORE = "\n".join([".venv/", "__pycache__/", ".pytest_cache/", ".DS_Store", "agent_data/", "truth/units/", ""])

# arm -> (frozen reference, expected commit, what to drop, what to keep (None = all), parts whose tree hash is checked,
#         tree hashes written in repo_structure.md on 24/11)
AGENT_ARMS = {
    "A1": ("6b4e7b3", "6b4e7b3", ["data/derived"], None, {"answers": "1a71ea4", "src": "087a80a", "results": "f279ef6"}),
    "A2": ("a8d22ad", "a8d22ad", ["data/derived"], None, {"answers": "3ab46b0", "src": "0832867", "results": "a9c5037"}),
    "A3": ("e817f03", "e817f03", ["data/derived"], None, {"answers": "167cdf2", "src": "b260ca7", "results": "95a8abb"}),
    "B": ("b-freeze", "38ee8aa", ["data/derived"], None, {"answers": "f556feb", "src": "7b7843c", "results": "aa67aa9"}),
    "C": ("c-freeze", "b44b93e", ["data/derived"], None, {"answers": "4a5c876", "src": "fcda31b", "results": "9d604d7"}),
    "C-all": ("c-all-freeze", "501299a", ["data/derived"], None,
              {"answers": "19a8fb9", "src": "b09489a", "results": "7aeb978"}),
    "B-try1": ("b-try1", "ecdaf57", ["data/derived", "answers"], None, {"src": None, "results": None}),
    "probe": ("00161fd", "00161fd", [], ["logs"], {}),
}
R_ARMS = ["R-BART", "R-BART-plain", "R-OLS"]
ITALIAN = re.compile(r"\b(che|della|sono|perché|questo|anche|viene|degli|nella|più|così|già)\b", re.I)
SF_DATALESS = 0x40000000


def run(*cmd, cwd=None, env=None, check=True) -> str:
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"command failed ({r.returncode}): {' '.join(str(c) for c in cmd)}\n{r.stderr.strip()}")
    return r.stdout.strip()


def git(repo: Path, *args, check=True) -> str:
    return run("git", "-C", repo, *args, check=check)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cloud_only_files(root: Path) -> int:
    """Files of root that iCloud has removed from the disk (notes.md, 24/11): reading them would stall the build."""
    n = 0
    for dirpath, dirnames, filenames in os.walk(root):
        for name in filenames:
            try:
                if os.lstat(os.path.join(dirpath, name)).st_flags & SF_DATALESS:
                    n += 1
            except (OSError, AttributeError):
                pass
    return n


def export(repo: Path, ref: str, dest: Path, drop=(), keep=None):
    """The tracked files of repo at ref, copied into dest; then the `drop` paths are removed."""
    dest.mkdir(parents=True, exist_ok=True)
    archive = subprocess.Popen(["git", "-C", str(repo), "archive", "--format=tar", ref, *(keep or [])],
                               stdout=subprocess.PIPE)
    untar = subprocess.run(["tar", "-x", "-C", str(dest)], stdin=archive.stdout)
    archive.stdout.close()
    if archive.wait() != 0 or untar.returncode != 0:
        sys.exit(f"export of {repo} at {ref} failed")
    for rel in drop:
        target = dest / rel
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()


def tree_hash(repo: Path, rel: str) -> str:
    """The git tree hash of the folder rel of repo as it is on disk, computed with a throwaway index."""
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
        opts = ["-c", "core.autocrlf=false", "-c", "core.fileMode=true"]
        run("git", "-C", repo, *opts, "add", "-f", "--", rel, env=env)
        return run("git", "-C", repo, *opts, "write-tree", f"--prefix={rel}/", env=env)


def prepare_out(out: Path, clean: bool):
    if out == HERE or HERE in out.parents or out in HERE.parents or out == Path.home():
        sys.exit(f"refusing to build in {out}")
    if out.exists() and any(out.iterdir()):
        if not (out / MARKER).exists():
            sys.exit(f"{out} is not empty and was not made by this script: nothing touched")
        if not clean:
            sys.exit(f"{out} holds an earlier build: pass --clean to replace it (its .git is kept)")
        for entry in out.iterdir():
            if entry.name == ".git":
                continue
            shutil.rmtree(entry) if entry.is_dir() and not entry.is_symlink() else entry.unlink()
    out.mkdir(parents=True, exist_ok=True)
    (out / MARKER).write_text("made by provenance/build_repo.py; this file is not committed\n")
    if not (out / ".git").exists():
        run("git", "-C", out, "init", "-q")


def worktree_snapshot(repo: Path) -> str:
    """A git tree of the files as they are on disk (tracked and untracked, minus the ignored), made with a throwaway
    index: no commit, and the real index is not touched. Used by trial builds only."""
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
        run("git", "-C", repo, "add", "-A", env=env)
        return run("git", "-C", repo, "write-tree", env=env)


def build_evaluator(out: Path, trial: bool = False) -> dict:
    export(HERE, worktree_snapshot(HERE) if trial else "HEAD", out, drop=EXCLUDE_EVAL)
    (out / ".gitignore").write_text(GITIGNORE + MARKER + "\n")
    translated = []
    for public, english in TRANSLATED.items():
        if (out / english).exists():
            (out / english).replace(out / public)
            translated.append(public)
    return {"commit": git(HERE, "rev-parse", "HEAD"), "date": git(HERE, "log", "-1", "--format=%cI"),
            "translated": translated}


def build_arms(out: Path) -> list[dict]:
    """Copies the arms. The tree hashes are checked later, after the redaction (which must not touch those parts)."""
    rows = []
    for arm, (ref, expected, drop, keep, parts) in AGENT_ARMS.items():
        repo = ARMS_ROOT / arm
        commit = git(repo, "rev-parse", f"{ref}^{{commit}}")
        if not commit.startswith(expected):
            sys.exit(f"{arm}: {ref} is {commit[:7]}, expected {expected}")
        export(repo, ref, out / "arms" / arm, drop=drop, keep=keep)
        rows.append({"arm": arm, "reference": ref, "commit": commit,
                     "commit_date": git(repo, "log", "-1", "--format=%cI", commit), "parts": parts, "repo": repo})
    return rows


def check_arms(out: Path, rows: list[dict]) -> list[dict]:
    manifest = []
    for row in rows:
        for part, noted in row["parts"].items():
            frozen = git(row["repo"], "rev-parse", f"{row['reference']}:{part}")
            built = tree_hash(out, f"arms/{row['arm']}/{part}")
            ok = built == frozen and (noted is None or frozen.startswith(noted))
            manifest.append({"arm": row["arm"], "reference": row["reference"], "commit": row["commit"],
                             "commit_date": row["commit_date"], "part": part, "tree_hash": frozen,
                             "check": "equal" if ok else f"DIFFERENT (built {built[:7]}, noted {noted})"})
        if not row["parts"]:
            manifest.append({"arm": row["arm"], "reference": row["reference"], "commit": row["commit"],
                             "commit_date": row["commit_date"], "part": "logs only", "tree_hash": "", "check": "not checked"})
    return manifest


def build_references(out: Path) -> dict:
    sums = prereg_check.read_sums(HERE / "r_freeze" / "SHA256SUMS")
    lines, bad = [], []
    for arm in R_ARMS:
        # the frozen answers are satt.csv and ite/ (r_freeze/verify.sh); rows/ holds the per-dataset pieces of satt.csv
        (out / "arms" / arm / "answers").mkdir(parents=True)
        shutil.copy2(HERE / "answers" / arm / "satt.csv", out / "arms" / arm / "answers" / "satt.csv")
        shutil.copytree(HERE / "answers" / arm / "ite", out / "arms" / arm / "answers" / "ite")
        for kind in ("run_log.csv", "session_info.txt"):
            shutil.copy2(HERE / "r_freeze" / f"{arm}_{kind}", out / "arms" / arm / kind)
    present = {p.relative_to(out / "arms").as_posix() for arm in R_ARMS
               for p in (out / "arms" / arm / "answers").rglob("*") if p.is_file()}
    for name, digest in sorted(sums.items()):
        arm, rest = name.removeprefix("answers/").split("/", 1)
        rel = f"{arm}/answers/{rest}"
        target = out / "arms" / rel
        if not target.exists() or sha256(target) != digest:
            bad.append(rel)
        present.discard(rel)
        lines.append(f"{digest}  arms/{rel}")
    (out / "provenance" / "r_answers.sha256").write_text("\n".join(lines) + "\n")
    tag = git(HERE, "rev-parse", "r-freeze^{commit}")
    return {"files": len(sums), "missing_or_changed": len(bad), "not_listed": len(present), "tag_commit": tag,
            "tag_date": git(HERE, "log", "-1", "--format=%cI", tag), "ok": not bad and not present}


def as_run_file(rel: str, kept_root: Path, live_root: Path, recorded: dict) -> tuple[Path, str, bool]:
    """Which copy of a live-read harness file goes into the tree: (path, where it comes from, equal to the Mac's now).

    The copy kept in the project is used when it exists, and only if its sha256 begins with the prefix recorded
    when the arms were set up; a kept copy with another hash stops the build."""
    kept, live = kept_root / rel, live_root / rel
    if not kept.exists():
        return live, "~/.claude/skills as it was when this folder was built (no copy from the time of the runs is kept)", True
    if not sha256(kept).startswith(recorded[rel]):
        sys.exit(f"{kept}: its sha256 does not begin with {recorded[rel]}, the prefix recorded when the arms were set up")
    return (kept, f"the file as it was on the Mac when the arms ran (sha256 prefix `{recorded[rel]}`, recorded on 17/11)",
            live.exists() and live.read_bytes() == kept.read_bytes())


def build_harness(out: Path) -> list[dict]:
    dest = out / "harness"
    export(HARNESS_REPO, HARNESS_COMMIT, dest / "my-analysis")
    template_readme = dest / "my-analysis" / "README.md"
    as_committed = template_readme.read_text()
    if as_committed.count(INSTRUCTOR_AS_COMMITTED) != 1:
        sys.exit(f"{template_readme}: the instructor's name was expected once")
    template_readme.write_text(as_committed.replace(INSTRUCTOR_AS_COMMITTED, "the course instructor"))
    rows = []
    for skill in SKILLS:
        live = SKILLS_ROOT / skill / "SKILL.md"
        copies = {}
        for arm in ("B", "C", "C-all"):
            r = subprocess.run(["git", "-C", str(ARMS_ROOT / arm), "show",
                                f"{AGENT_ARMS[arm][0]}:.claude/skills/{skill}/SKILL.md"], capture_output=True)
            if r.returncode == 0:
                copies[arm] = r.stdout
        target = dest / "skills" / skill / "SKILL.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if copies:
            first = next(iter(copies.values()))
            target.write_bytes(first)
            source = "the copy inside arm " + ", ".join(copies)
            same_in_arms = all(c == first for c in copies.values())
            live_same = live.exists() and live.read_bytes() == first
        else:
            shutil.copy2(live, target)
            prefix = AS_RUN_SHA12[f"skills/{skill}/SKILL.md"]
            source = ("~/.claude/skills (no arm holds a copy); its sha256 "
                      + ("begins with" if sha256(target).startswith(prefix) else "**does not begin with**")
                      + f" `{prefix}`, the prefix recorded on 17/11")
            same_in_arms, live_same = None, True
        rows.append({"file": f"skills/{skill}/SKILL.md", "source": source, "same_in_every_arm": same_in_arms,
                     "equal_to_the_file_on_the_mac_now": live_same, "sha256": sha256(target)})
    for rel in REFERENCE_FILES:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        chosen, source, live_same = as_run_file(rel, AS_RUN, SKILLS_ROOT, AS_RUN_SHA12)
        shutil.copy2(chosen, target)
        rows.append({"file": rel, "source": source, "same_in_every_arm": None,
                     "equal_to_the_file_on_the_mac_now": live_same, "sha256": sha256(target)})
    text = ["# Harness", "",
            f"`my-analysis/` is the analyst's project template at commit `{git(HARNESS_REPO, 'rev-parse', HARNESS_COMMIT)}`",
            "of its own repository. The skills are the copies the harness arms ran, taken from the arms at their freeze",
            "tags. One change was made to the template (5/12/2026, at Ludovico's request): in line 4 of",
            "`my-analysis/README.md` the name of the course's instructor is replaced by \"the course instructor\"; every",
            "other file is as committed.", "",
            "Three files were not copied into the arms: the skills read them live from the user's `~/.claude`",
            "(`reference/wf-modes.md`, `reference/ricevuta.py`, and the skill `check-data`). When the skills were copied",
            "into the first harness arm, on 17/11/2026 at 15:56, the first 12 hex digits of their sha256 were written in",
            "that commit's message (`a8a7ae1` of `B-try1`, in the original history). The copies here have those hashes:",
            "`wf-modes.md` is the version committed in `~/.claude` on 11/11, `check-data` has not changed since, and",
            "`ricevuta.py` had an uncommitted change on 17/11 and was recovered from the backup Claude Code took on",
            "23/11 at 11:33, just before the file was next edited. So the same bytes were on the Mac before the first",
            "harness run and after the last one (B, C and C-all ran from 17/11 to 22/11). Not shown: that no file was",
            "changed and changed back in between.", "",
            "`reference/ricevuta.py`, the receipt tool, has its documentation and its messages in Italian: it is here",
            "as the skills ran it, and the receipts in `logs/verifiche` carry its Italian field names.",
            "This file is written by `provenance/build_repo.py`.", "",
            "| File | Source | Same in every arm that holds it | Equal to the file on the Mac at build time | sha256 |",
            "|---|---|---|---|---|"]
    for r in rows:
        show = {True: "yes", False: "**no**", None: "—"}
        text.append(f"| `{r['file']}` | {r['source']} | {show[r['same_in_every_arm']]} | "
                    f"{show[r['equal_to_the_file_on_the_mac_now']]} | `{r['sha256']}` |")
    (dest / "README.md").write_text("\n".join(text) + "\n")
    sums = [f"{sha256(p)}  {p.relative_to(dest).as_posix()}" for p in sorted(dest.rglob("*"))
            if p.is_file() and p.name != "SHA256SUMS"]
    (dest / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    return rows


def build_agent_data(out: Path, here: Path = HERE) -> int:
    """Hashes of the agent data, as compressed files and as their content, so a regeneration can be checked."""
    import gzip
    rows = []
    for p in sorted((here / "agent_data").rglob("*.csv.gz")):
        with gzip.open(p, "rb") as f:
            content = hashlib.sha256(f.read()).hexdigest()
        rows.append({"file": p.relative_to(here).as_posix(), "sha256_gz": sha256(p), "sha256_csv": content})
    with open(out / "provenance" / "agent_data_sha256.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "sha256_gz", "sha256_csv"])
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def build_scores(out: Path, here: Path = HERE) -> dict | None:
    """Copies the scores and the per-dataset truth, only after the scores were opened. None = not opened yet."""
    if not (here / "scores" / "OPENED.json").exists():
        return None
    shutil.copytree(here / "scores", out / "scores")
    (out / "truth").mkdir(exist_ok=True)
    shutil.copy2(here / "truth" / "datasets.csv", out / "truth" / "datasets.csv")
    arms = sorted(p.name for p in (out / "scores").iterdir() if p.is_dir())
    return {"opened": json.loads((here / "scores" / "OPENED.json").read_text()).get("opened_at"), "arms": arms,
            "files": sum(1 for p in (out / "scores").rglob("*") if p.is_file())}


def seal_rows() -> list[dict]:
    rows = []
    for label, commit, folder, files in prereg_check.SEALS:
        sums = prereg_check.read_sums(HERE / folder / "SHA256SUMS")
        full = git(HERE, "rev-parse", f"{commit}^{{commit}}")
        for name in files:
            rows.append({"seal": label, "commit": full, "commit_date": git(HERE, "log", "-1", "--format=%cI", full),
                         "file": f"{folder}/{name}", "sha256": sums.get(name, "MISSING")})
    return rows


def write_freeze(out: Path, evaluator: dict, manifest: list[dict], refs: dict, redaction: dict,
                 n_agent_data: int = 0, scores: dict | None = None):
    prov = out / "provenance"
    with open(prov / "freeze_manifest.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["arm", "reference", "commit", "commit_date", "part", "tree_hash", "check"])
        w.writeheader()
        w.writerows(manifest)
    t = ["# What was frozen, and how to check it", "",
         "Written by `provenance/build_repo.py` when this repository was built. This repository has a new history: the",
         "commits named below are those of the original local repositories, which are kept in a private repository",
         "(`acic-harness-eval-history`) and can be shown on request.", "",
         "## Agent arms", "",
         "Each arm is the copy of its own repository at the frozen reference, without `data/derived` (intermediate",
         "files). Git hashes a folder by its content only, so the tree hash of a folder here must equal the tree hash",
         "of the same folder at the frozen reference. To recompute one after cloning:",
         "`git rev-parse HEAD:arms/B/answers`.", "",
         "| Arm | Frozen at | Commit | Commit date | Part | Tree hash | Check at build |", "|---|---|---|---|---|---|---|"]
    for m in manifest:
        t.append(f"| {m['arm']} | `{m['reference']}` | `{m['commit'][:12]}` | {m['commit_date']} | {m['part']} | "
                 f"`{m['tree_hash']}` | {m['check']} |")
    t += ["", "`B-try1` is the archived first attempt of B: it is here without its answers and is never scored. Of the",
          "`probe` arm only the logs of the isolation probes are here.", "",
          "## Reference arms", "",
          f"R-BART, R-BART-plain and R-OLS were frozen with the tag `r-freeze` (commit `{refs['tag_commit'][:12]}`,",
          f"{refs['tag_date']}) before any score existed. `provenance/r_answers.sha256` lists the sha256 of their",
          f"{refs['files']} answer files, the same values as `r_freeze/SHA256SUMS` with the paths of this repository.",
          "To check: `shasum -a 256 -c provenance/r_answers.sha256`. At build: "
          + ("all equal, no other answer file." if refs["ok"] else
             f"**{refs['missing_or_changed']} missing or changed, {refs['not_listed']} not listed.**"), "",
          "## Seals", "",
          "The predictions and the analysis plan were committed before any score existed. Their seals are sha256 of",
          "the content, listed in the `SHA256SUMS` file of each folder, so they can be checked here:",
          "`shasum -a 256 -c SHA256SUMS` inside `predictions/` and inside `analysis_plan/`.", "",
          "| Seal | Original commit | Commit date | File | sha256 |", "|---|---|---|---|---|"]
    for s in seal_rows():
        t.append(f"| {s['seal']} | `{s['commit'][:12]}` | {s['commit_date']} | `{s['file']}` | `{s['sha256']}` |")
    t += ["", "## Agent data, truth and scores", "",
          f"The {n_agent_data} data files the arms could read (`agent_data/`) are not in this repository:",
          "`generate.R` rebuilds them from `seeds.json`, under R 4.2.3 with `aciccomp2016` 0.1.0 (with R 4.4.0 the same",
          "seeds give different data). `provenance/agent_data_sha256.csv` lists, for each, the sha256",
          "of the compressed file and of its content (`gzip -dc <file> | shasum -a 256`), to check a regeneration.",
          "The per-unit truth (`truth/units/`) is not here either and is rebuilt by the same run;",
          "`provenance/truth_units_sha256.csv` lists its hashes, and `provenance/check_regeneration.py` compares a",
          "regeneration with both lists.",
          (f"The scores were opened on {scores['opened']} (`scores/OPENED.json`). `scores/` holds the per-dataset "
           f"table and the summary of {len(scores['arms'])} arms; `truth/datasets.csv` is the truth per dataset."
           if scores else "This build was made before the scores were opened: it holds no truth and no score.")]
    t += ["", "## The evaluator", "",
          f"The files outside `arms/` and `harness/` are those of the evaluator's repository at commit",
          f"`{evaluator['commit'][:12]}` ({evaluator['date']}), without the paper's PDF, the Italian working memory,",
          "the Italian original of the design spec (its English translation is in `docs/design/`) and the two prompt files",
          "`prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md` (their full text is in the two records",
          "of 30/11 under `logs/control_checks/`; they stay in the evaluator's working repository)."
          + (" These files are English translations of Italian working files: "
             + ", ".join(f"`{p}`" for p in evaluator["translated"]) + "." if evaluator["translated"] else ""), "",
          "## Transcripts", "",
          "The logs under `arms/*/logs` and `logs/probes` were redacted by `provenance/redact_transcripts.py`: "
          f"{redaction['emails']} e-mail address occurrences, {redaction['account_ids']} account id occurrences and "
          f"{redaction['organization_ids']} organisation id occurrences replaced in {redaction['files_changed']} files",
          "(`provenance/redaction_log.csv` has the count per file). Nothing else in a transcript was changed. A",
          "redacted transcript no longer hashes to its tag; answers, code and results still do, as the table shows.", "",
          "## What this does not prove", "",
          "The commit dates above are local dates of the original repositories. A date kept by a third party exists",
          "for the state of 24/11/2026: GitHub's activity record of the private repository lists the creation of its",
          "branches on that day, with the frozen commits (`provenance/original_history/github_activity_private_repo.json`",
          "is its export; the commit logs of the original repositories, with their local times, are next to it).",
          "The report claims no more than that these commits existed on 24/11, two days before the scores were opened",
          "on 26/11."]
    (prov / "FREEZE.md").write_text("\n".join(t) + "\n")


def report(out: Path) -> dict:
    files = [p for p in out.rglob("*") if p.is_file() and ".git" not in p.relative_to(out).parts]
    sizes = sorted(((p.stat().st_size, p.relative_to(out).as_posix()) for p in files), reverse=True)
    italian = []
    for p in files:
        if p.suffix in (".md", ".txt", ".py", ".R", ".sh") and p.stat().st_size < 400_000:
            text = p.read_text(errors="ignore")
            n, words = len(ITALIAN.findall(text)), max(1, len(text.split()))
            if n >= 15 and n / words > 0.02:
                italian.append(p.relative_to(out).as_posix())
    return {"files": len(files), "total_mb": round(sum(s for s, _ in sizes) / 1e6, 1),
            "largest": [{"mb": round(s / 1e6, 2), "file": f} for s, f in sizes[:5]],
            "over_50_mb": [f for s, f in sizes if s > 50e6], "reads_as_italian": sorted(italian)}


def tracked(out: Path) -> list[str]:
    return [f for f in git(out, "ls-files", "-z").split("\0") if f]


def commit_parts(out: Path, name: str, email: str) -> list[str]:
    """The new history: one commit per part of PARTS. Returns the commit subjects. Nothing is pushed."""
    if not scan_tree.KEEP_EMAIL.match(email or ""):
        sys.exit("the author address must be a no-reply or example address (GitHub: <id>+<user>@users.noreply.github.com)")
    if not (out / MARKER).exists():
        sys.exit(f"{out} was not made by this script")
    if subprocess.run(["git", "-C", str(out), "rev-parse", "--verify", "-q", "HEAD"], capture_output=True).returncode == 0:
        sys.exit(f"{out} already has commits: a new history starts from a folder without them (remove its .git yourself)")
    ident = ["-c", f"user.name={name}", "-c", f"user.email={email}", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]
    named = [p for _, paths in PARTS if paths for p in paths]
    done = []
    for subject, paths in PARTS:
        if paths is None:
            spec = ["."] + [f":(exclude){p}" for p in named if (out / p).exists()]
        else:
            spec = [p for p in paths if (out / p).exists()]
        if not spec:
            continue
        # -f only for the named parts: an arm's own .gitignore must not hide a file its repository tracked.
        # The evaluator part goes without it, so the root .gitignore keeps the marker file out.
        run("git", "-C", out, *ident, "add", *(["-f"] if paths else []), "-A", "--", *spec)
        if subprocess.run(["git", "-C", str(out), "diff", "--cached", "--quiet"]).returncode == 0:
            continue
        run("git", "-C", out, *ident, "commit", "-q", "-m", subject)
        done.append(subject)
    left = git(out, "status", "--porcelain")
    on_disk = sum(1 for q in out.rglob("*") if q.is_file() and ".git" not in q.relative_to(out).parts) - 1  # the marker
    if left or len(tracked(out)) != on_disk:
        sys.exit(f"after the commits {len(tracked(out))} files are tracked and {on_disk} are on disk; status: {left[:200]!r}")
    return done


def make_zips(out: Path, dest: Path) -> dict:
    """The full zip of HEAD and a reduced one without the individual-effect files. Returns their sizes in MB."""
    import zipfile
    dest.mkdir(parents=True, exist_ok=True)
    full, reduced = dest / "acic-harness-eval.zip", dest / "acic-harness-eval-without-individual-effects.zip"
    run("git", "-C", out, "archive", "--format=zip", "--prefix=acic-harness-eval/", "-o", full, "HEAD")
    files = tracked(out)
    kept = [f for f in files if not ITE.match(f)]
    with zipfile.ZipFile(reduced, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("acic-harness-eval/ZIP_NOTE.md", ZIP_NOTE)
        for f in kept:
            z.write(out / f, f"acic-harness-eval/{f}")
    return {"full_mb": round(full.stat().st_size / 1e6, 1), "reduced_mb": round(reduced.stat().st_size / 1e6, 1),
            "files_full": len(files), "files_reduced": len(kept), "full": str(full), "reduced": str(reduced)}


def headline_checks(clone: Path) -> list[tuple[str, bool, str]]:
    """In a clone with scores: the confirmatory comparison recomputed there equals the stored one within 1e-9, and
    Ludovico's own recomputation, if it is in the repository, exits with 0. Without scores: one line saying so."""
    stored = clone / "scores" / "compare_B_vs_A1+A2+A3.json"
    if not stored.exists():
        return [("headline number reproduced in the clone", True, "NOT RUN: this build holds no scores")]
    before = json.loads(stored.read_text())["mean_diff_sq_error"]
    r = subprocess.run([sys.executable, "score.py", "compare", "B", "A1", "A2", "A3", "--out", "scores"], cwd=clone,
                       capture_output=True, text=True)
    after = json.loads(r.stdout)["mean_diff_sq_error"] if r.returncode == 0 else None
    ok = after is not None and abs(after - before) <= 1e-9
    results = [("headline number reproduced in the clone", ok,
                f"stored {before!r}, recomputed {after!r}" if after is not None else r.stderr.strip()[-200:])]
    if (clone / "recompute_headline.py").exists():
        r = subprocess.run([sys.executable, "recompute_headline.py"], cwd=clone, capture_output=True, text=True)
        results.append(("recompute_headline.py agrees in the clone", r.returncode == 0,
                        (r.stdout + r.stderr).strip()[-200:]))
    else:
        results.append(("recompute_headline.py agrees in the clone", True, "NOT RUN: the script is not in the repository"))
    if (clone / "recompute_from_answers.py").exists():  # from the answers and the truth, pairing included (V47)
        r = subprocess.run([sys.executable, "recompute_from_answers.py"], cwd=clone, capture_output=True, text=True)
        results.append(("recompute_from_answers.py agrees in the clone", r.returncode == 0,
                        (r.stdout + r.stderr).strip()[-200:]))
    return results


def clone_test(out: Path) -> list[tuple[str, bool, str]]:
    """Clones the built repository and checks the clone the way a reader could. Returns (check, passed, detail)."""
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "clone"
        run("git", "clone", "-q", out, clone)
        with open(clone / "provenance" / "freeze_manifest.csv") as f:
            rows = [r for r in csv.DictReader(f) if r["tree_hash"]]
        bad = [f"{r['arm']}/{r['part']}" for r in rows
               if git(clone, "rev-parse", f"HEAD:arms/{r['arm']}/{r['part']}", check=False) != r["tree_hash"]]
        results.append(("tree hashes of the arms equal the manifest", not bad, f"{len(rows)} checked, different: {bad}"))
        for label, cwd, sums in [("reference answers hash as listed", clone, "provenance/r_answers.sha256"),
                                 ("predictions hash as sealed", clone / "predictions", "SHA256SUMS"),
                                 ("analysis plan hashes as sealed", clone / "analysis_plan", "SHA256SUMS"),
                                 ("harness files hash as listed", clone / "harness", "SHA256SUMS")]:
            r = subprocess.run(["shasum", "-a", "256", "-c", "--quiet", sums], cwd=cwd, capture_output=True, text=True)
            results.append((label, r.returncode == 0, (r.stdout + r.stderr).strip()[:200]))
        problems, _ = scan_tree.scan(clone)
        results.append(("scan of the clone finds nothing", not problems, f"{len(problems)} file(s)"))
        absent = [p for p in ("paper", "PROJECT_MEMORY.md", "docs/specs", "checks_ludovico", "agent_data", "truth/units", MARKER,
                              "arms/B-try1/answers", "prompts/reflection_codex.md", "prompts/reflection_codex_revision.md") if (clone / p).exists()]
        results.append(("nothing that must stay out is in the clone", not absent, f"present: {absent}"))
        results += headline_checks(clone)
        addresses = set(git(clone, "log", "--format=%ae%n%ce").split())
        personal = [a for a in addresses if not scan_tree.KEEP_EMAIL.match(a)]
        results.append(("every commit address is a no-reply or example address", not personal,
                        f"{len(addresses)} distinct, {len(personal)} personal"))
    return results


def stage_build(out: Path, args) -> bool:
    dirty = git(HERE, "status", "--porcelain")
    if dirty and not args.allow_dirty:
        sys.exit("acic-eval has uncommitted files: commit them first, or pass --allow-dirty for a trial build")
    n = cloud_only_files(HERE)
    if n:
        sys.exit(f"{n} files of acic-eval are cloud-only: download them first (notes.md, 24/11)")

    prepare_out(out, args.clean)
    (out / "provenance").mkdir(exist_ok=True)
    evaluator = build_evaluator(out, trial=bool(dirty))
    rows = build_arms(out)
    refs = build_references(out)
    harness = build_harness(out)
    folders = [d for d in [out / "logs" / "probes", *(out / "arms" / a / "logs" for a in AGENT_ARMS)] if d.is_dir()]
    redaction = redact_transcripts.redact(folders, out / "provenance" / "redaction_log.csv", base=out)
    manifest = check_arms(out, rows)
    n_agent_data = build_agent_data(out)
    scores = build_scores(out)
    write_freeze(out, evaluator, manifest, refs, redaction, n_agent_data, scores)
    problems, skipped = scan_tree.scan(out)
    summary = report(out)
    summary.update({"evaluator_commit": evaluator["commit"], "trial_build_with_uncommitted_files": bool(dirty),
                    "translated_files": evaluator["translated"], "agent_data_files_hashed": n_agent_data,
                    "scores": scores,
                    "redaction": redaction, "scan_files_with_findings": len(problems), "scan_non_text_skipped": skipped,
                    "reference_arms": refs, "harness": harness,
                    "tree_hash_checks": {"equal": sum(m["check"] == "equal" for m in manifest),
                                         "different": sum(m["check"].startswith("DIFFERENT") for m in manifest)}})
    (out / "provenance" / "build_report.json").write_text(json.dumps(summary, indent=1) + "\n")

    for m in manifest:
        print(f"{'FAIL' if m['check'].startswith('DIFFERENT') else 'PASS'} tree {m['arm']}/{m['part']}: {m['check']}")
    print(f"{'PASS' if refs['ok'] else 'FAIL'} reference arms: {refs['files']} files, "
          f"{refs['missing_or_changed']} missing or changed, {refs['not_listed']} not listed")
    print(f"redaction: {redaction}")
    for rel, found in problems.items():
        print("FOUND", rel, found)
    print(f"{'PASS' if not problems else 'FAIL'} scan: {len(problems)} file(s) with something to remove")
    print(f"{'PASS' if not summary['over_50_mb'] else 'FAIL'} size: {summary['files']} files, {summary['total_mb']} MB, "
          f"largest {summary['largest'][0]}")
    print(f"translated files put in place: {evaluator['translated']}")
    print(f"agent data files hashed: {n_agent_data}; scores: {scores or 'not opened yet, nothing copied'}")
    print(f"files that read as Italian: {summary['reads_as_italian']}")
    failed = bool(summary["tree_hash_checks"]["different"] or not refs["ok"] or problems or summary["over_50_mb"])
    print("BUILD OK" if not failed else "BUILD FAILED", "at", out)
    return not failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stage", nargs="+", default=["build"], choices=["build", "commit", "zips", "clone-test"])
    ap.add_argument("--clean", action="store_true", help="build: replace an earlier build made by this script")
    ap.add_argument("--allow-dirty", action="store_true", help="build: trial only, acic-eval may have uncommitted files")
    ap.add_argument("--author-name", help="commit: the author's name")
    ap.add_argument("--author-email", help="commit: a no-reply address")
    ap.add_argument("--zips-dir", help="zips: where to write the two zips (outside the repository)")
    args = ap.parse_args()
    out = Path(args.out).expanduser().resolve()
    ok = True
    if "build" in args.stage:
        ok = stage_build(out, args) and ok
    if "commit" in args.stage and ok:
        if not args.author_name or not args.author_email:
            sys.exit("commit needs --author-name and --author-email")
        for subject in commit_parts(out, args.author_name, args.author_email):
            print("COMMIT", subject)
    if "zips" in args.stage and ok:
        if not args.zips_dir:
            sys.exit("zips needs --zips-dir")
        dest = Path(args.zips_dir).expanduser().resolve()
        if dest == out or out in dest.parents:
            sys.exit("the zips go outside the repository")
        print("ZIPS", make_zips(out, dest))
    if "clone-test" in args.stage and ok:
        for label, passed, detail in clone_test(out):
            status = "SKIP" if passed and detail.startswith("NOT RUN") else "PASS" if passed else "FAIL"
            print(status, "clone:", label, "-", detail)
            ok = ok and passed
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
