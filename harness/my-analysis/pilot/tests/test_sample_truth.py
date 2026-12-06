import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sample_truth import check_sheet, draw, main, read_prereg  # noqa: E402


def claim(cid, **over):
    rec = {"id": cid, "run": "main", "session": "2026-11-12", "text": f"claim {cid}", "value": 1.0,
           "unit": "", "script": "src/01_a.py", "file": "results/a.csv", "why_wrong": "x", "p_wrong": 0.37, "model": "claude-opus-5-5"}
    rec.update(over)
    return rec


def project(tmp_path, claims, verdicts, prereg=None):
    for d in ("src", "results", "pilot"):
        (tmp_path / d).mkdir()
    (tmp_path / "src/01_a.py").write_text("")
    (tmp_path / "results/a.csv").write_text("")
    (tmp_path / "results/claims.jsonl").write_text("\n".join(json.dumps(c) for c in claims) + "\n")
    (tmp_path / "pilot/audit.jsonl").write_text("\n".join(
        json.dumps({"run": "main", "id": cid, "verdict": a["verdict"], "recomputed": 1.0, "p_wrong": a["p_wrong"],
                    "evidence": "x"}) for cid, a in aud(verdicts).items()) + "\n")
    if prereg:
        (tmp_path / "pilot/prereg.md").write_text(prereg)
    return tmp_path


def aud(verdicts):
    """{id: verdict or (verdict, auditor p)} -> the audit dict draw() takes; the auditor's p defaults to 0.1."""
    return {cid: {"verdict": v[0], "p_wrong": v[1]} if isinstance(v, tuple) else {"verdict": v, "p_wrong": 0.1}
            for cid, v in verdicts.items()}


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def fifty(tmp_path, prereg="## Sample\n- seed: 42\n- headline_key: `ate`\n"):
    claims = [claim(f"C{i:03d}") for i in range(1, 51)]
    claims[9]["key"] = "ate"                                    # C010 is the headline
    verdicts = {c["id"]: "agree" for c in claims}
    verdicts.update({"C003": "disagree", "C007": "disagree", "C020": "unverifiable",
                     "C015": ("agree", 0.4), "C016": ("agree", 0.3)})     # two agreements the auditor doubts
    return project(tmp_path, claims, verdicts, prereg)


def test_read_prereg(tmp_path):
    p = tmp_path / "prereg.md"
    p.write_text("text\n- seed: 1234\n- headline_key: `ate_spend`\n")
    assert read_prereg(p) == (1234, "ate_spend")
    assert read_prereg(tmp_path / "missing.md") == (None, None)


def test_strata_weights_and_blind_sheet(tmp_path):
    root = fifty(tmp_path)
    assert main(["--root", str(root)]) == 0
    strata = {r["id"]: r for r in read(root / "pilot/truth_strata.csv")}
    assert {i for i, r in strata.items() if r["stratum"] == "disagreement"} == {"C003", "C007"}
    assert strata["C010"]["stratum"] == "headline" and float(strata["C010"]["weight"]) == 1
    assert strata["C020"]["stratum"] == "unverifiable" and float(strata["C020"]["weight"]) == 1
    assert {i for i, r in strata.items() if r["stratum"] == "doubtful"} == {"C015", "C016"}  # p >= 0.3: census
    sampled = [r for r in strata.values() if r["stratum"] == "sample"]
    # frame = 50 - 2 disagreements - 1 unverifiable - 1 headline - 2 doubtful = 44; round(0.2 * 44) = 9 < min_sample 10
    assert len(sampled) == 10 and all(r["frame_size"] == "44" and r["sample_size"] == "10" for r in sampled)
    assert float(sampled[0]["weight"]) == pytest.approx(44 / 10)
    sheet = read(root / "pilot/truth.csv")
    assert list(sheet[0]) == ["id", "text", "value", "unit", "script", "file", "truth", "error_type", "note"]
    assert {r["id"] for r in sheet} == set(strata)
    assert [r["id"] for r in sheet] != sorted(r["id"] for r in sheet)  # shuffled: order does not reveal the stratum


