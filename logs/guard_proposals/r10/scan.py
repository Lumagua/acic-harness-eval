import json, glob, os, sys, re
from r10 import stato_dopo_una_pipe as f
H=os.path.expanduser('~/.claude/projects/')
acic=glob.glob(H+'-Users-monacelli-Documents-acic-eval/*.jsonl')+glob.glob(H+'-Users-monacelli-Documents-acic-eval/*/subagents/*.jsonl')
ds=sorted(glob.glob(H+'-Users-monacelli-Documents-Data-Science/*.jsonl'),key=os.path.getmtime)[-3:]
def cmds(p):
    for line in open(p,errors='replace'):
        try: r=json.loads(line)
        except Exception: continue
        if r.get('type')!='assistant': continue
        for b in (r.get('message') or {}).get('content') or []:
            if isinstance(b,dict) and b.get('type')=='tool_use' and b.get('name')=='Bash':
                c=(b.get('input') or {}).get('command')
                if c: yield c, r.get('timestamp','')
for name,files in [('acic',acic),('ds',ds)]:
    n=0; hits=[]; raw=0
    for p in files:
        for c,t in cmds(p):
            n+=1
            if '$?' in c or '${?}' in c: raw+=1
            if f(c): hits.append((t,os.path.basename(p)[:8],c))
    print(f"== {name}: files={len(files)} bash={n} with$?={raw} stopped={len(hits)}")
    for t,s,c in hits: print('--',t[:16],s,repr(c[:150]))
