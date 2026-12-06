import pickle, re, sys, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from r12 import problemi_ls, LS, senza_apici, senza_heredoc

rows = pickle.load(open(os.path.join(os.path.dirname(__file__), "rows.pkl"), "rb"))
uses_ls = [r for r in rows if LS.search(senza_apici(senza_heredoc(r[4])))]
any_ls = [r for r in rows if re.search(r"\bls\b", r[4])]
print("scanned", len(rows), "| mention ls anywhere", len(any_ls), "| ls/ll/la in command position", len(uses_ls))
by = collections.defaultdict(list)
for r in uses_ls:
    for k in problemi_ls(r[4]):
        by[k].append(r)
hits = {r[3] for k in by for r in by[k]}
print("would stop:", len(hits), {k: len(v) for k, v in by.items()})
# proposal as stated: $(ls ...) anywhere, or ls -l... | awk
prop = [r for r in uses_ls if re.search(r"(\$\(|`)\s*ls\b", senza_apici(senza_heredoc(r[4])))
        or re.search(r"(?:^|[;&|(]\s*)ls\s+-\w*l\w*[^|;&\n]*\|\s*awk", senza_apici(senza_heredoc(r[4])), re.M)]
print("proposal-as-stated would stop:", len(prop))
for r in prop:
    print("  P", r[0], r[2][:16], repr(r[4][:150]), "| out:", repr((r[5] or "")[:80]))
for k, v in by.items():
    print("==", k)
    for r in v[:40]:
        out = r[5]
        print("  ", r[0], r[2][:16], repr(r[4][:150]))
        print("      out:", "None" if out is None else repr(out[:110]), "err" if r[6] else "")
