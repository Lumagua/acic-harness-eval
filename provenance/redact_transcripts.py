#!/usr/bin/env python3
"""Replaces the e-mail address and the Claude account and organisation ids in copied logs (repo_structure.md, decision 10).

  python3 provenance/redact_transcripts.py <log.csv> <folder> [<folder> ...]

It edits the files of the given folders in place, so it is run on the copies inside the submission repository, never
on an arm or on acic-eval. For every file it changes it writes one row of <log.csv>: the path and the number of
replacements of each kind. No replaced value is written anywhere.

What is replaced:
  - every e-mail address that is not a no-reply or example address (KEEP_EMAIL in scan_tree.py);
  - the values of the fields accountUuid and organizationUuid, and every other occurrence of those same values in any
    file of the given folders (the values are collected in a first pass and kept in memory only).
The user name in paths and the first name stay (decision 10). After the redaction a transcript no longer hashes to its
freeze tag; answers, code and results are not touched. Standard library only; a file that is not UTF-8 is left as it is.
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan_tree import EMAIL, ID_FIELD, KEEP_EMAIL, PLACEHOLDER_EMAIL, PLACEHOLDER_ID, text_files  # noqa: E402


def read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def collect_ids(folders: list[Path]) -> dict[str, str]:
    """{id value: field name} for every value of the two id fields found in the folders."""
    values = {}
    for folder in folders:
        for p in text_files(folder):
            text = read(p)
            if text is None:
                continue
            for m in ID_FIELD.finditer(text):
                if m.group(3) and m.group(3) != PLACEHOLDER_ID[m.group(2)]:
                    values[m.group(3)] = m.group(2)
    return values


def redact_text(text: str, ids: dict[str, str]) -> tuple[str, dict[str, int]]:
    counts = {"emails": 0, "account_ids": 0, "organization_ids": 0}
    for value, field in ids.items():
        n = text.count(value)
        if n:
            text = text.replace(value, PLACEHOLDER_ID[field])
            counts["account_ids" if field == "accountUuid" else "organization_ids"] += n

    def email(m):
        if KEEP_EMAIL.match(m.group(0)):
            return m.group(0)
        counts["emails"] += 1
        return PLACEHOLDER_EMAIL

    return EMAIL.sub(email, text), counts


def redact(folders: list[Path], log_path: Path, base: Path | None = None) -> dict:
    """Redacts the folders in place and writes the log. Returns totals, with the number of distinct values replaced."""
    ids = collect_ids(folders)
    distinct_emails, rows = set(), []
    for folder in folders:
        for p in text_files(folder):
            text = read(p)
            if text is None:
                continue
            distinct_emails.update(m for m in EMAIL.findall(text) if not KEEP_EMAIL.match(m))
            new, counts = redact_text(text, ids)
            if new != text:
                p.write_text(new, encoding="utf-8")
                rel = p.relative_to(base).as_posix() if base else p.as_posix()
                rows.append({"file": rel, **counts})
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "emails", "account_ids", "organization_ids"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["file"]))
    return {"files_changed": len(rows), "emails": sum(r["emails"] for r in rows),
            "account_ids": sum(r["account_ids"] for r in rows),
            "organization_ids": sum(r["organization_ids"] for r in rows),
            "distinct_emails": len(distinct_emails), "distinct_ids": len(ids)}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    log_path = Path(sys.argv[1]).expanduser()
    folders = [Path(a).expanduser().resolve() for a in sys.argv[2:]]
    missing = [str(f) for f in folders if not f.is_dir()]
    if missing:
        sys.exit(f"not a folder: {', '.join(missing)}")
    print(redact(folders, log_path))


if __name__ == "__main__":
    main()
