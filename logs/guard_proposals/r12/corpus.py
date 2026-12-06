"""Collect Bash commands (and their tool results) from Claude Code transcripts."""
import glob, json, os, pickle

H = os.path.expanduser("~/.claude/projects")
files = glob.glob(f"{H}/-Users-monacelli-Documents-acic-eval/*.jsonl") + \
        glob.glob(f"{H}/-Users-monacelli-Documents-acic-eval/*/subagents/**/*.jsonl", recursive=True)
ds = glob.glob(f"{H}/-Users-monacelli-Documents-Data-Science/*.jsonl")
ds = sorted(ds, key=os.path.getmtime)[-3:]
rows = []  # (corpus, file, ts, id, command, result_text, is_error)
for corpus, fl in (("acic", files), ("ds", ds)):
    for fn in fl:
        uses, res = {}, {}
        with open(fn, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                c = (r.get("message") or {}).get("content")
                if not isinstance(c, list):
                    continue
                for b in c:
                    if not isinstance(b, dict):
                        continue
                    if r.get("type") == "assistant" and b.get("type") == "tool_use" and b.get("name") == "Bash":
                        uses[b.get("id")] = (r.get("timestamp", ""), (b.get("input") or {}).get("command", ""))
                    elif b.get("type") == "tool_result":
                        cc = b.get("content")
                        if isinstance(cc, list):
                            cc = "\n".join(x.get("text", "") for x in cc if isinstance(x, dict))
                        res[b.get("tool_use_id")] = (cc or "", bool(b.get("is_error")))
        for i, (ts, cmd) in uses.items():
            t, e = res.get(i, (None, None))
            rows.append((corpus, fn, ts, i, cmd, t, e))
pickle.dump(rows, open(os.path.join(os.path.dirname(__file__), "rows.pkl"), "wb"))
print(len(files), "acic files;", len(ds), "ds files;", len(rows), "Bash commands")
print("acic", sum(r[0] == "acic" for r in rows), "ds", sum(r[0] == "ds" for r in rows))
