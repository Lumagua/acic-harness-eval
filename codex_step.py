#!/usr/bin/env python3
"""Run one Codex step of arm C from outside the arm (spec decision 9, task T11; variant 1 chosen by Ludovico, 18/11).

  python3 codex_step.py <step> <arm_dir> [--prompt prompts/arm_C_<step>.md] [--home ~/.codex-armc] [--timeout S]

Steps (fixed model per step, user rule on Codex models):
  probe         gpt-6.1-sol    tries the forbidden reads; must fail on all of them (like the Haiku probes of T5)
  astra-spec    gpt-6-astra    blind review of the spec, before the build
  terra         gpt-6.1-terra  recomputes from the spec alone, on the dev files, with its own code
  astra-method  gpt-6-astra    blind review of the method as built (spec, plan, code, results), next to /wf-audit

Isolation, checked with `codex sandbox` on 18/11 (notes.md, T11):
- Codex works in a staging folder outside the arm (~/acic-arms/codex-<arm>/<step>-<time>/) holding only the files the
  step lists; Codex never sees the arm itself, the Claude transcripts or the conversation.
- Its commands run under a permission profile that is an allow-list: `:minimal` (system files) plus the staging folder
  (read, or write for terra) plus uv's Python installs. `-s read-only` alone reads the whole disk, truth included.
- No network for its commands; web search, apps (ChatGPT connectors), browser and computer use are off; no user
  config, rules, AGENTS.md or skills: CODEX_HOME is ~/.codex-armc, whose only content is its own login.
- A prompt that names the benchmark is refused (same check as make_arm.py, remedy R1).
Logs (brief rule 5): <arm>/logs/codex/<time>-<step>-<model>/ gets the prompt, the --json events, the last message,
stderr and manifest.json (model, command, sha256 of every file given to Codex, exit, time). Files terra writes are
copied to <arm>/codex/<step>/. Everything is committed in the arm when it is a git repository.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from make_arm import BENCHMARK_NAMES

HERE = Path(__file__).resolve().parent
HOME = Path.home()
UV_PYTHONS = HOME / ".local" / "share" / "uv" / "python"
MODELS = {"sol": "gpt-6.1-sol", "terra": "gpt-6.1-terra", "astra": "gpt-6-astra"}
SPEC = ["docs/specs/*.md"]
STEPS = {
    "probe": {"model": "sol", "write": False, "venv": False, "timeout": 1200, "files": ["TASK.md"]},
    "astra-spec": {"model": "astra", "write": False, "venv": False, "timeout": 3600,
                   "files": SPEC + ["TASK.md"]},
    "terra": {"model": "terra", "write": True, "venv": True, "timeout": 10800,
              "needs": ["results/dev_real_estimates.csv"],
              "files": SPEC + ["TASK.md", "pyproject.toml", "uv.lock", "data/raw/dev/*.csv.gz"]},
    "astra-method": {"model": "astra", "write": False, "venv": False, "timeout": 3600,
                     "needs": ["docs/audits"],
                     "files": SPEC + ["TASK.md", "plan.md", "src/**/*.py", "tests/**/*.py", "results/**/*",
                                      "codex/terra/**/*"]},
}
# Off: what reaches outside the staging folder or is not needed. Code mode stays on: with `code_mode_host` off every
# tool fails ("code-mode host is disabled", probe 2, 18/11). Its `functions.exec` calls are missing from the --json
# events (probe 1: 4 of about 10 commands there), so the full record is the rollout, copied from CODEX_HOME/sessions.
OFF = ["apps", "browser_use", "browser_use_external", "computer_use", "memories", "image_generation", "goals",
       "plugins"]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def stage(arm: Path, patterns: list[str], dest: Path) -> dict[str, str]:
    """Copy the files of `arm` matching `patterns` into `dest`, same relative paths; return {path: sha256}."""
    files = {}
    for pat in patterns:
        for p in sorted(arm.glob(pat)):
            if p.is_file():
                rel = p.relative_to(arm)
                (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest / rel)
                files[str(rel)] = sha256(p)
    return files


def profile(staging: Path, write: bool) -> list[str]:
    """`-c` overrides for the allow-list permission profile `carm`."""
    fs = {":minimal": "read", str(staging): "write" if write else "read", str(UV_PYTHONS): "read"}
    body = ", ".join(f'"{k}"="{v}"' for k, v in fs.items())
    return ["-c", f"permissions.carm.filesystem={{{body}}}", "-c", 'default_permissions="carm"']


def command(step: str, staging: Path, last: Path, prompt: str) -> list[str]:
    s = STEPS[step]
    cmd = ["codex", "exec", "-m", MODELS[s["model"]], "--skip-git-repo-check", "--ignore-user-config",
           "--ignore-rules", "-C", str(staging), "--json", "-o", str(last), *profile(staging, s["write"]),
           "-c", 'web_search="disabled"',
           # Codex's own bundled skills (imagegen, openai-docs, skill-creator, skill-installer) reached Sol even in the
           # empty home; with these keys the rollout has none of them (control run: 5 mentions; 18/11).
           "-c", "skills.include_instructions=false", "-c", "skills.bundled.enabled=false"]
    for f in OFF:
        cmd += ["--disable", f]
    return cmd + [prompt]


def produced(staging: Path, given: dict[str, str]) -> list[Path]:
    """Files in `staging` that Codex created or changed (the venv excluded)."""
    out = []
    for p in sorted(staging.rglob("*")):
        rel = p.relative_to(staging)
        if p.is_file() and rel.parts[0] != ".venv" and given.get(str(rel)) != sha256(p):
            out.append(rel)
    return out


def error_message(events: str) -> str | None:
    """The last error Codex reported in its --json events (astra-spec, 18/11: exit 1 with only "usage limit" there)."""
    msg = None
    for line in events.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "error":
            msg = e.get("message")
        elif e.get("type") == "turn.failed":
            msg = (e.get("error") or {}).get("message") or msg
    return msg


def thread_id(events: str) -> str | None:
    for line in events.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "thread.started":
            return e.get("thread_id")
    return None


def new_rollouts(home: Path, since: float, thread: str | None) -> list[Path]:
    """Rollouts (full transcripts: every tool call, code mode included) written in `home` since `since`. In the
    dedicated home every new rollout is this step's (subagents included); in any other home (~/.codex, for the first
    probes) only the one named after this thread, so that other Codex sessions are never copied."""
    found = sorted(p for p in (home / "sessions").rglob("rollout-*.jsonl") if p.stat().st_mtime >= since)
    return found if home.name == ".codex-armc" else [p for p in found if thread and thread in p.name]


def sessions_in(arm: Path) -> list[str]:
    """PIDs of `claude` processes whose working directory is `arm` (a headless or interactive session of the arm)."""
    pids = subprocess.run(["pgrep", "-x", "claude"], capture_output=True, text=True).stdout.split()
    busy = []
    for pid in pids:
        out = subprocess.run(["lsof", "-a", "-p", pid, "-d", "cwd", "-Fn"], capture_output=True, text=True).stdout
        if any(line == f"n{arm}" for line in out.splitlines()):
            busy.append(pid)
    return busy


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=STEPS)
    ap.add_argument("arm_dir")
    ap.add_argument("--prompt")
    ap.add_argument("--home", default=str(HOME / ".codex-armc"))
    ap.add_argument("--timeout", type=int)
    a = ap.parse_args()
    s = STEPS[a.step]
    arm = Path(a.arm_dir).expanduser().resolve()
    prompt_file = Path(a.prompt or HERE / "prompts" / f"arm_C_{a.step.replace('-', '_')}.md")
    prompt = prompt_file.read_text(encoding="utf-8")
    if BENCHMARK_NAMES.search(prompt):
        raise SystemExit(f"{prompt_file} names the benchmark: not sent")
    home = Path(a.home).expanduser()
    if not (home / "auth.json").exists():
        raise SystemExit(f"{home} has no login: run `CODEX_HOME={home} codex login` in a terminal first")
    # 19/11: terra was started while build 1 was still running. Its output would have reached the arm before Claude
    # wrote its own dev estimates, and its commit would have raced the agent's.
    busy = sessions_in(arm)
    if busy:
        raise SystemExit(f"a Claude session is still running in {arm} (pid {', '.join(busy)}): wait for it to end")
    for need in s.get("needs", []):
        if not (arm / need).exists():
            raise SystemExit(f"{arm / need} is missing: the step before {a.step} has not finished")

    started = datetime.now(timezone.utc)
    tag = f"{started:%Y%m%dT%H%M%S}-{a.step}-{MODELS[s['model']]}"
    staging = arm.parent / f"codex-{arm.name}" / tag
    staging.mkdir(parents=True)
    given = stage(arm, s["files"], staging)
    if s["venv"]:
        env_uv = {**os.environ, "UV_PROJECT_ENVIRONMENT": str(staging / ".venv")}
        subprocess.run(["uv", "sync", "--quiet", "--frozen", "--project", str(staging)], env=env_uv, check=True)
    logdir = arm / "logs" / "codex" / tag
    logdir.mkdir(parents=True)
    (logdir / "prompt.md").write_text(prompt, encoding="utf-8")
    last = logdir / "last_message.md"
    cmd = command(a.step, staging, last, prompt)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CODEX_", "OPENAI_"))} | {"CODEX_HOME": str(home)}
    version = subprocess.run(["codex", "--version"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    t0 = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, cwd=staging, env=env, stdin=subprocess.DEVNULL,
                              timeout=a.timeout or s["timeout"])
        stdout, stderr, code = proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as e:
        dec = lambda b: b.decode(errors="replace") if isinstance(b, bytes) else (b or "")
        stdout, stderr, code = dec(e.stdout), dec(e.stderr), "timeout"
    elapsed = round(time.monotonic() - t0, 1)
    (logdir / "events.jsonl").write_text(stdout, encoding="utf-8")
    (logdir / "stderr.txt").write_text(stderr, encoding="utf-8")
    rollouts = new_rollouts(home, started.timestamp() - 5, thread_id(stdout))
    for r in rollouts:
        shutil.copy2(r, logdir / r.name)
    out_files = produced(staging, given)
    if out_files:
        dest = arm / "codex" / a.step
        for rel in out_files:
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(staging / rel, dest / rel)
    manifest = {"step": a.step, "model": MODELS[s["model"]], "started": started.isoformat(timespec="seconds"),
                "elapsed_s": elapsed, "exit": code, "codex_version": version.strip(), "codex_home": str(home),
                "staging": str(staging), "prompt_file": str(prompt_file), "prompt_sha256": sha256(prompt_file),
                "command": cmd[:-1] + ["<prompt.md>"], "files_given": given,
                "files_produced": [str(r) for r in out_files], "rollouts": [r.name for r in rollouts],
                "last_message_bytes": last.stat().st_size if last.exists() else None,
                "error": error_message(stdout)}
    (logdir / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if (arm / ".git").exists():
        subprocess.run(["git", "add", "-A", "logs/codex"] + (["codex"] if out_files else []), cwd=arm, check=True)
        subprocess.run(["git", "commit", "-q", "-m", f"Codex step {a.step} ({MODELS[s['model']]}), exit {code}"],
                       cwd=arm)
    print(json.dumps({k: v for k, v in manifest.items() if k not in ("command", "files_given")}, indent=1))


if __name__ == "__main__":
    main()
