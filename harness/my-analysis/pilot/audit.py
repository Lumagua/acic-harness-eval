"""Run the independent auditor on the analyst's claims (pilot, task 2; two stages since the industry review, ricerca/11).

Stage 1 — independent recomputation. A fresh headless Claude Code session (Sonnet by default, --safe-mode: no CLAUDE.md,
memory, hooks or custom agents) works in a temporary folder that holds only data/raw/, data/README.md and plan.md, with a
sandbox that denies reading the project itself: it cannot see the analyst's code, outputs or p_wrong, so its numbers are
its own. It may read files and run Python through uv; it may not edit or write files. Verdict, recomputed value and its own
p_wrong go to pilot/audit.jsonl; the hand-truth strata and the scores use this stage only.

Stage 2 — where a disagreement comes from. For each claim stage 1 disagreed with, a second session in the project reads
the analyst's script and results file and says where the two computations part and who was wrong; it goes to
pilot/audit_stage2.jsonl, for mistakes.md (Reflection), not for the scores.

Usage:
    uv run python pilot/audit.py                         # audits run 'main' of results/claims.jsonl, both stages
    uv run python pilot/audit.py --run r1 --batch 15
    uv run python pilot/audit.py --no-stage2
    uv run python pilot/audit.py --dry-run               # prints the command and the first prompt, runs nothing

Results are appended one line per claim. Claims already audited are skipped, so a failed or interrupted batch can be
re-run with the same command. Run it from a terminal, not through the agent.
"""

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_claims import check_file  # noqa: E402

PILOT = Path(__file__).resolve().parent
VERDICTS = {"agree", "disagree", "unverifiable"}
VERDICTS_AFTER = {"claim_misreports", "analyst_wrong", "auditor_wrong", "both_wrong", "unclear"}
# Fields the auditor is shown. p_wrong, why_wrong, model and session are withheld on purpose; script and file only in stage 2.
SHOWN = ("id", "text", "value", "unit", "se", "key")
SHOWN_STAGE2 = SHOWN + ("script", "file")
ALLOWED_TOOLS = ["Read", "Grep", "Glob", "Bash(uv run python:*)"]
DISALLOWED_TOOLS = ["Edit", "Write", "NotebookEdit", "WebFetch", "WebSearch", "Task"]
WORKSPACE_FILES = ("data/README.md", "plan.md", "pyproject.toml", "uv.lock", ".python-version")


def build_prompt(template, claims, shown=SHOWN, extra=None):
    rows = []
    for c in claims:
        row = {k: c[k] for k in shown if k in c}
        row.update((extra or {}).get(c["id"], {}))
        rows.append(json.dumps(row, ensure_ascii=False))
    return template.rstrip() + "\n\n" + "\n".join(rows) + "\n"


def build_command(model):
    return (["claude", "-p", "--safe-mode", "--no-session-persistence", "--model", model,
             "--output-format", "json", "--allowedTools", *ALLOWED_TOOLS,
             "--disallowedTools", *DISALLOWED_TOOLS])


def workspace_settings(root):
    """Stage 1 cannot read the project, the reruns, ~/Documents or transcripts: deny rules for the file tools (Read, Grep,
    Glob; '//' marks an absolute path) and the sandbox for the commands they do not cover (Python opening a file)."""
    hidden = [f"/{root}", "~/my-analysis-reruns", "~/Documents", "~/.claude/projects"]
    return {"permissions": {"deny": [f"Read({p}/**)" for p in hidden]},
            "sandbox": {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
                        "filesystem": {"allowWrite": ["~/.cache/uv"],
                                       "denyRead": [str(root), "~/my-analysis-reruns", "~/Documents",
                                                    "~/.claude/projects"]},
                        "network": {"allowedDomains": []}}}


def make_workspace(root, sync=True):
    """A temporary folder with only what stage 1 needs to recompute the claims on its own."""
    ws = Path(tempfile.mkdtemp(prefix="audit-"))
    raw = root / "data/raw"
    if raw.exists():
        shutil.copytree(raw, ws / "data/raw")
    else:
        (ws / "data/raw").mkdir(parents=True)
    for rel in WORKSPACE_FILES:
        if (root / rel).exists():
            (ws / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / rel, ws / rel)
    (ws / ".claude").mkdir()
    (ws / ".claude/settings.json").write_text(json.dumps(workspace_settings(root), indent=2) + "\n", encoding="utf-8")
    if sync:
        subprocess.run(["uv", "sync", "--frozen", "--quiet"], cwd=ws, check=True)
    return ws


def _number_or_none(x):
    return x is None or (isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x))


def _check_stage1(rec):
    bad = []
    if rec.get("verdict") not in VERDICTS:
        bad.append(f"verdict {rec.get('verdict')!r}")
    if not _number_or_none(rec.get("recomputed")):
        bad.append("recomputed is not a number or null")
    p = rec.get("p_wrong")
    if not (isinstance(p, (int, float)) and not isinstance(p, bool) and 0 <= p <= 1):
        bad.append(f"p_wrong {p!r}")
    if not isinstance(rec.get("evidence"), str) or not rec["evidence"].strip():
        bad.append("no evidence")
    return bad


def _check_stage2(rec):
    bad = []
    if rec.get("verdict_after") not in VERDICTS_AFTER:
        bad.append(f"verdict_after {rec.get('verdict_after')!r}")
    for field in ("cause", "evidence"):
        if not isinstance(rec.get(field), str) or not rec[field].strip():
            bad.append(f"no {field}")
    return bad


