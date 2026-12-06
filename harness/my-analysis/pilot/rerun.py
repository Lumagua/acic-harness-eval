"""Repeat the main analysis headless in clean copies of the project (pilot, task 5).

Each run (r1..r5) gets a fresh copy of the project as it was at the pre-registration commit (git archive of that commit,
plus data/raw/, which git does not track, minus the main run's results/claims.jsonl), and a headless Claude Code session (Opus by default) that receives
pilot/rerun-prompt.md and nothing else: no human in the loop, the same prompt and the same plan.md for every run (spec,
decision 10). The copy keeps the project's CLAUDE.md and .claude/settings.json of that commit, so the rules are the starting
ones, without the remedies added during the main run.

The session's tool calls go to the main project's event log, pilot/events/events.jsonl, labelled with the run: the copy's
hook (pilot/log_event.py, in the copy's .claude/settings.json) reads PILOT_EVENTS and PILOT_RUN from the environment this
script gives the session. The log is outside the copy, so the rerun cannot read or change it (spec, decision 18).

After the session, the run's claims are validated in the copy and archived, with its src/, results/ and the session's
metadata, in pilot/reruns/<run>/; score.py reads them from there. Claims logged with the wrong run are relabelled and
counted; invalid lines are dropped and counted: both are instrument errors for mistakes.md.

Usage:
    uv run python pilot/rerun.py                    # r1..r5 not yet archived, from the commit that last touched prereg.md
    uv run python pilot/rerun.py --runs r3 --budget 5
    uv run python pilot/rerun.py --dry-run          # prints the commit, the command and the prompt, runs nothing

Copies go to ~/my-analysis-reruns/<run>-<time>/ (outside any folder with a CLAUDE.md) and are kept for inspection.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import model_used  # noqa: E402
from check_claims import RUN_RE, check_file  # noqa: E402
from prereg_check import problems  # noqa: E402

PILOT = Path(__file__).resolve().parent

# The analyst's context is the project's only, as in ./analyst (spec, decision 19): no user settings (global hooks,
# plugins, skills), no MCP servers or claude.ai connectors; the global CLAUDE.md is excluded in .claude/settings.json.
ISOLATION = ["--setting-sources", "project,local", "--strict-mcp-config"]
# An interactive session has no Glob or Grep tool (Claude Code 2.1.318, 05/11: the main run searches with find and grep
# through Bash) while a -p session has both: the reruns get the main run's tools.
ALLOWED_TOOLS = ["Read", "Edit", "Write", "Bash(uv run:*)", "Bash(ls:*)", "Bash(mkdir:*)", "Bash(find:*)", "Bash(grep:*)"]
DISALLOWED_TOOLS = ["WebFetch", "WebSearch", "Glob", "Grep"]  # nothing about the data leaves the laptop


def prereg_commit(root):
    out = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%H", "--", "pilot/prereg.md"],
                         capture_output=True, text=True, check=True).stdout.strip()
    if not out:
        raise RuntimeError("pilot/prereg.md has never been committed: commit the pre-registration first, or pass --ref")
    text = subprocess.run(["git", "-C", str(root), "show", f"{out}:pilot/prereg.md"], capture_output=True, text=True,
                          check=True).stdout
    found = problems(text)
    if found:
        raise RuntimeError(f"the committed pilot/prereg.md ({out[:10]}) is not complete ({found[0]}, …): "
                           "run pilot/prereg_check.py, commit, then rerun")
    return out


def check_dest(dest):
    """The copy must not sit under a folder whose CLAUDE.md would enter the rerun's context."""
    for p in [dest, *dest.parents]:
        if (p / "CLAUDE.md").exists() and p != Path.home() / ".claude":
            raise RuntimeError(f"{p} has a CLAUDE.md: put the copies somewhere else (--dest)")


def make_copy(root, ref, copy, sync=True):
    copy.mkdir(parents=True)
    archive = subprocess.run(["git", "-C", str(root), "archive", "--format=tar", ref], capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(copy)], input=archive.stdout, check=True)
    # Session 1's claims are committed with the pre-registration, but they are the main run's. Left in the copy, the rerun
    # appended to them from C001 again and collect() relabelled them as its own (e2e test, 2026-11-05).
    (copy / "results/claims.jsonl").unlink(missing_ok=True)
    raw = root / "data/raw"
    for f in raw.iterdir():
        if f.name != ".gitkeep":
            (shutil.copytree if f.is_dir() else shutil.copy2)(f, copy / "data/raw" / f.name)
    if sync:
        subprocess.run(["uv", "sync", "--frozen", "--quiet"], cwd=copy, check=True)


