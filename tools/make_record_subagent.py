#!/usr/bin/env python3
"""The record of a check run by a subagent of the control session, for logs/control_checks/: any number of turns.

  python3 tools/make_record_subagent.py <subagent transcript .jsonl> <output .md> --title "…" --session ID --notes notes.md [--parent "a side session"]

It copies every prompt the subagent received and every report it handed back, unchanged and in order, with the models,
the times and the tool calls counted once per call id. `--notes` is a Markdown file with the bullets the control
session adds under the header (what the check was used for, what was not checked); it is copied as it is.
It generalises `make_record_one_turn.py` to a subagent that was resumed (for instance after a usage limit).
"""
import argparse, collections, hashlib, json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--title", required=True)
ap.add_argument("--session", required=True); ap.add_argument("--notes", required=True)
ap.add_argument("--parent", default="the control session")  # what kind of session launched the subagent
a = ap.parse_args()
src, out, fence = Path(a.src), Path(a.out), "`````"
turns, tools, models, stamps, seen = [], collections.Counter(), collections.Counter(), [], set()
for line in open(src):
    d = json.loads(line); msg = d.get("message") if isinstance(d.get("message"), dict) else {}
    content = msg.get("content")
    if d.get("timestamp"): stamps.append(d["timestamp"])
    if d.get("type") == "assistant" and msg.get("model") and not msg["model"].startswith("<"): models[msg["model"]] += 1
    if d.get("type") == "user":
        texts = [content] if isinstance(content, str) else [b["text"] for b in (content or []) if b.get("type") == "text"]
        turns += [("Prompt", t) for t in texts if t.strip() and not t.lstrip().startswith("<system-reminder>")]
    if isinstance(content, list):
        for b in content:
            if b.get("type") == "tool_use" and b["id"] not in seen:
                seen.add(b["id"])
                if b["name"] == "SubagentHandback": turns.append(("Report", b["input"]["message"]))
                else: tools[b["name"]] += 1
kinds = [k for k, _ in turns]
assert kinds and kinds[0] == "Prompt" and kinds[-1] == "Report", kinds
assert all(fence not in t for _, t in turns)
digest = hashlib.sha256(src.read_bytes()).hexdigest()
n = collections.Counter()
body = ""
for kind, text in turns:
    n[kind] += 1
    label = kind if kinds.count(kind) == 1 else f"{kind} {n[kind]}"
    body += f"\n## {label}\n\n{fence}text\n{text}\n{fence}\n"
out.write_text(f"""# {a.title}

- **When:** {min(stamps)[:16].replace('T', ' ')} to {max(stamps)[:16].replace('T', ' ')} UTC.
- **Model:** {', '.join(f'`{m}`' for m in models)}, as a subagent of {a.parent} (Claude Code session `{a.session}`), started
  with a clean context: it saw only the prompt{'s' if kinds.count('Prompt') > 1 else ''} below.
- **Tool calls it made:** {', '.join(f'{c} {k}' for k, c in sorted(tools.items()))}.
{Path(a.notes).read_text().strip()}
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `{digest[:16]}…`). Prompts and reports are copied unchanged by
  `tools/make_record_subagent.py`.
{body}""")
print(f"written {out}: {kinds.count('Prompt')} prompt(s), {kinds.count('Report')} report(s), models {dict(models)}, tools {dict(tools)}")
