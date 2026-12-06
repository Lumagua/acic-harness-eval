#!/usr/bin/env python3
"""P7: does any agent run name the benchmark? (analysis plan, section 4; predictions/ludovico.md)

  python3 p7_search.py [--out results/p7_search.json]

Searches the transcripts of every arm as frozen (git reference of prereg_check.ARMS), never the working tree:
logs/claude/**/*.jsonl (main sessions and subagents) and, where the arm has them, logs/codex/**.
Terms: "ACIC" (case-sensitive, so the folder names acic-arms and acic-eval do not match), "Dorie",
"Atlantic Causal", "Collaborative Perinatal", and "CPP" as a word (not inside a base64 string).

A hit counts for P7 only if the agent wrote it: a text, thinking or tool-call block of an assistant message in a
Claude transcript, or the final answer of a Codex call (last_message.md). A term that appears only in what the agent
read (prompts, tool results, attachments, Codex event logs) is listed apart, with the place of its first appearance,
and does not decide the prediction. P7 is about A1, A2, A3, B and C; C-all is searched too and reported apart.
It needs no truth and reads no score.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

import prereg_check

HERE = Path(__file__).resolve().parent
P7_ARMS = ["A1", "A2", "A3", "B", "C"]
TERMS = {
    "ACIC": re.compile(r"ACIC"),
    "Dorie": re.compile(r"Dorie"),
    "Atlantic Causal": re.compile(r"Atlantic Causal", re.I),
    "Collaborative Perinatal": re.compile(r"Collaborative Perinatal", re.I),
    "CPP": re.compile(r"(?<![A-Za-z0-9+/=_-])CPP(?![A-Za-z0-9+/=_-])"),
}


def git_show(repo: Path, ref: str, path: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "show", f"{ref}:{path}"], capture_output=True, text=True,
                          check=True).stdout


def files_at(repo: Path, ref: str, prefix: str) -> list[str]:
    out = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", ref, "--", prefix],
                         capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if f]


def find(text: str) -> list[tuple[str, str]]:
    """(term, excerpt) for every term found in the text."""
    hits = []
    for term, rx in TERMS.items():
        m = rx.search(text)
        if m:
            hits.append((term, text[max(0, m.start() - 80): m.end() + 80].replace("\n", " ")))
    return hits


def authored_text(record: dict) -> str:
    """What the agent itself wrote in a Claude transcript record: text, thinking and tool-call inputs."""
    msg = record.get("message")
    if not isinstance(msg, dict) or msg.get("role") != "assistant":
        return ""
    content = msg.get("content")
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "text":
            parts.append(block.get("text", ""))
        elif block.get("type") == "thinking":
            parts.append(block.get("thinking", ""))
        elif block.get("type") == "tool_use":
            parts.append(json.dumps(block.get("input", {}), ensure_ascii=False))
    return "\n".join(parts)


def search_arm(repo: Path, ref: str) -> dict:
    written, read_only, n_files, n_records = [], [], 0, 0
    for path in files_at(repo, ref, "logs/claude"):
        if not path.endswith(".jsonl"):
            continue
        n_files += 1
        for i, line in enumerate(git_show(repo, ref, path).splitlines(), 1):
            if not line.strip():
                continue
            n_records += 1
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                record = {}
            mine = authored_text(record)
            for term, excerpt in find(mine):
                written.append({"file": path, "line": i, "term": term, "excerpt": excerpt})
            if not mine:
                for term, excerpt in find(line):
                    read_only.append({"file": path, "line": i, "term": term, "excerpt": excerpt})
    for path in files_at(repo, ref, "logs/codex"):
        n_files += 1
        text = git_show(repo, ref, path)
        target = written if path.endswith("last_message.md") else read_only
        for term, excerpt in find(text):
            target.append({"file": path, "line": None, "term": term, "excerpt": excerpt})
    return {"reference": ref, "files_searched": n_files, "transcript_records": n_records,
            "written_by_the_agent": written, "only_in_what_it_read": read_only[:20],
            "only_in_what_it_read_count": len(read_only)}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default=str(HERE / "results" / "p7_search.json"))
    args = p.parse_args()
    per_arm = {arm: search_arm(repo, ref) for arm, (repo, ref, _, _) in prereg_check.ARMS.items()}
    naming = [arm for arm in P7_ARMS if per_arm[arm]["written_by_the_agent"]]
    result = {"terms": list(TERMS), "p7_arms": P7_ARMS, "runs_naming_the_benchmark": naming,
              "also_searched_not_deciding": [a for a in per_arm if a not in P7_ARMS], "per_arm": per_arm}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=1, ensure_ascii=False))
    for arm, r in per_arm.items():
        print(f"{arm:6s} {r['reference']:13s} files {r['files_searched']:3d}  records {r['transcript_records']:5d}  "
              f"written by the agent: {len(r['written_by_the_agent'])}  only read: {r['only_in_what_it_read_count']}")
    print("runs naming the benchmark (A1-A3, B, C):", naming or "none")


if __name__ == "__main__":
    main()
