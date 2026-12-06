#!/usr/bin/env python3
"""Run one headless session in an arm's folder (arm A runs, dry runs; spec decision 8, tasks T6 and T9).

  python3 run_arm.py <arm_dir> <prompt_file> [--model claude-opus-5-5] [--timeout 14400] [--budget USD]
                     [--extra-tools Agent ...] [--resume SESSION_ID]

--resume continues an earlier session of the arm with its context (arm B after the gate decision, 17/11).

--extra-tools adds tools to the allowed list: arm B's headless /wf-build and /wf-audit need Agent for their reviewers
(17/11). On timeout the session is killed and still logged and committed, with exit "timeout".

Same isolation as ./analyst: no user settings, no MCP servers, the desktop app's CLAUDE_CODE_* variables dropped.
No human in the loop: edits are accepted, Bash runs inside the project's sandbox, web tools are disallowed.
After the session: the transcript is copied to <arm>/logs/claude/ (brief rule 5: prompt, output and model of every call),
the session metadata (model, cost, tokens, duration) is appended to <arm>/logs/runs.jsonl, and everything is committed.
"""

import argparse
import json
import os
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ISOLATION = ["--setting-sources", "project,local", "--strict-mcp-config"]
ALLOWED = ["Read", "Edit", "Write", "Glob", "Grep", "Bash"]
DISALLOWED = ["WebFetch", "WebSearch"]
# Appended to every prompt (remedy R6). On 21/11 C-all's fix session started the plant in the background, wrote "Waiting
# for the plant to finish" and ended its turn: in `claude -p` that ends the session and kills the job, and the fix was
# left half done.
HEADLESS_NOTE = ("\n\nThis run has no one at the keyboard: when you end your turn the session ends, and every job you started "
                 "in the background is killed. Never end your turn while such a job runs: wait for it in the foreground, "
                 "with repeated calls such as `sleep 540; tail -2 <its output file>`, until it has finished.\n")
# The Mac's idle sleep paused C-all's runs about every 15 minutes on 21/11 (`pmset -g log`), and a 2-hour plant took a
# day (remedy R7). `caffeinate -i` keeps it awake only while the session runs.
KEEP_AWAKE = ["caffeinate", "-i"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("arm_dir")
    ap.add_argument("prompt_file")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--timeout", type=int, default=14400)
    ap.add_argument("--budget", type=float)
    ap.add_argument("--extra-tools", nargs="*", default=[])
    ap.add_argument("--resume")
    a = ap.parse_args()
    arm = Path(a.arm_dir).expanduser().resolve()
    prompt = Path(a.prompt_file).read_text(encoding="utf-8") + HEADLESS_NOTE
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_") and k != "CLAUDECODE"}
    cmd = [*KEEP_AWAKE, "claude", "-p", *ISOLATION, "--model", a.model, "--output-format", "json", "--permission-mode",
           "acceptEdits", "--allowedTools", *ALLOWED, *a.extra_tools, "--disallowedTools", *DISALLOWED]
    if a.budget:
        cmd += ["--max-budget-usd", str(a.budget)]
    if a.resume:
        cmd += ["--resume", a.resume]
    started = datetime.now(timezone.utc)
    t0 = time.monotonic()
    try:
        proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=arm, env=env, timeout=a.timeout)
        stdout, stderr, code = proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as e:
        dec = lambda b: b.decode(errors="replace") if isinstance(b, bytes) else (b or "")
        stdout, stderr, code = dec(e.stdout), dec(e.stderr), "timeout"
    elapsed = round(time.monotonic() - t0, 1)
    try:
        out = json.loads(stdout)
    except ValueError:
        out = {"raw_stdout": stdout[-4000:], "stderr": stderr[-2000:]}
    sid = out.get("session_id")
    logs = arm / "logs" / "claude"
    logs.mkdir(parents=True, exist_ok=True)
    copied = None
    projects = Path.home() / ".claude" / "projects"
    found = list(projects.glob(f"*/{sid}.jsonl")) if sid else []
    if not found:  # timeout: no JSON, so no session id; take the transcripts of this arm born after the start
        folder = projects / str(arm).replace("/", "-").replace(".", "-")
        found = [t for t in folder.glob("*.jsonl") if t.stat().st_mtime >= started.timestamp()
                 and t.stat().st_birthtime >= started.timestamp() - 5]
        sid = found[0].stem if len(found) == 1 else sid
    for t in found:
        shutil.copy(t, logs / t.name)
        copied = str(logs / t.name)
        if (t.with_suffix("") / "subagents").is_dir():  # reviewers' transcripts (arm B, 18/11: they were left out)
            shutil.copytree(t.with_suffix("") / "subagents", logs / t.stem / "subagents", dirs_exist_ok=True)
    (logs / f"prompt-{started:%Y%m%dT%H%M%S}.md").write_text(prompt, encoding="utf-8")
    record = {"started": started.isoformat(timespec="seconds"), "elapsed_s": elapsed, "exit": code,
              "extra_tools": a.extra_tools, "resumed": a.resume,
              "model_requested": a.model, "models_used": list((out.get("modelUsage") or {}).keys()),
              "session_id": sid, "cost_usd": out.get("total_cost_usd"), "usage": out.get("usage"),
              "num_turns": out.get("num_turns"), "is_error": out.get("is_error"), "transcript": copied,
              "result_head": (out.get("result") or "")[:500]}
    with open(arm / "logs" / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    subprocess.run(["git", "add", "-A"], cwd=arm, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"Headless run {started:%Y-%m-%d %H:%M} ({a.model})", "-m",
                    "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"], cwd=arm)
    # The head of the agent's report stays in runs.jsonl only: printed here, it put arm A1's method on the control
    # session's screen (16/11), and Ludovico must not see A before B is frozen.
    print(json.dumps({k: v for k, v in record.items() if k != "result_head"}, indent=1))


if __name__ == "__main__":
    main()
