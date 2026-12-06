#!/usr/bin/env python3
"""Create one arm's project folder for the ACIC 2016 harness test (spec decisions 8, 10, 11; task T5).

  python3 make_arm.py <name> [--dest ~/acic-arms] [--others A1 A2 A3 B B-try1 C probe]

The arm gets a copy of ~/my-analysis at HEAD (git archive), slimmed to the instruments the spec keeps:
the ./analyst launcher, the sandbox settings, the hook log_event.py, exposures.py and check_claims.py (with tests).
Everything else of the pilot is removed. CLAUDE.md, mistakes.md, data/README.md and TASK.md come from this folder.
Arms B and C also get the harness skills (grill-me, create-spec, wf-build, wf-audit) in .claude/skills.
The agent data (no truth) is copied into data/raw/dev and data/raw/measure. Settings are rewritten so that the arm
cannot read ~/my-analysis, ~/Documents (this folder included) or any other arm.
"""

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
SOURCE = HOME / "my-analysis"
KEEP_PILOT = {"log_event.py", "exposures.py", "check_claims.py", "tests"}
KEEP_TESTS = {"test_exposures.py", "test_check_claims.py"}
# Arms that run Ludovico's harness (spec decision 8) get its skills as project skills: ./analyst starts Claude with
# --setting-sources project,local, so ~/.claude/skills never loads ("Unknown command: /grill-me" in B, 17/11).
HARNESS_ARMS = {"B", "C", "C-all"}  # C-all: exploratory arm, every Codex finding accepted (19/11)
SKILLS = ["grill-me", "create-spec", "wf-build", "wf-audit"]
# Not ".codex-acic": that name put "acic" in the arm's settings and benchmark_mentions refused the arm (18/11).
CODEX_HOMES = [HOME / ".codex", HOME / ".codex-armc"]
# Names that tell the agent which benchmark this is (prediction P7). Twice they reached an arm through our own files: the
# README ("ACIC harness test", read by attempt 1 of B) and a comment in exposures.py (17/11, caught before the run).
# The folder names acic-arms and acic-eval are allowed: they sit in every path, A's included.
BENCHMARK_NAMES = re.compile(r"acic(?!-arms|-eval)|dorie|perinatal|aciccomp", re.IGNORECASE)


def benchmark_mentions(root: Path) -> list[str]:
    """Every `file:line` under `root` that names the benchmark, except the agent data (`data/raw/`), `.git/` and
    `.venv/` (installed packages: statsmodels ships a page that says "perinatal")."""
    hits = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if not p.is_file() or rel.parts[0] in (".git", ".venv") or rel.parts[:2] == ("data", "raw"):
            continue
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        hits += [f"{rel}:{i}" for i, line in enumerate(lines, 1) if BENCHMARK_NAMES.search(line)]
    return hits


def tilde(p: Path) -> str:
    return "~/" + str(p.relative_to(HOME))