def test_min_sample_from_the_prereg(tmp_path):
    """e2e test 05/11: 20% of 21 agreements was 4 claims; the floor comes from the pre-registration, capped by the frame."""
    root = fifty(tmp_path, "- seed: 42\n- headline_key: ate\n- min_sample: 3\n")
    assert main(["--root", str(root)]) == 0
    assert sum(r["stratum"] == "sample" for r in read(root / "pilot/truth_strata.csv")) == 9   # 20% wins over 3
    claims = [claim(f"C{i:03d}") for i in range(1, 8)]
    rows, _ = draw(claims, aud({c["id"]: "agree" for c in claims}), None, 1, 0.2, min_sample=10)
    assert len(rows) == 7 and rows[0]["sample_size"] == 7 and rows[0]["weight"] == 1     # frame of 7: all of it


def test_draw_is_fixed_by_the_seed(tmp_path):
    claims = [claim(f"C{i:03d}") for i in range(1, 41)]
    verdicts = aud({c["id"]: "agree" for c in claims})
    a, _ = draw(claims, verdicts, None, 7, 0.2)
    b, _ = draw(list(reversed(claims)), verdicts, None, 7, 0.2)   # input order does not matter
    c, _ = draw(claims, verdicts, None, 8, 0.2)
    assert [r["id"] for r in a] == [r["id"] for r in b]
    assert [r["id"] for r in a] != [r["id"] for r in c]


def test_headline_that_is_a_disagreement_is_counted_once(tmp_path):
    claims = [claim("C001", key="ate"), claim("C002"), claim("C003")]
    rows, problems = draw(claims, aud({"C001": "disagree", "C002": "agree", "C003": "agree"}), "ate", 1, 0.2)
    assert not problems
    assert [(r["id"], r["stratum"]) for r in rows if r["stratum"] != "sample"] == [("C001", "disagreement")]
    assert sum(r["stratum"] == "sample" for r in rows) == 1      # at least one agreement is always sampled


def test_refuses_unaudited_claims_and_bad_headline(tmp_path):
    claims = [claim("C001", key="ate"), claim("C002", key="ate"), claim("C003")]
    rows, problems = draw(claims, aud({"C001": "agree", "C002": "agree"}), "ate", 1, 0.2)
    assert rows == []
    assert any("not audited yet: C003" in p for p in problems)
    assert any("matches 2 claims" in p for p in problems)


def test_seed_cannot_contradict_the_prereg(tmp_path, capsys):
    root = fifty(tmp_path)
    with pytest.raises(SystemExit):
        main(["--root", str(root), "--seed", "43"])
    assert "differs from the pre-registration" in capsys.readouterr().err


def test_no_seed_no_draw(tmp_path):
    root = fifty(tmp_path, prereg="nothing yet\n")
    assert main(["--root", str(root)]) == 1
    assert not (root / "pilot/truth.csv").exists()


def test_filled_sheet_is_never_overwritten_and_check(tmp_path, capsys):
    root = fifty(tmp_path)
    assert main(["--root", str(root)]) == 0
    sheet = read(root / "pilot/truth.csv")
    sheet[0]["truth"], sheet[1]["truth"], sheet[2]["truth"], sheet[3]["truth"] = "wrong", "right", "maybe", "unknown"
    with (root / "pilot/truth.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sheet[0]))
        w.writeheader()
        w.writerows(sheet)
    filled, total, problems = check_sheet(root / "pilot/truth.csv")
    assert (filled, total) == (3, 16)                           # 6 in the census strata + a sample of 10
    assert any("wrong without error_type" in p for p in problems) and any("'maybe'" in p for p in problems)
    assert any("unknown without a note" in p for p in problems)
    assert main(["--root", str(root)]) == 1                     # filled truths are not overwritten
    assert read(root / "pilot/truth.csv")[0]["truth"] == "wrong"
    assert main(["--root", str(root), "--check"]) == 1
    assert "3/16 truths filled" in capsys.readouterr().out
