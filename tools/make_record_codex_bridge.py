#!/usr/bin/env python3
"""The record of a consultation of Codex through the bridge, for logs/control_checks/: prompts and answers unchanged.

  python3 tools/make_record_codex_bridge.py <Codex session id> <output .md> --title "…" --notes notes.md [--page FILE]

It finds the session's rollout in ~/.codex/sessions, copies every prompt sent through the bridge and Codex's final
answer to each, lists the commands Codex ran, and names the model. `--notes` is a Markdown file with the bullets the
control session adds under the header; it is copied as it is. With `--page FILE` it also checks that FILE begins with
the page of the last answer (the text before the line that starts with `WORDS:`), unchanged.
"""
import argparse, glob, hashlib, json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("session"); ap.add_argument("out"); ap.add_argument("--title", required=True)
ap.add_argument("--notes", required=True); ap.add_argument("--page")
a = ap.parse_args()
found = glob.glob(str(Path.home() / ".codex" / "sessions" / "**" / f"rollout-*{a.session}.jsonl"), recursive=True)
assert len(found) == 1, found
src, fence = Path(found[0]), "`````"
BRIDGE = "You are being consulted by Claude Code through a local MCP adapter."
turns, calls, models, stamps, last = [], [], set(), [], None
for line in open(src):
    d = json.loads(line); p = d.get("payload") if isinstance(d.get("payload"), dict) else {}
    if d.get("timestamp"): stamps.append(d["timestamp"])
    if d.get("type") == "turn_context" and p.get("model"): models.add(p["model"])
    if p.get("type") == "message":
        c = p.get("content"); text = "".join(b.get("text", "") for b in c if isinstance(b, dict)) if isinstance(c, list) else str(c)
        if p.get("role") == "user" and text.startswith(BRIDGE):
            if last is not None: turns.append(("Answer", last)); last = None
            turns.append(("Prompt", text))
        elif p.get("role") == "assistant" and turns:
            last = text
    if p.get("type") in ("custom_tool_call", "function_call", "local_shell_call"):
        calls.append((p.get("input") or p.get("arguments") or json.dumps(p.get("action"))).strip().split("\n")[0][:240])
if last is not None: turns.append(("Answer", last))
kinds = [k for k, _ in turns]
assert kinds and kinds[0] == "Prompt" and kinds[-1] == "Answer" and kinds.count("Prompt") == kinds.count("Answer"), kinds
assert all(fence not in t for _, t in turns)
if a.page:
    page = turns[-1][1].split("\nWORDS:")[0].rstrip()
    assert Path(a.page).read_text().startswith(page + "\n"), "the file does not begin with the page of the last answer"
n, body = {"Prompt": 0, "Answer": 0}, ""
for kind, text in turns:
    n[kind] += 1
    label = kind if kinds.count(kind) == 1 else f"{kind} {n[kind]}"
    body += f"\n## {label}\n\n{fence}text\n{text}\n{fence}\n"
Path(a.out).write_text(f"""# {a.title}

- **When:** {min(stamps)[:19].replace('T', ' ')} to {max(stamps)[11:19]} UTC, through the bridge between Claude Code and Codex (read-only).
- **Model:** {', '.join(f'`{m}`' for m in sorted(models))}.
- **What Codex ran:** {len(calls)} commands, listed at the end.
{Path(a.notes).read_text().strip()}
- **Source of this file:** Codex's session file, which is not in the repository (sha256 `{hashlib.sha256(src.read_bytes()).hexdigest()[:16]}…`).
  Prompts and answers are copied unchanged by `tools/make_record_codex_bridge.py`; the first line of each prompt is
  the bridge's own.
{body}
## Commands Codex ran (first line of each)

{fence}text
{chr(10).join(calls)}
{fence}
""")
print(f"written {a.out}: {kinds.count('Prompt')} prompt(s), models {sorted(models)}, {len(calls)} commands")