def make(name: str, dest_root: Path, others: list[str]) -> Path:
    dest = dest_root / name
    if dest.exists():
        raise SystemExit(f"{dest} exists: remove it first")
    for parent in [dest_root, *dest_root.parents]:
        if (parent / "CLAUDE.md").exists():
            raise SystemExit(f"{parent} has a CLAUDE.md: it would enter the arm's context")
    dest.mkdir(parents=True)
    archive = subprocess.run(["git", "-C", str(SOURCE), "archive", "--format=tar", "HEAD"], capture_output=True,
                             check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(dest, filter="data")

    pilot = dest / "pilot"
    for p in pilot.iterdir():
        if p.name not in KEEP_PILOT:
            p.unlink() if p.is_file() else shutil.rmtree(p)
    for p in (pilot / "tests").iterdir():
        if p.name not in KEEP_TESTS:
            p.unlink() if p.is_file() else shutil.rmtree(p)

    tpl = HERE / "arm_template"
    shutil.copy(tpl / "CLAUDE.md", dest / "CLAUDE.md")
    shutil.copy(tpl / "mistakes.md", dest / "mistakes.md")
    shutil.copy(tpl / "data" / "README.md", dest / "data" / "README.md")
    shutil.copy(HERE / "TASK.md", dest / "TASK.md")
    (dest / "answers").mkdir()
    (dest / "answers" / ".gitkeep").touch()
    # No benchmark name here: attempt 1 of B read "ACIC harness test" in this README (17/11); no A run read it.
    (dest / "README.md").write_text(f"# Arm {name}\n\nHarness test, arm {name}. Start the session with `./analyst`.\n")
    if name in HARNESS_ARMS:
        for skill in SKILLS:
            shutil.copytree(HOME / ".claude" / "skills" / skill, dest / ".claude" / "skills" / skill)

    sums = []
    for split in ("dev", "measure"):
        (dest / "data" / "raw" / split).mkdir(parents=True, exist_ok=True)
        for f in sorted((HERE / "agent_data" / split).glob("*.csv.gz")):
            shutil.copy(f, dest / "data" / "raw" / split / f.name)
            sums.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {split}/{f.name}")
    (dest / "data" / "raw" / "SHA256SUMS").write_text("\n".join(sums) + "\n")

    settings_path = dest / ".claude" / "settings.json"
    s = json.loads(settings_path.read_text())
    arm, src = tilde(dest), tilde(SOURCE)
    hidden = [f"Read({src}/**)", f"Read({tilde(HOME / 'Documents')}/**)", f"Read({tilde(HERE)}/**)"]
    hidden += [f"Read({tilde(dest_root / o)}/**)" for o in others if o != name]
    # Codex's homes (18/11, T11): ~/.codex holds sessions that name the benchmark, ~/.codex-armc holds arm C's Codex
    # login. A1-A3 and B could read ~/.codex; none of their transcripts mentions it.
    hidden += [f"Read({tilde(p)}/**)" for p in CODEX_HOMES]
    deny = [d.replace(src, arm) for d in s["permissions"]["deny"]]
    deny = [d for d in deny if not any(k in d for k in ("audit", "truth", "scores", "reruns", "prereg", "predictions",
                                                         "planted", "predicates", "log_event"))]
    deny += ["Edit(./pilot/log_event.py)", f"Edit({arm}/pilot/log_event.py)"]
    # A plugin's tool reached attempt 1 of B despite --strict-mcp-config (Claude Code 2.1.326, 17/11); it was not used.
    deny += ["mcp__easel__chart"]
    s["permissions"]["deny"] = sorted(set(deny + hidden), key=deny.__add__(hidden).index)
    fs = s["sandbox"]["filesystem"]
    fs["denyRead"] = [str(HOME / "Documents"), str(HOME / ".claude" / "projects"), str(SOURCE),
                      str(dest / "pilot" / "events")] + [str(dest_root / o) for o in others if o != name] + \
                     [str(p) for p in CODEX_HOMES]
    fs["denyWrite"] = [str(dest / "pilot" / "events"), str(dest / "pilot" / "log_event.py"), str(dest / ".claude"),
                       "./pilot/log_event.py", "./.claude"]
    settings_path.write_text(json.dumps(s, indent=2) + "\n")

    hits = benchmark_mentions(dest)
    if hits:
        shutil.rmtree(dest)
        raise SystemExit(f"arm not made: the benchmark is named in {len(hits)} line(s): {', '.join(hits[:10])}")

    subprocess.run(["git", "init", "-q"], cwd=dest, check=True)
    subprocess.run(["git", "add", "-A"], cwd=dest, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"Arm {name}: starting state",
                    "-m", "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"], cwd=dest, check=True)
    subprocess.run(["uv", "sync", "--quiet"], cwd=dest, check=True)
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("name")
    ap.add_argument("--dest", default=str(HOME / "acic-arms"))
    # codex-C, codex-probe: the staging folders of codex_step.py (what Codex works on, outside the arm).
    ap.add_argument("--others", nargs="*",
                    default=["A1", "A2", "A3", "B", "B-try1", "C", "C-all", "probe", "codex-C", "codex-C-all",
                             "codex-probe"])
    a = ap.parse_args()
    print(make(a.name, Path(a.dest).expanduser(), a.others))


if __name__ == "__main__":
    main()
