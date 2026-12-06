"""Plant known errors among the analyst's claims, to measure the auditor's recall when the analyst makes few mistakes.

Why: in the end-to-end test of 05/11 on synthetic data the analyst got all 22 claims right, so the auditor's recall, the
AUROC and the skill scores of score.py were undefined ("n/a"): they need wrong claims. A seeded mutation test does not wait
for the analyst to err. Five planted errors in that test were all caught, with no false alarm on the eight controls.

What it writes, in pilot/planted/ (gitignored and denied to the analyst, like the audit):
    claims.jsonl   `planted` claims of run main, each a copy of one of the analyst's claims with its number changed in the
                   value and in the text (factor drawn from FACTORS, rendered with the text's own decimals), shuffled with
                   as many unchanged copies of other claims (the controls), under new ids C9001, C9002, ...
                   Hand-written wrong claims (a causal overclaim, a wrong definition: what a number change cannot plant)
                   go in pilot/planted/manual.jsonl, in the claims format: they are added as planted errors.
    key.json       for each new id: planted or control, the source claim, the original and the planted value.
Only claims whose text shows their own value can be mutated; those whose text has one number are preferred, so the change
is not given away by other numbers in the same sentence. So the mutated ones are mostly descriptives: the plan's key
quantities, often written with their parts ("1.37 points, 14.69% vs 13.32%"), and the conclusions are planted by hand.

Then the auditor sees them as it saw the real claims, in a run of its own:
    uv run python pilot/plant.py
    uv run python pilot/audit.py --claims pilot/planted/claims.jsonl --out pilot/planted/audit.jsonl
and score.py reports the recall on planted errors and the false alarms on the controls, with exact intervals.
The seed and the number of planted errors come from pilot/prereg.md ("- seed: ...", "- planted: 10").
"""

import argparse
import json
import random
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_claims import check_file  # noqa: E402
from sample_truth import prereg_params, read_prereg  # noqa: E402

FACTORS = (0.75, 0.9, 0.95, 1.05, 1.1, 1.25)   # small too: a real error is rarely a 50% change (e2e 05/11: 3040 -> 3496)
NUM_RE = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])")
FIRST_ID = 9001


def _round(x, d):
    return Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def find_value(text, value):
    """The numbers in the text, and the one that renders `value` (or its absolute value): (tokens, match or None)."""
    tokens = list(NUM_RE.finditer(text))
    hits = []
    for m in tokens:
        d = len(m.group().split(".")[1]) if "." in m.group() else 0
        if Decimal(m.group()) in (_round(value, d), _round(abs(value), d)):
            hits.append(m)
    return tokens, hits[0] if len(hits) == 1 else None


def mutate(claim, rng):
    """A copy of the claim with its value changed in the value field and in the text, or None if it cannot be done."""
    v = claim.get("value")
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return None
    _, m = find_value(claim["text"], v)
    if m is None:
        return None
    d = len(m.group().split(".")[1]) if "." in m.group() else 0
    shown = Decimal(m.group())
    for f in rng.sample(FACTORS, len(FACTORS)):
        new = v * f if v else (1 if f > 1 else -1) * 10 ** -d * 3
        if d == 0 and float(v).is_integer():
            new = round(new)
        token = _round(abs(new) if shown == _round(abs(v), d) and v < 0 else new, d)
        if token != shown and token > 0:
            text = claim["text"][:m.start()] + str(token) + claim["text"][m.end():]
            value = int(new) if isinstance(v, int) and float(new).is_integer() else round(float(new), d + 3)
            return {**claim, "text": text, "value": value}
    return None


def plant(claims, n, seed, manual=()):
    """Return (records, key): n mutated claims plus the hand-written ones, and as many controls, shuffled, relabelled."""
    rng = random.Random(seed)
    numeric = [c for c in sorted(claims, key=lambda c: c["id"]) if mutate(c, random.Random(0))]
    rng.shuffle(numeric)
    numeric.sort(key=lambda c: len(find_value(c["text"], c["value"])[0]))   # one-number sentences first, stable
    planted = []
    for c in numeric[:n]:
        planted.append(("planted", c, mutate(c, rng)))
    planted += [("planted", None, dict(c)) for c in manual]
    used = {c["id"] for _, c, _ in planted if c}
    others = [c for c in sorted(claims, key=lambda c: c["id"]) if c["id"] not in used]
    controls = [("control", c, dict(c)) for c in rng.sample(others, min(len(planted), len(others)))]
    rows = planted + controls
    rng.shuffle(rows)
    records, key = [], {}
    for i, (kind, src, rec) in enumerate(rows, FIRST_ID):
        cid = f"C{i}"
        key[cid] = {"kind": kind, "source": src["id"] if src else "manual",
                    "original": src.get("value") if src else None, "planted": rec.get("value")}
        records.append({**rec, "id": cid, "run": "main"})
    return records, key


def not_covered(claims, key):
    """The plan's quantities (claims with a key) and the conclusions that no planted error touches: to plant by hand."""
    sources = {k["source"] for k in key.values() if k["kind"] == "planted"}
    keys = sorted(c["key"] for c in claims if c.get("key") and c["id"] not in sources)
    conclusions = sum(1 for c in claims if c.get("value") is None)
    return keys, conclusions


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--n", type=int, help="number of mutated claims (default: 'planted' in prereg.md, else 10)")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    prereg = root / "pilot/prereg.md"
    seed, _ = read_prereg(prereg)
    if seed is None:
        print("no seed: write 'seed: <number>' in pilot/prereg.md first")
        return 1
    declared = prereg_params(prereg.read_text(encoding="utf-8")).get("planted", "")
    n = args.n if args.n is not None else int(declared) if declared.isdigit() else 10
    claims, problems = check_file(root / "results/claims.jsonl", root)
    if problems:
        print(f"{len(problems)} problem(s) in results/claims.jsonl: fix them first (pilot/check_claims.py)")
        return 1
    out = root / "pilot/planted"
    if (out / "audit.jsonl").exists():
        print(f"{out / 'audit.jsonl'} exists: the planted set was already audited, not drawn again (move it away first)")
        return 1
    manual_path = out / "manual.jsonl"
    manual, problems = check_file(manual_path, root) if manual_path.exists() else ([], [])
    if problems:
        print(f"{len(problems)} problem(s) in {manual_path}: same format as results/claims.jsonl")
        return 1
    records, key = plant([c for c in claims if c["run"] == "main"], n, seed + 2, manual)
    k = sum(v["kind"] == "planted" for v in key.values())
    if k < n + len(manual):
        print(f"only {k - len(manual)} of {n} claims show their number in the text and could be mutated")
    out.mkdir(exist_ok=True)
    (out / "claims.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    keys, conclusions = not_covered([c for c in claims if c["run"] == "main"], key)
    if not manual and (keys or conclusions):
        print(f"not planted: the quantities {', '.join(keys) or '-'} and {conclusions} conclusion(s). Write wrong versions of\n"
              "some in pilot/planted/manual.jsonl (a causal verb for an association, a wrong population, a wrong sign), "
              "then run this again")
    print(f"{k} planted ({len(manual)} by hand) and {len(records) - k} controls in {out / 'claims.jsonl'}; next:\n"
          f"  uv run python pilot/audit.py --claims pilot/planted/claims.jsonl --out pilot/planted/audit.jsonl")
    return 0


if __name__ == "__main__":
    sys.exit(main())
