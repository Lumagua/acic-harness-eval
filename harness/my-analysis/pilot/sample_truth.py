"""Draw the hand-truth sample and prepare the sheet to fill by hand (pilot, task 3).

Which claims get a hand-checked truth (spec, decision 5, revised 05/11 after the industry review, ricerca/11):
    disagreement  every claim of the run the auditor marked 'disagree'                         weight 1
    unverifiable  every claim the auditor marked 'unverifiable'                                 weight 1
    headline      the claim whose key is the headline key, if the auditor agreed                weight 1
    doubtful      every other agreement where the auditor's own p_wrong >= doubt_threshold      weight 1
    sample        a simple random sample of ~20% of the remaining agreements, at least min_sample weight N/n (about 5)
Only the last stratum is sampled; the others are a census, so the intervals in score.py are exact on one stratum.

Two files are written, so that the person filling the truth is blind to the auditor:
    pilot/truth.csv         one row per claim, shuffled: what to check, and the empty columns truth / error_type / note
    pilot/truth_strata.csv  id, stratum, weight, plus the frame sizes: what score.py needs to weight the estimates
Neither shows the auditor's verdict or either p_wrong. truth is right, wrong, or unknown (when even by hand the claim cannot
be settled: score.py then reports bounds).

The seed, the headline key, the doubt threshold and the minimum sample come from pilot/prereg.md ("- seed: 1234",
"- headline_key: ate", "- doubt_threshold: 0.3", "- min_sample: 10"), so the draw is fixed by the pre-registration; --seed
and --headline may only repeat them. Why min_sample: in the e2e test of 05/11, 20% of 21 agreements was 4 claims, and 0 wrong
out of 4 left up to 12.6 escaped errors; with 10 the bound is about 6.5.

Usage:
    uv run python pilot/sample_truth.py                  # run 'main', parameters from pilot/prereg.md
    uv run python pilot/sample_truth.py --seed 1234 --headline ate --fraction 0.2
    uv run python pilot/sample_truth.py --check          # how much of truth.csv is filled, and what is invalid

It refuses to overwrite a truth.csv that already has a truth filled in. Run it from a terminal, not through the agent: the
sandbox of .claude/settings.json does not let the agent's commands read the audit.
"""

import argparse
import csv
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_claims import check_file  # noqa: E402

TRUTHS = {"right", "wrong", "unknown"}
# Suggested error types (free text is accepted): what kind of mistake the claim contains.
ERROR_TYPES = ("wrong-number", "wrong-definition", "wrong-sample", "unsupported-causal", "wrong-conclusion", "other")
SHEET_FIELDS = ["id", "text", "value", "unit", "script", "file", "truth", "error_type", "note"]
STRATA_FIELDS = ["id", "stratum", "weight", "frame_size", "sample_size"]
CENSUS = ("disagreement", "unverifiable", "headline", "doubtful")
PARAM_RE = re.compile(r"^\s*[-*]\s*([a-z_0-9]+):[ \t]*`?([^`\n]*?)`?[ \t]*$", re.M)


def prereg_params(text):
    """Every "- name: value" line of the pre-registration, as strings."""
    return dict(PARAM_RE.findall(text))


def _parse_prereg(text):
    params = prereg_params(text)
    seed = params.get("seed", "")
    headline = params.get("headline_key", "")
    return (int(seed) if seed.isdigit() else None), (headline if re.fullmatch(r"[\w.-]+", headline) else None)


def read_prereg(path):
    """Return (seed, headline_key) declared in the pre-registration, None where absent."""
    return _parse_prereg(path.read_text(encoding="utf-8")) if path.exists() else (None, None)


def read_audit(path, run):
    """id -> {'verdict', 'p_wrong'} for the run."""
    audit = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if rec["run"] == run:
                    audit[rec["id"]] = {"verdict": rec["verdict"], "p_wrong": rec["p_wrong"]}
    return audit


def draw(claims, audit, headline_key, seed, fraction, doubt_threshold=0.3, min_sample=1):
    """Return (rows, problems): rows are dicts id / stratum / weight / frame_size / sample_size."""
    problems = []
    missing = [c["id"] for c in claims if c["id"] not in audit]
    if missing:
        problems.append(f"{len(missing)} claim(s) not audited yet: {', '.join(missing[:10])}")
    heads = [c["id"] for c in claims if headline_key and c.get("key") == headline_key]
    if headline_key and len(heads) != 1:
        problems.append(f"headline key '{headline_key}' matches {len(heads)} claims, it must match exactly one")
    if problems:
        return [], problems
    head = heads[0] if heads else None

    def stratum(cid):
        v = audit[cid]["verdict"]
        if v == "disagree":
            return "disagreement"
        if v == "unverifiable":
            return "unverifiable"
        if cid == head:
            return "headline"
        return "doubtful" if audit[cid]["p_wrong"] >= doubt_threshold else "frame"

    by_stratum = {}
    for c in claims:
        by_stratum.setdefault(stratum(c["id"]), []).append(c["id"])
    rows = [{"id": cid, "stratum": s, "weight": 1.0, "frame_size": "", "sample_size": ""}
            for s in CENSUS for cid in by_stratum.get(s, [])]
    frame = sorted(by_stratum.get("frame", []))
    if frame:
        n = min(len(frame), max(1, min_sample, round(fraction * len(frame))))
        picked = random.Random(seed).sample(frame, n)
        rows += [{"id": cid, "stratum": "sample", "weight": len(frame) / n, "frame_size": len(frame), "sample_size": n}
                 for cid in sorted(picked)]
    return rows, []


