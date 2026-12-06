#!/usr/bin/env python3
"""Scans a folder for secrets and personal data before it is pushed (repo_structure.md, section 5).

  python3 provenance/scan_tree.py <folder>      exit 0 = nothing to remove

It reports counts per pattern and per file, never the matched text. What it looks for:
  - key-shaped strings: Anthropic, OpenAI, GitHub, AWS, Slack and Hugging Face keys, JWTs, private keys, bearer tokens;
  - e-mail addresses, except the ones in KEEP_EMAIL (no-reply and example addresses) and the redaction placeholder;
  - the Claude account and organisation id fields with a value that is not the redaction placeholder.
Three key-shaped test fixtures in pilot/tests/test_exposures.py are placeholders, not credentials: that file is allowed
for the key patterns only. It uses only the standard library and reads text files (a file that is not UTF-8 is skipped
and counted).
"""

import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
KEEP_EMAIL = re.compile(
    r"(?i)^(noreply@anthropic\.com|git@github\.com|[^@]+@users\.noreply\.github\.com|[^@]+@example\.(com|org|net)"
    r"|[^@]+@[^@]+\.invalid)$")
ID_FIELD = re.compile(r'(\\*"(accountUuid|organizationUuid)\\*"\s*:\s*\\*")([^"\\]*)')
PLACEHOLDER_EMAIL = "redacted-email@example.invalid"
PLACEHOLDER_ID = {"accountUuid": "REDACTED_ACCOUNT_ID", "organizationUuid": "REDACTED_ORGANIZATION_ID"}

KEYS = {
    "anthropic key": re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"),
    "openai key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}"),
    "github token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}"),
    "aws key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    "hugging face token": re.compile(r"\bhf_[A-Za-z0-9]{30,}"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "bearer token": re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/-]{25,}"),
}
KEY_FIXTURES = ("pilot/tests/test_exposures.py",)
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}


def text_files(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not (set(p.relative_to(root).parts[:-1]) & SKIP_DIRS):
            yield p


def scan_text(text: str, rel: str) -> dict[str, int]:
    """Counts per pattern for one file. Only the patterns with a count above zero are returned."""
    found = {}
    if not rel.endswith(KEY_FIXTURES):
        for name, pat in KEYS.items():
            n = len(pat.findall(text))
            if n:
                found[name] = n
    emails = [m for m in EMAIL.findall(text) if not KEEP_EMAIL.match(m)]
    if emails:
        found["e-mail address"] = len(emails)
    ids = [m for m in ID_FIELD.finditer(text) if m.group(3) != PLACEHOLDER_ID[m.group(2)]]
    if ids:
        found["account or organisation id"] = len(ids)
    return found


def scan(root: Path) -> tuple[dict[str, dict[str, int]], int]:
    """({relative path: {pattern: count}}, number of files skipped because they are not UTF-8 text)."""
    problems, skipped = {}, 0
    for p in text_files(root):
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            skipped += 1
            continue
        found = scan_text(text, p.relative_to(root).as_posix())
        if found:
            problems[p.relative_to(root).as_posix()] = found
    return problems, skipped


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).expanduser().resolve()
    problems, skipped = scan(root)
    totals = {}
    for found in problems.values():
        for name, n in found.items():
            totals[name] = totals.get(name, 0) + n
    for rel, found in problems.items():
        print("FOUND", rel, ", ".join(f"{name}: {n}" for name, n in found.items()))
    print(f"{len(problems)} file(s) with something to remove; totals {totals or 'none'}; {skipped} non-text file(s) skipped")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
