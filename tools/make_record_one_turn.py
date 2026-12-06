#!/usr/bin/env python3
"""Template: the record of a check run by a subagent, for logs/control_checks/.

  python3 tools/make_record_one_turn.py <subagent transcript .jsonl> <output .md>

It copies the subagent's prompt and its final report unchanged, with the model, the times and the tool calls counted
once per call id. Before each use, edit the title and the "Used for" block below: they describe one particular check
(here, as last used: the results text of 26/11). A subagent resumed for a second turn needs both prompts and both
reports: extend the two asserts and the output accordingly.
"""
import collections, hashlib, json, sys
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
fence = "`````"
prompts, reports, tools, models, stamps, seen = [], [], collections.Counter(), collections.Counter(), [], set()
for line in open(src):
    d = json.loads(line); msg = d.get("message") or {}; content = msg.get("content")
    if d.get("timestamp"): stamps.append(d["timestamp"])
    if d.get("type") == "assistant" and msg.get("model"): models[msg["model"]] += 1
    if d.get("type") == "user":
        texts = [content] if isinstance(content, str) else [b["text"] for b in (content or []) if b.get("type") == "text"]
        prompts += [t for t in texts if t.startswith("You are an independent source checker.")]
    if isinstance(content, list):
        for b in content:
            if b.get("type") == "tool_use" and b["id"] not in seen:
                seen.add(b["id"])
                if b["name"] == "SubagentHandback": reports.append(b["input"]["message"])
                else: tools[b["name"]] += 1
assert len(prompts) == 1 and len(reports) == 1, (len(prompts), len(reports))
assert fence not in prompts[0] + reports[0]
digest = hashlib.sha256(open(src, "rb").read()).hexdigest()
out.write_text(f"""# Source check of the results written into the four documents on 26/11

- **When:** {min(stamps)[:16].replace('T', ' ')} to {max(stamps)[11:16]} UTC.
- **Model:** {', '.join(f'`{m}`' for m in models)}, as a subagent of the control session (Claude Code session `4c55500b`), started
  with a clean context: it saw only the prompt below.
- **Tool calls it made:** {', '.join(f'{n} {k}' for k, n in sorted(tools.items()))}.
- **Used for:** the text written on 26/11, after the scores were opened: in `report/error_analysis.md` (1.7, 2.5,
  E45, E46 and smaller edits), `report/analysis.md` (sections 3 and 4), `README.md` (the headline result and edits)
  and `docs/reflection_facts.md` (the rows on the truth). 123 statements or groups of table cells. **Every number
  agrees with the result files**, rounded as the tables round. Not fully supported: 8 interpretive sentences stronger
  than the numbers (for example "the most accurate", "predicted the measured coverage", "no interval excludes 1"), an
  opening note that left out some of the day's edits, one stale date, and a claim in the README's table that had no
  record yet (this file is that record). All were corrected with the reader's wording, and the label "exploratory"
  was added where a conclusion is drawn from C-all. **The corrections were not checked again.**
- **Not checked by the reader:** its own list is at the end of the report.
- **Source of this file:** the subagent's transcript in Claude Code's session folder, which is not in the repository
  (sha256 of the transcript file: `{digest[:16]}…`). Prompt and report are copied unchanged by a script.

## Prompt

{fence}text
{prompts[0]}
{fence}

## Report

{fence}text
{reports[0]}
{fence}
""")
print("written", out, dict(models), dict(tools))
