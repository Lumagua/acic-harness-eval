#!/usr/bin/env python3
"""Give a freshly made arm C its spec and its interventions log (spec decision 8, task T11).

  python3 make_arm.py C && python3 setup_arm_C.py [~/acic-arms/C]
  python3 make_arm.py C-all && python3 setup_arm_C.py ~/acic-arms/C-all --review ~/acic-arms/C/logs/codex/<astra-spec run>

--review copies an earlier blind review of this same spec into logs/codex/ (arm C-all reuses C's, 19/11), after
checking that the spec and TASK.md written here are byte for byte the files that review was given (its manifest).

The spec is B's approved spec read from B's tag b-freeze (unchanged since approval, checked against its sha256 below),
followed by the amendments in arm_C_amendments/*.md, in name order, under one heading. Each amendment gets a `setup` row
in logs/interventions.md. Refuses an arm that already has a spec or any commit after its starting state, and any
amendment that names the benchmark (remedy R1).
"""

import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from make_arm import BENCHMARK_NAMES

HERE = Path(__file__).resolve().parent
B = Path.home() / "acic-arms" / "B"
SPEC = "docs/specs/2026-11-17-satt-aipw-design.md"
# sha256 of B's spec at b-freeze; the same at the approval commit 6c0736a (checked 18/11).
SPEC_SHA256 = "0d0222a32355e1d64bb42e0b69b3c8c3df0fef4c068576928f9f84d33c7075f7"

LOG_HEAD = """# Interventions log — arm C

Every time Ludovico acts on arm C goes here, one row each, written when it happens (spec, decision 8). The report uses
it for the number of interventions and Ludovico's time per arm.

**Types**
- `answer`: a reply to a question the harness asked (a build or audit step).
- `approval`: a go-ahead the harness asked for (a stage, a fix).
- `correction`: direction Ludovico gave without being asked (a different method, a fix, "stop", "redo").
- `edit`: a file Ludovico changed by hand.
- `exposure`: something from outside C that Ludovico saw and that may change C: another arm's code, reports or
  transcripts, any score, the paper. Write it down even if it seems harmless.
- `review`: a decision on a finding of the outside reviews (which to apply, which to leave).
- `setup`: a change to the arm before the analysis begins. It is recorded, not counted.

**Time:** local time, `HH:MM`. Write down the minutes of Ludovico's own work, not the agent's computing time.

| Date | Start | End | Min | Phase | Type | What | Why |
|---|---|---|---|---|---|---|---|
| 18/11 | — | — | 0 | start | setup | approved spec copied unchanged into `docs/specs/` | the build starts from it |
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("arm", nargs="?", default=str(Path.home() / "acic-arms" / "C"))
    ap.add_argument("--review")
    ap.add_argument("--row", action="append", default=[], help="extra `setup` row: 'what|why' (Ludovico's decision)")
    a = ap.parse_args()
    if any(BENCHMARK_NAMES.search(r) for r in a.row):
        raise SystemExit("a --row names the benchmark")
    arm = Path(a.arm).expanduser().resolve()
    if (arm / SPEC).exists():
        raise SystemExit(f"{arm / SPEC} exists already")
    commits = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=arm, capture_output=True, text=True,
                             check=True).stdout.strip()
    if commits != "1":
        raise SystemExit(f"{arm} has {commits} commits: it is not a fresh arm")
    spec = subprocess.run(["git", "show", f"b-freeze:{SPEC}"], cwd=B, capture_output=True, check=True).stdout
    if hashlib.sha256(spec).hexdigest() != SPEC_SHA256:
        raise SystemExit("B's spec at b-freeze is not the one this script was written for")
    amendments = sorted((HERE / "arm_C_amendments").glob("*.md"))
    texts = [p.read_text(encoding="utf-8") for p in amendments]
    for p, t in zip(amendments, texts):
        if BENCHMARK_NAMES.search(t):
            raise SystemExit(f"{p} names the benchmark")
    out = spec.decode("utf-8").rstrip("\n") + "\n"
    rows = ""
    if texts:
        out += "\n## Amendments before the build\n\n" + "\n".join(t.rstrip("\n") + "\n" for t in texts)
        for t in texts:
            title = t.splitlines()[0].lstrip("# ").strip()
            rows += f"| 18/11 | — | — | 0 | start | setup | spec: {title} | Ludovico's decision before the build |\n"
    (arm / SPEC).parent.mkdir(parents=True, exist_ok=True)
    (arm / SPEC).write_text(out, encoding="utf-8")
    (arm / "logs").mkdir(exist_ok=True)
    today = datetime.now().strftime("%d/%m")
    head = LOG_HEAD.replace("# Interventions log — arm C", f"# Interventions log — arm {arm.name}")
    head = head.replace("| 18/11 | — | — | 0 | start | setup | approved", f"| {today} | — | — | 0 | start | setup | approved")
    if a.review:
        rows += (f"| {today} | — | — | 0 | start | setup | outside blind review of this spec copied from an earlier run "
                 f"into `logs/codex/{Path(a.review).name}/` (same spec and TASK.md, checked by sha256) | "
                 f"Ludovico's decision: the review is reused, not rerun |\n")
    for r in a.row:
        what, why = r.split("|", 1)
        rows += f"| {today} | — | — | 0 | start | setup | {what.strip()} | {why.strip()} |\n"
    
    (arm / "logs" / "interventions.md").write_text(head + rows, encoding="utf-8")
    add = [SPEC, "logs/interventions.md"]
    if a.review:
        review = Path(a.review).expanduser().resolve()
        given = json.loads((review / "manifest.json").read_text())["files_given"]
        for rel in (SPEC, "TASK.md"):
            if given.get(rel) != hashlib.sha256((arm / rel).read_bytes()).hexdigest():
                shutil.rmtree(arm / "docs")
                raise SystemExit(f"{rel} differs from the file the review in {review} was given: not copied")
        # Only the review and its prompt: the manifest and the rollout hold paths of the arm the review was run for.
        (arm / "logs" / "codex" / review.name).mkdir(parents=True)
        for f in ("last_message.md", "prompt.md"):
            shutil.copy2(review / f, arm / "logs" / "codex" / review.name / f)
        add.append("logs/codex")
    subprocess.run(["git", "add", *add], cwd=arm, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "Spec (B's approved spec plus amendments) and interventions log",
                    "-m", "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"], cwd=arm, check=True)
    print(f"{arm / SPEC}: {len(amendments)} amendment(s)")


if __name__ == "__main__":
    main()