def sheet_rows(rows, claims, seed):
    by_id = {c["id"]: c for c in claims}
    order = [r["id"] for r in rows]
    random.Random(seed + 1).shuffle(order)  # the row order must not give away the stratum
    return [{"id": cid, "text": by_id[cid]["text"], "value": "" if by_id[cid]["value"] is None else by_id[cid]["value"],
             "unit": by_id[cid]["unit"], "script": by_id[cid]["script"], "file": by_id[cid]["file"],
             "truth": "", "error_type": "", "note": ""} for cid in order]


def check_sheet(path):
    """Return (filled, total, problems) for a truth sheet."""
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    problems, filled = [], 0
    for i, r in enumerate(rows, start=2):
        t = (r.get("truth") or "").strip()
        if not t:
            continue
        if t not in TRUTHS:
            problems.append(f"line {i} ({r['id']}): truth {t!r}, expected right, wrong or unknown")
            continue
        filled += 1
        if t == "wrong" and not (r.get("error_type") or "").strip():
            problems.append(f"line {i} ({r['id']}): wrong without error_type")
        if t == "unknown" and not (r.get("note") or "").strip():
            problems.append(f"line {i} ({r['id']}): unknown without a note saying why")
    return filled, len(rows), problems


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def sample(root, claims_path, audit_path, run, seed, headline_key, fraction, out_dir, doubt_threshold=0.3, min_sample=1,
           log=print):
    claims, problems = check_file(claims_path, root)
    if problems:
        log(f"{len(problems)} problem(s) in {claims_path}: fix them first (pilot/check_claims.py)")
        return 1
    claims = [c for c in claims if c["run"] == run]
    if seed is None:
        log("no seed: write 'seed: <number>' in pilot/prereg.md (or pass --seed before the pre-registration exists)")
        return 1
    if not headline_key:
        log("no headline key: no claim is checked as the headline (write 'headline_key: <key>' in pilot/prereg.md)")
    sheet, strata = out_dir / "truth.csv", out_dir / "truth_strata.csv"
    if sheet.exists() and check_sheet(sheet)[0] > 0:
        log(f"{sheet} already has truths filled in: not overwritten (move it away to draw again)")
        return 1
    rows, problems = draw(claims, read_audit(audit_path, run), headline_key, seed, fraction, doubt_threshold, min_sample)
    for p in problems:
        log(p)
    if problems:
        return 1
    write_csv(strata, STRATA_FIELDS, rows)
    write_csv(sheet, SHEET_FIELDS, sheet_rows(rows, claims, seed))
    counts = {s: sum(r["stratum"] == s for r in rows) for s in (*CENSUS, "sample")}
    frame = next((r["frame_size"] for r in rows if r["stratum"] == "sample"), 0)
    log(f"run {run}, seed {seed}: {len(rows)} claim(s) to check by hand ("
        + ", ".join(f"{counts[s]} {s}" for s in CENSUS) + f", {counts['sample']} sampled out of {frame} agreements)")
    log(f"fill truth (right / wrong / unknown), error_type ({', '.join(ERROR_TYPES)}) and note in {sheet}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--claims", default="results/claims.jsonl")
    ap.add_argument("--audit", default="pilot/audit.jsonl")
    ap.add_argument("--run", default="main")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--headline")
    ap.add_argument("--fraction", type=float, default=0.2)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    out_dir = root / "pilot"
    if args.check:
        filled, total, problems = check_sheet(out_dir / "truth.csv")
        for p in problems:
            print(p)
        print(f"{filled}/{total} truths filled, {len(problems)} problem(s)")
        return 1 if problems else 0
    if not 0 < args.fraction <= 1:
        ap.error("--fraction must be in (0, 1]")
    prereg = out_dir / "prereg.md"
    text = prereg.read_text(encoding="utf-8") if prereg.exists() else ""
    seed, headline = _parse_prereg(text)
    doubt = prereg_params(text).get("doubt_threshold", "")
    doubt = float(doubt) if re.fullmatch(r"0?\.\d+|[01](\.0*)?", doubt) else 0.3
    min_sample = prereg_params(text).get("min_sample", "")
    min_sample = int(min_sample) if min_sample.isdigit() else 10
    for name, given, declared in (("seed", args.seed, seed), ("headline", args.headline, headline)):
        if given is not None and declared is not None and given != declared:
            ap.error(f"--{name} {given} differs from the pre-registration ({declared}): the draw is fixed there")
    seed = args.seed if args.seed is not None else seed
    headline = args.headline or headline
    return sample(root, root / args.claims, root / args.audit, args.run, seed, headline, args.fraction, out_dir, doubt,
                  min_sample)


if __name__ == "__main__":
    sys.exit(main())