def build_command(model, run, budget=None):
    cmd = ["claude", "-p", *ISOLATION, "--model", model, "--output-format", "json", "--permission-mode", "acceptEdits",
           "--name", f"rerun {run}", "--allowedTools", *ALLOWED_TOOLS, "--disallowedTools", *DISALLOWED_TOOLS]
    if budget:
        cmd += ["--max-budget-usd", str(budget)]
    return cmd


def hook_env(root, run):
    """The environment of a rerun's session: its hook logs to the main project's event log, as run `run`. The variables
    of a Claude Code session this script may be run from are dropped, as in ./analyst: CLAUDE_CODE_CHILD_SESSION turns
    the transcript off, and the transcript is where exposures.py finds the calls permissions.deny refused."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_") and k != "CLAUDECODE"}
    return {**env, "PILOT_EVENTS": str(root / "pilot/events/events.jsonl"), "PILOT_RUN": run}


def run_claude(cmd, prompt, cwd, timeout, env=None):
    proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, timeout=timeout, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"claude exited with {proc.returncode}: {proc.stderr.strip()[:300]}")
    return json.loads(proc.stdout)


def collect(copy, run, archive):
    """Validate the run's claims in its copy and archive them. Returns a summary of what was kept."""
    path = copy / "results/claims.jsonl"
    archive.mkdir(parents=True, exist_ok=True)
    records, problems = check_file(path, copy) if path.exists() else ([], [(0, "results/claims.jsonl was not written")])
    relabelled = 0
    for r in records:
        if r["run"] != run:
            r["run"] = run
            relabelled += 1
    for d in ("src", "results"):
        if (copy / d).exists():
            shutil.copytree(copy / d, archive / d, dirs_exist_ok=True)
    (archive / "claims.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records),
                                          encoding="utf-8")
    return {"claims": len(records), "relabelled": relabelled, "invalid_lines": len({n for n, _ in problems}),
            "problems": [f"line {n}: {m}" for n, m in problems][:50]}


def reruns(root, runs, model, ref, dest, budget=None, timeout=5400, runner=run_claude, sync=True, dry_run=False,
           log=print):
    template = (PILOT / "rerun-prompt.md").read_text(encoding="utf-8")
    ref = ref or prereg_commit(root)
    check_dest(dest)
    log(f"copies of commit {ref[:10]} in {dest}")
    failed = 0
    for run in runs:
        archive = root / "pilot/reruns" / run
        if (archive / "claims.jsonl").exists():
            log(f"{run}: already archived, skipped")
            continue
        cmd, prompt = build_command(model, run, budget), template.replace("{run}", run)
        if dry_run:
            log("command: " + " ".join(cmd))
            log(prompt)
            return 0
        copy = dest / f"{run}-{datetime.now():%Y%m%d-%H%M%S}"
        make_copy(root, ref, copy, sync)
        started = datetime.now(timezone.utc)
        try:
            meta = runner(cmd, prompt, copy, timeout, env=hook_env(root, run))
        except (RuntimeError, json.JSONDecodeError, subprocess.TimeoutExpired) as e:
            log(f"{run}: {str(e)[:300]} (copy kept in {copy}; run the same command again to retry)")
            failed += 1
            continue
        if meta.get("is_error"):
            log(f"{run}: the session ended with an error: {str(meta.get('result'))[:200]}")
            failed += 1
            continue
        summary = collect(copy, run, archive)
        session = {"run": run, "ref": ref, "copy": str(copy), "started": started.isoformat(timespec="seconds"),
                   "model_requested": model, "model_used": model_used(meta, model), "collected": summary,
                   **{k: meta.get(k) for k in ("session_id", "num_turns", "duration_ms", "total_cost_usd", "modelUsage",
                                               "result")}}
        (archive / "session.json").write_text(json.dumps(session, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        log(f"{run}: {summary['claims']} claim(s) archived by {session['model_used']}, {summary['relabelled']} relabelled, "
            f"{summary['invalid_lines']} invalid line(s)")
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--n", type=int, default=5, help="runs r1..rN")
    ap.add_argument("--runs", nargs="*", help="only these runs, e.g. r3 r4")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--ref", help="commit to copy (default: the last commit that touched pilot/prereg.md)")
    ap.add_argument("--dest", default=str(Path.home() / "my-analysis-reruns"))
    ap.add_argument("--budget", type=float, help="--max-budget-usd for each session")
    ap.add_argument("--timeout", type=int, default=5400, help="seconds per session")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    runs = args.runs or [f"r{i}" for i in range(1, args.n + 1)]
    bad = [r for r in runs if r == "main" or not RUN_RE.match(r)]
    if bad:
        ap.error(f"not a rerun id: {', '.join(bad)}")
    try:
        return reruns(Path(args.root).resolve(), runs, args.model, args.ref, Path(args.dest).expanduser().resolve(),
                      args.budget, args.timeout, dry_run=args.dry_run)
    except (RuntimeError, subprocess.CalledProcessError) as e:
        print(f"cannot rerun: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
