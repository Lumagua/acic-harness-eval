import json, os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detect import zsh_modifier_refs

H = os.path.expanduser("~/.claude/projects")
acic = glob.glob(f"{H}/-Users-monacelli-Documents-acic-eval/*.jsonl") + \
       glob.glob(f"{H}/-Users-monacelli-Documents-acic-eval/*/subagents/**/*.jsonl", recursive=True)
ds = sorted(glob.glob(f"{H}/-Users-monacelli-Documents-Data-Science/*.jsonl"), key=os.path.getmtime)[-3:]
# naive R11 "ricaduta" regex from the remedy log, for comparison
NAIVE = re.compile(r"\$[a-z_][a-z0-9_]*:[a-z]")


def commands(path):
    with open(path, errors="replace") as f:
        for line in f:
            if '"Bash"' not in line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("type") != "assistant":
                continue
            for b in (r.get("message") or {}).get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Bash":
                    yield r.get("timestamp", "")[:16], (b.get("input") or {}).get("command") or ""


for name, files in [("acic-eval", acic), ("Data_Science last 3", ds)]:
    n = naive = 0
    hits = []
    for p in files:
        for ts, c in commands(p):
            n += 1
            naive += bool(NAIVE.search(c))
            h = zsh_modifier_refs(c)
            if h:
                hits.append((ts, os.path.basename(p)[:8], h, c))
    print(f"== {name}: {len(files)} files, {n} Bash commands, naive-regex matches {naive}, rule hits {len(hits)}")
    for ts, f, h, c in hits:
        i = c.find(h[0])
        print(f"  {ts} {f} {h} :: {c[max(0, i - 60):i + 80]!r}")
