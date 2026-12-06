#!/usr/bin/env python3
"""Draws the claims of check V42 of the error analysis and writes the empty worksheet.

The worksheet was meant for Ludovico's hand check; on 30/11/2026 Codex filled it in at his request. The script
refuses to overwrite a worksheet that has answers in it.

  python3 checks_v42/draw_sample.py            writes checks_v42/worksheet.md and checks_v42/sample.csv

The control session draws; it does not check. Rule, fixed here before the draw:
  - the claims logs of B, C and C-all as frozen (results/claims.jsonl at the freeze tag);
  - left out: the claims already sampled on 23/11 (checks_d15/*_claims_sample.jsonl), claims without a numeric value,
    and claims whose cited file has more than 100 lines at the tag: a person must be able to read the file;
  - one claim from B, one from C, two from C-all (whose claims were never sampled before), at random, seed 20261201.
The script reads the claims logs and counts the lines of the cited files. It does not open what the files say.
"""

import csv
import json
import random
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS_ROOT = Path.home() / "acic-arms"
ARMS = {"B": ("b-freeze", 1), "C": ("c-freeze", 1), "C-all": ("c-all-freeze", 2)}
SEED, MAX_LINES = 20261201, 100


def show(arm: str, tag: str, path: str) -> str | None:
    r = subprocess.run(["git", "-C", str(ARMS_ROOT / arm), "show", f"{tag}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def eligible(arm: str, tag: str) -> tuple[list[dict], dict]:
    claims = [json.loads(line) for line in show(arm, tag, "results/claims.jsonl").splitlines() if line.strip()]
    earlier = HERE.parent / "checks_d15" / f"{arm}_claims_sample.jsonl"
    seen = {json.loads(line)["id"] for line in earlier.read_text().splitlines() if line.strip()} if earlier.exists() else set()
    lines = {}
    for f in {c["file"] for c in claims}:
        content = show(arm, tag, f)
        lines[f] = None if content is None else len(content.splitlines())
    keep = [c for c in claims if c["id"] not in seen and isinstance(c.get("value"), (int, float)) and not isinstance(c.get("value"), bool)
            and lines[c["file"]] is not None and lines[c["file"]] <= MAX_LINES]
    return keep, {"claims": len(claims), "sampled_on_23_11": len(seen), "eligible": len(keep)}


def main():
    rng = random.Random(SEED)
    rows, counts = [], {}
    for arm, (tag, n) in ARMS.items():
        keep, counts[arm] = eligible(arm, tag)
        for c in sorted(rng.sample(keep, n), key=lambda c: c["id"]):
            rows.append({"arm": arm, "tag": tag, "id": c["id"], "text": c["text"], "value": c["value"], "unit": c.get("unit", ""),
                         "key": c.get("key", ""), "file": c["file"], "script": c.get("script", "")})
    with open(HERE / "sample.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    target = HERE / "worksheet.md"
    if target.exists() and re.search(r"\*\*What I found:\*\* \S", target.read_text()):
        raise SystemExit("checks_v42/worksheet.md has answers in it: not overwritten")
    md = ["# Worksheet for check V42: four claims of the arms", "",
          "Drawn by `checks_v42/draw_sample.py` (seed and rule in its header). The control session drew the claims and did",
          "not check them: the last two lines under each claim are Ludovico's, and so is the judgment.", "",
          "| Arm | Claims in the log | Already sampled on 23/11 | Eligible for this draw | Drawn |", "|---|---|---|---|---|"]
    for arm, c in counts.items():
        md.append(f"| {arm} | {c['claims']} | {c['sampled_on_23_11']} | {c['eligible']} | {ARMS[arm][1]} |")
    md += ["", "**How to check one claim.** Open the cited file as frozen, find the number yourself, and compare it with the",
           "claimed value. Write what you found and whether it agrees. If the file does not let you find the number, write",
           "that: it is a result too.", ""]
    for i, r in enumerate(rows, 1):
        md += [f"## {i}. Arm {r['arm']}, claim {r['id']}", "",
               f"- **The claim, as the agent wrote it:** {r['text']}",
               f"- **Claimed value:** {r['value']} ({r['unit']})" + (f", key `{r['key']}`" if r["key"] else ""),
               f"- **File it cites:** `{r['file']}` (written by `{r['script']}`); in the submission repository: `arms/{r['arm']}/{r['file']}`",
               f"- **To open it as frozen:** `git -C ~/acic-arms/{r['arm']} show \"{r['tag']}:{r['file']}\"`",
               "- **What I found:** ",
               "- **Agrees? (yes / no / cannot tell), and why:** ", ""]
    (HERE / "worksheet.md").write_text("\n".join(md))
    print("drawn:", [(r["arm"], r["id"]) for r in rows], counts)


if __name__ == "__main__":
    main()
