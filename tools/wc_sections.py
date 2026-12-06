import re, sys
t = open(sys.argv[1]).read()
parts = re.split(r"(?m)^(## .*)$", t)
total = 0
def words(s): return sum(len(l.split()) for l in s.splitlines() if not l.lstrip().startswith("|"))
print(f"{words(parts[0]):5d}  (before the first section)"); total += words(parts[0])
for h, body in zip(parts[1::2], parts[2::2]):
    n = words(body) + len(h.split()); total += n
    print(f"{n:5d}  {h[:60]}")
    for para in re.split(r"\n\s*\n", body):
        w = words(para)
        if w >= 40: print(f"        {w:4d}  {para.strip()[:70]!r}")
print(f"{total:5d}  total without table rows")
