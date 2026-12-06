#!/usr/bin/env python3
"""Tests of the scripts that build the submission repository (provenance/). Run: python3 test_provenance.py.

Everything runs on throwaway folders and throwaway git repositories: no arm, no answer, no truth is read.
The key-shaped strings below are assembled at run time, so this file holds nothing a secret scanner would flag.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "provenance"))
import build_repo  # noqa: E402
import redact_transcripts  # noqa: E402
import scan_tree  # noqa: E402

ADDRESS = "someone" + "@" + "personal-mail.it"
ACCOUNT, ORG = "11111111-aaaa-bbbb-cccc-000000000001", "22222222-aaaa-bbbb-cccc-000000000002"
FAKE_KEY = "sk-ant-" + "a1B2" * 8
FAKE_PEM = "-----BEGIN RSA " + "PRIVATE KEY-----"


def sh(*cmd, cwd):
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)


def make_logs(root: Path) -> Path:
    logs = root / "arms" / "X" / "logs"
    logs.mkdir(parents=True)
    plain = {"accountUuid": ACCOUNT, "organizationUuid": ORG, "text": f"commit by {ADDRESS}"}
    nested = {"content": json.dumps({"accountUuid": ACCOUNT, "note": "Co-Authored-By: Claude <noreply@anthropic.com>"})}
    (logs / "a.jsonl").write_text(json.dumps(plain) + "\n" + json.dumps(nested) + "\n")
    (logs / "b.txt").write_text(f"id seen elsewhere: {ACCOUNT}\nremote git@github.com:x/y.git\nreact@18.3.1 pat@example.com\n")
    (logs / "c.bin").write_bytes(b"\xff\xfe\x00binary" + ADDRESS.encode())
    (logs / "clean.md").write_text("nothing personal here\n")
    return logs


def test_redaction_replaces_values_everywhere_and_counts_them():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        logs = make_logs(root)
        totals = redact_transcripts.redact([logs], root / "log.csv", base=root)
        a, b = (logs / "a.jsonl").read_text(), (logs / "b.txt").read_text()
        assert ADDRESS not in a and ACCOUNT not in a and ORG not in a and ACCOUNT not in b
        assert "noreply@anthropic.com" in a and "git@github.com" in b and "pat@example.com" in b and "react@18.3.1" in b
        for line in a.splitlines():  # still valid JSON, the nested string too
            row = json.loads(line)
            if "content" in row:
                assert json.loads(row["content"])["accountUuid"] == "REDACTED_ACCOUNT_ID"
        assert totals == {"files_changed": 2, "emails": 1, "account_ids": 3, "organization_ids": 1,
                          "distinct_emails": 1, "distinct_ids": 2}, totals
        log = (root / "log.csv").read_text()
        assert "arms/X/logs/a.jsonl,1,2,1" in log and "arms/X/logs/b.txt,0,1,0" in log and "clean.md" not in log
        assert ADDRESS not in log and ACCOUNT not in log
        assert (logs / "c.bin").read_bytes().endswith(ADDRESS.encode())  # a binary file is left as it is


def test_redaction_twice_changes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        logs = make_logs(root)
        redact_transcripts.redact([logs], root / "log.csv", base=root)
        before = (logs / "a.jsonl").read_text()
        totals = redact_transcripts.redact([logs], root / "log2.csv", base=root)
        assert totals["files_changed"] == 0 and (logs / "a.jsonl").read_text() == before


def test_scan_finds_what_is_left_and_passes_after_redaction():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        logs = make_logs(root)
        (logs / "c.bin").unlink()
        problems, _ = scan_tree.scan(root)
        assert problems["arms/X/logs/a.jsonl"] == {"e-mail address": 1, "account or organisation id": 3}, problems
        assert "arms/X/logs/b.txt" not in problems  # a bare id value is found by the redaction, not by the scan
        redact_transcripts.redact([logs], root / "log.csv", base=root)
        assert scan_tree.scan(root)[0] == {}


def test_scan_flags_key_shapes_except_in_the_fixture_file():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "pilot" / "tests").mkdir(parents=True)
        (root / "pilot" / "tests" / "test_exposures.py").write_text(f'KEY = "{FAKE_KEY}"\n')
        (root / "notes.md").write_text(f"token {FAKE_KEY}\n{FAKE_PEM}\n")
        problems, _ = scan_tree.scan(root)
        assert problems == {"notes.md": {"anthropic key": 1, "private key": 1}}, problems


def make_arm(root: Path) -> Path:
    repo = root / "arm"
    for rel, text in {"answers/satt.csv": "id,estimate\n1,0.5\n", "src/run.py": "print(1)\n", "results/r.csv": "a\n1\n",
                      "data/derived/big.csv": "x\n" * 50, "scratch/kept.txt": "force-added\n",
                      ".gitignore": "scratch/\n"}.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text)
    (repo / "src" / "run.py").chmod(0o755)
    sh("git", "init", "-q", cwd=repo)
    sh("git", "add", "-A", cwd=repo)
    sh("git", "add", "-f", "scratch/kept.txt", cwd=repo)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "freeze", cwd=repo)
    sh("git", "tag", "x-freeze", cwd=repo)
    return repo


def test_export_drops_paths_and_tree_hashes_match_the_tag():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        repo, out = make_arm(root), root / "out"
        out.mkdir()
        sh("git", "init", "-q", cwd=out)
        build_repo.export(repo, "x-freeze", out / "arms" / "X", drop=["data/derived"])
        assert not (out / "arms" / "X" / "data" / "derived").exists()
        assert (out / "arms" / "X" / "scratch" / "kept.txt").exists()  # tracked although its own .gitignore ignores it
        for part in ("answers", "src", "results", "scratch"):
            frozen = build_repo.git(repo, "rev-parse", f"x-freeze:{part}")
            assert build_repo.tree_hash(out, f"arms/X/{part}") == frozen, part
        (out / "arms" / "X" / "answers" / "satt.csv").write_text("id,estimate\n1,0.6\n")
        assert build_repo.tree_hash(out, "arms/X/answers") != build_repo.git(repo, "rev-parse", "x-freeze:answers")


def test_export_keep_takes_only_the_named_folder():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        repo = make_arm(root)
        build_repo.export(repo, "x-freeze", root / "only", keep=["src"])
        assert sorted(p.name for p in (root / "only").iterdir()) == ["src"]


def test_a_folder_not_made_by_the_script_is_never_emptied():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "mine"
        out.mkdir()
        (out / "thesis.txt").write_text("keep me\n")
        for clean in (False, True):
            try:
                build_repo.prepare_out(out, clean)
            except SystemExit as e:
                assert "nothing touched" in str(e)
            else:
                raise AssertionError("prepare_out accepted a folder it did not make")
        assert (out / "thesis.txt").read_text() == "keep me\n"


def test_an_earlier_build_is_replaced_only_with_clean_and_its_git_is_kept():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "build"
        build_repo.prepare_out(out, clean=False)
        (out / "old.txt").write_text("old\n")
        try:
            build_repo.prepare_out(out, clean=False)
        except SystemExit as e:
            assert "--clean" in str(e)
        else:
            raise AssertionError("an earlier build was replaced without --clean")
        build_repo.prepare_out(out, clean=True)
        assert not (out / "old.txt").exists() and (out / ".git").is_dir() and (out / build_repo.MARKER).exists()


def test_the_project_folder_and_the_home_are_refused():
    for target in (build_repo.HERE, build_repo.HERE / "sub", build_repo.HERE.parent, Path.home()):
        try:
            build_repo.prepare_out(target, clean=True)
        except SystemExit as e:
            assert "refusing" in str(e)
        else:
            raise AssertionError(f"prepare_out accepted {target}")


def make_built(root: Path) -> Path:
    """A tiny folder shaped like a build: marker, .gitignore, an arm with an ignored-but-wanted file, documents."""
    out = root / "built"
    build_repo.prepare_out(out, clean=False)
    for rel, text in {".gitignore": build_repo.GITIGNORE + build_repo.MARKER + "\n", "score.py": "print(1)\n",
                      "README.md": "# readme\n", "report/analysis.md": "text\n",
                      "arms/X/answers/satt.csv": "id,estimate\n1,0.5\n", "arms/X/answers/ite/aaa.csv": "row,ite\n1,0.1\n",
                      "arms/X/.gitignore": "scratch/\n", "arms/X/scratch/kept.txt": "tracked by the arm\n",
                      "harness/skills/s/SKILL.md": "skill\n"}.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(text)
    return out


NOREPLY = "12345+someone@users.noreply.github.com"


def test_commit_makes_one_commit_per_part_and_tracks_every_file_but_the_marker():
    with tempfile.TemporaryDirectory() as tmp:
        out = make_built(Path(tmp))
        done = build_repo.commit_parts(out, "Some One", NOREPLY)
        assert len(done) == 4, done  # evaluator, arms, harness, documents; no truth or scores in this folder
        files = build_repo.tracked(out)
        assert "arms/X/scratch/kept.txt" in files and build_repo.MARKER not in files and "report/analysis.md" in files
        log = build_repo.git(out, "log", "--format=%ae|%ce|%s").splitlines()
        assert len(log) == 4 and all(line.startswith(f"{NOREPLY}|{NOREPLY}|") for line in log), log
        assert build_repo.git(out, "status", "--porcelain") == ""


def test_commit_refuses_a_personal_address_and_an_existing_history():
    with tempfile.TemporaryDirectory() as tmp:
        out = make_built(Path(tmp))
        try:
            build_repo.commit_parts(out, "Some One", ADDRESS)
        except SystemExit as e:
            assert "no-reply" in str(e)
        else:
            raise AssertionError("a personal address was accepted")
        assert subprocess.run(["git", "-C", str(out), "rev-parse", "-q", "--verify", "HEAD"],
                              capture_output=True).returncode != 0  # nothing was committed
        build_repo.commit_parts(out, "Some One", NOREPLY)
        try:
            build_repo.commit_parts(out, "Some One", NOREPLY)
        except SystemExit as e:
            assert "already has commits" in str(e)
        else:
            raise AssertionError("a second history was started on top of the first")


def test_zips_full_has_everything_and_reduced_drops_only_the_individual_effects():
    import zipfile
    with tempfile.TemporaryDirectory() as tmp:
        out = make_built(Path(tmp))
        build_repo.commit_parts(out, "Some One", NOREPLY)
        sizes = build_repo.make_zips(out, Path(tmp) / "zips")
        full = set(zipfile.ZipFile(sizes["full"]).namelist())
        reduced = set(zipfile.ZipFile(sizes["reduced"]).namelist())
        ite = "acic-harness-eval/arms/X/answers/ite/aaa.csv"
        assert ite in full and ite not in reduced
        assert "acic-harness-eval/arms/X/answers/satt.csv" in reduced and "acic-harness-eval/ZIP_NOTE.md" in reduced
        assert {n for n in full if not n.endswith("/")} - reduced == {ite}
        assert not any(build_repo.MARKER in n for n in full | reduced)
        assert sizes["files_full"] - sizes["files_reduced"] == 1


def test_scores_and_truth_are_copied_only_after_the_scores_were_opened():
    with tempfile.TemporaryDirectory() as tmp:
        here, out = Path(tmp) / "here", Path(tmp) / "out"
        for rel, text in {"scores/B/datasets.csv": "dataset_id,error\nx,0.1\n", "scores/B/summary.json": "{}",
                          "truth/datasets.csv": "dataset_id,satt\nx,1.0\n", "truth/units/x.csv.gz": "per-unit truth"}.items():
            (here / rel).parent.mkdir(parents=True, exist_ok=True)
            (here / rel).write_text(text)
        out.mkdir()
        assert build_repo.build_scores(out, here=here) is None
        assert not (out / "scores").exists() and not (out / "truth").exists()  # nothing read, nothing copied
        (here / "scores" / "OPENED.json").write_text(json.dumps({"opened_at": "2026-11-29T10:00:00+01:00"}))
        got = build_repo.build_scores(out, here=here)
        assert got == {"opened": "2026-11-29T10:00:00+01:00", "arms": ["B"], "files": 3}, got
        assert (out / "truth" / "datasets.csv").read_text().startswith("dataset_id,satt")
        assert not (out / "truth" / "units").exists()  # the per-unit truth never enters


def test_agent_data_hashes_cover_the_file_and_its_content():
    import gzip
    import hashlib
    with tempfile.TemporaryDirectory() as tmp:
        here, out = Path(tmp) / "here", Path(tmp) / "out"
        (here / "agent_data" / "dev").mkdir(parents=True)
        (out / "provenance").mkdir(parents=True)
        content = b"x_1,z,y\n1,0,2.5\n"
        with gzip.GzipFile(here / "agent_data" / "dev" / "aaa.csv.gz", "wb", mtime=0) as f:
            f.write(content)
        assert build_repo.build_agent_data(out, here=here) == 1
        rows = (out / "provenance" / "agent_data_sha256.csv").read_text().splitlines()
        assert rows[0] == "file,sha256_gz,sha256_csv"
        name, gz, raw = rows[1].split(",")
        assert name == "agent_data/dev/aaa.csv.gz" and raw == hashlib.sha256(content).hexdigest()
        assert gz == hashlib.sha256((here / "agent_data" / "dev" / "aaa.csv.gz").read_bytes()).hexdigest()


def test_headline_check_recomputes_the_comparison_and_fails_on_a_changed_number():
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp)
        assert build_repo.headline_checks(clone)[0][2].startswith("NOT RUN")  # a build without scores says so
        shutil.copy2(HERE / "score.py", clone / "score.py")
        errors = {"B": [0.1, -0.2, 0.05, 0.3], "A1": [0.4, 0.1, -0.3, 0.2], "A2": [0.2, 0.2, 0.2, -0.5],
                  "A3": [-0.1, 0.6, 0.1, 0.1]}
        for arm, errs in errors.items():
            (clone / "scores" / arm).mkdir(parents=True)
            lines = ["dataset_id,setting,error,answered"] + [f"d{i},{i % 2 + 1},{e},True" for i, e in enumerate(errs)]
            (clone / "scores" / arm / "datasets.csv").write_text("\n".join(lines) + "\n")
        subprocess.run([sys.executable, "score.py", "compare", "B", "A1", "A2", "A3", "--out", "scores", "--reps", "200"],
                       cwd=clone, check=True, capture_output=True)
        stored = clone / "scores" / "compare_B_vs_A1+A2+A3.json"
        by_hand = sum(b * b - (x * x + y * y + z * z) / 3 for b, x, y, z in zip(*errors.values())) / 4
        assert abs(json.loads(stored.read_text())["mean_diff_sq_error"] - by_hand) < 1e-12
        first = build_repo.headline_checks(clone)
        assert first[0][1] is True and first[1][2].startswith("NOT RUN"), first
        changed = json.loads(stored.read_text())
        changed["mean_diff_sq_error"] += 1e-6
        stored.write_text(json.dumps(changed))
        assert build_repo.headline_checks(clone)[0][1] is False


def test_a_live_read_harness_file_is_taken_as_it_ran_and_only_with_the_recorded_hash():
    import hashlib
    with tempfile.TemporaryDirectory() as tmp:
        kept, live = Path(tmp) / "kept", Path(tmp) / "live"
        for root, text in ((kept, "as it ran\n"), (live, "edited later\n")):
            (root / "reference").mkdir(parents=True)
            (root / "reference" / "tool.py").write_text(text)
        (live / "reference" / "only_live.md").write_text("no copy kept\n")
        recorded = {"reference/tool.py": hashlib.sha256(b"as it ran\n").hexdigest()[:12], "reference/only_live.md": "0" * 12}
        path, source, same = build_repo.as_run_file("reference/tool.py", kept, live, recorded)
        assert path == kept / "reference" / "tool.py" and same is False and recorded["reference/tool.py"] in source
        (live / "reference" / "tool.py").write_text("as it ran\n")
        assert build_repo.as_run_file("reference/tool.py", kept, live, recorded)[2] is True
        path, source, same = build_repo.as_run_file("reference/only_live.md", kept, live, recorded)  # nothing kept: the Mac's
        assert path == live / "reference" / "only_live.md" and same is True and "no copy" in source
        (kept / "reference" / "tool.py").write_text("tampered\n")  # a kept copy with another hash stops the build
        try:
            build_repo.as_run_file("reference/tool.py", kept, live, recorded)
        except SystemExit as stop:
            assert recorded["reference/tool.py"] in str(stop)
        else:
            raise AssertionError("a kept copy with the wrong hash was accepted")


def test_the_kept_harness_files_have_the_hashes_recorded_when_the_arms_were_set_up():
    if not build_repo.AS_RUN.exists() and (build_repo.HERE / "harness").exists():
        return  # in the submission repository these files are under harness/, with their hashes in harness/SHA256SUMS
    for rel in build_repo.REFERENCE_FILES:
        kept = build_repo.AS_RUN / rel
        assert kept.exists(), kept
        assert build_repo.sha256(kept).startswith(build_repo.AS_RUN_SHA12[rel]), rel
    assert "provenance/harness_as_run" in build_repo.EXCLUDE_EVAL  # it goes public once, under harness/
    for rel in ("prompts/reflection_codex.md", "prompts/reflection_codex_revision.md"):
        assert rel in build_repo.EXCLUDE_EVAL, rel  # their text is in the two records of 30/11


def main():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("PASS", name)
        except Exception as e:  # noqa: BLE001
            failed += 1
            print("FAIL", name, "-", type(e).__name__, e)
    print(f"{len(tests) - failed} of {len(tests)} tests pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