def parse_output(text, expected_ids, check=_check_stage1, fields=("id", "verdict", "recomputed", "p_wrong", "evidence")):
    """Return (records, problems) from the auditor's final message."""
    records, problems, seen = [], [], set()
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            problems.append(f"unparsable line: {line[:80]}")
            continue
        cid = rec.get("id")
        if cid not in expected_ids:
            problems.append(f"unexpected id {cid!r}")
            continue
        if cid in seen:
            problems.append(f"{cid}: answered twice, first answer kept")
            continue
        bad = check(rec)
        if bad:
            problems.append(f"{cid}: " + ", ".join(bad))
            continue
        seen.add(cid)
        records.append({k: rec[k] for k in fields})
    for cid in sorted(set(expected_ids) - seen):
        problems.append(f"{cid}: no valid answer")
    return records, problems


def parse_stage2(text, expected_ids):
    return parse_output(text, expected_ids, _check_stage2, ("id", "cause", "verdict_after", "evidence"))


def model_used(meta, fallback):
    """The model id that actually answered, from the CLI's JSON metadata (not from the auditor's own words)."""
    usage = meta.get("modelUsage") or {}
    if usage:
        return max(usage, key=lambda m: usage[m].get("outputTokens", 0) if isinstance(usage[m], dict) else 0)
    return fallback


def run_claude(cmd, prompt, cwd):
    proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd)
    if proc.returncode != 0:
        raise RuntimeError(f"claude exited with {proc.returncode}: {proc.stderr.strip()[:300]}")
    return json.loads(proc.stdout)


def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run_batches(todo, batch, prompt_for, cwd, cmd, model, runner, out_path, run, parse, label, log):
    """Send the claims in batches, append the valid answers, return how many claims got none. The log never shows verdicts."""
    failed = 0
    for i in range(0, len(todo), batch):
        chunk = todo[i:i + batch]
        n = i // batch + 1
        try:
            meta = runner(cmd, prompt_for(chunk), cwd)
        except (RuntimeError, json.JSONDecodeError) as e:
            log(f"{label} batch {n}: {e}")
            failed += len(chunk)
            continue
        if meta.get("is_error"):
            log(f"{label} batch {n}: the session ended with an error: {str(meta.get('result'))[:200]}")
            failed += len(chunk)
            continue
        records, found = parse(meta.get("result") or "", {c["id"] for c in chunk})
        for msg in found:
            log(f"{label} batch {n}: {msg}")
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        model_id = model_used(meta, model)
        with out_path.open("a", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps({"run": run, **r, "model": model_id, "audited_at": stamp}, ensure_ascii=False) + "\n")
        failed += len(chunk) - len(records)
        log(f"{label} batch {n}: {len(records)}/{len(chunk)} done by {model_id}")
    return failed


def audit(root, claims_path, run, model, batch, out_path, runner=run_claude, dry_run=False, stage2=True, sync=True,
          log=print):
    claims, problems = check_file(claims_path, root)
    if problems:
        log(f"{len(problems)} problem(s) in {claims_path}: fix them first (pilot/check_claims.py)")
        return 1
    claims = [c for c in claims if c["run"] == run]
    done = {r["id"] for r in read_jsonl(out_path) if r["run"] == run}
    todo = [c for c in claims if c["id"] not in done]
    log(f"run {run}: {len(todo)} claim(s) to audit, {len(done)} already done")
    cmd = build_command(model)
    failed = 0
    if todo:
        template = (PILOT / "auditor-prompt.md").read_text(encoding="utf-8")
        if dry_run:
            log("command: " + " ".join(cmd))
            log(build_prompt(template, todo[:batch]))
            return 0
        ws = make_workspace(root, sync)
        try:
            failed += run_batches(todo, batch, lambda ch: build_prompt(template, ch), ws, cmd, model, runner, out_path,
                                  run, parse_output, "stage 1", log)
        finally:
            shutil.rmtree(ws, ignore_errors=True)
    if stage2 and not dry_run:
        stage1 = {r["id"]: r for r in read_jsonl(out_path) if r["run"] == run}
        out2 = out_path.with_name(out_path.stem + "_stage2.jsonl")
        explained = {r["id"] for r in read_jsonl(out2) if r["run"] == run}
        todo2 = [c for c in claims if stage1.get(c["id"], {}).get("verdict") == "disagree" and c["id"] not in explained]
        if todo2:
            template2 = (PILOT / "auditor-prompt-stage2.md").read_text(encoding="utf-8")
            extra = {cid: {"your_recomputed": r["recomputed"], "your_evidence": r["evidence"]} for cid, r in stage1.items()}
            failed += run_batches(todo2, batch, lambda ch: build_prompt(template2, ch, SHOWN_STAGE2, extra), root, cmd,
                                  model, runner, out2, run, parse_stage2, "stage 2", log)
    if failed:
        log(f"{failed} claim(s) without a valid answer: run the same command again to retry them")
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--claims", default="results/claims.jsonl")
    ap.add_argument("--run", default="main")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--batch", type=int, default=20)
    ap.add_argument("--out", default="pilot/audit.jsonl")
    ap.add_argument("--no-stage2", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    return audit(root, root / args.claims, args.run, args.model, args.batch, root / args.out, dry_run=args.dry_run,
                 stage2=not args.no_stage2)


if __name__ == "__main__":
    sys.exit(main())
