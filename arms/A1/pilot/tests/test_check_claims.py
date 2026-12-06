import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_claims import check_file, check_record, main, summary  # noqa: E402


def good(**over):
    rec = {
        "id": "C001",
        "run": "main",
        "session": "2026-11-12",
        "text": "Mean spend in the treatment group is 42.1 euros.",
        "value": 42.1,
        "unit": "euros",
        "script": "src/03_effect.py",
        "file": "results/effect.csv",
        "why_wrong": "The treatment flag could be coded the other way round.",
        "p_wrong": 0.1,
        "model": "claude-opus-5-5",
    }
    rec.update(over)
    return rec


def write(tmp_path, recs, raw_lines=()):
    p = tmp_path / "claims.jsonl"
    lines = [json.dumps(r) for r in recs] + list(raw_lines)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def test_valid_record_passes(tmp_path):
    assert check_record(good(), tmp_path, check_files=False) == []


def test_why_wrong_comes_with_p_and_p_stays_off_the_edges(tmp_path):
    assert any("'why_wrong' is empty" in p for p in check_record(good(why_wrong="  "), tmp_path, False))
    rec = good()
    del rec["why_wrong"]
    assert any("missing field 'why_wrong'" in p for p in check_record(rec, tmp_path, False))
    for p in (0.0, 1.0, 0.005):
        assert any("between 0.01 and 0.99" in x for x in check_record(good(p_wrong=p), tmp_path, False))
    assert check_record(good(p_wrong=0.01), tmp_path, False) == []


def test_optional_fields_and_conclusion(tmp_path):
    assert check_record(good(key="ate", se=1.3), tmp_path, False) == []
    assert check_record(good(value=None, unit="", text="The effect is not causal."), tmp_path, False) == []


def test_missing_and_extra_fields(tmp_path):
    rec = good()
    del rec["p_wrong"]
    rec["confidence"] = 0.9
    probs = check_record(rec, tmp_path, False)
    assert any("missing field 'p_wrong'" in p for p in probs)
    assert any("unknown fields: confidence" in p for p in probs)


def test_bad_values(tmp_path):
    cases = {
        "id": good(id="claim-1"),
        "run": good(run="rerun"),
        "session": good(session="12/11"),
        "p_wrong": good(p_wrong=1.5),
        "bool": good(p_wrong=True),
        "nan": good(value=float("nan")),
        "se": good(se=-1),
        "se without value": good(value=None, se=0.5),
        "script": good(script="analysis.py"),
        "file": good(file="out.csv"),
        "model": good(model="  "),
    }
    for name, rec in cases.items():
        assert check_record(rec, tmp_path, False), f"case '{name}' should fail"


def test_file_existence(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "results").mkdir()
    (tmp_path / "src/03_effect.py").write_text("")
    probs = check_record(good(), tmp_path, check_files=True)
    assert probs == ["file 'results/effect.csv' does not exist"]
    (tmp_path / "results/effect.csv").write_text("")
    assert check_record(good(), tmp_path, check_files=True) == []


def test_duplicates_bad_json_and_runs(tmp_path):
    p = write(tmp_path, [good(), good(), good(run="r1")], raw_lines=["{not json"])
    records, problems = check_file(p, tmp_path, check_files=False)
    assert [r["run"] for r in records] == ["main", "r1"]
    assert (2, "id C001 appears more than once in run main") in problems
    assert any(n == 4 and "not valid JSON" in m for n, m in problems)


def test_summary_flags_constant_p(tmp_path):
    recs = [good(id=f"C00{i}") for i in range(1, 6)]
    assert "warning: every claim has the same p_wrong" in summary(recs)
    recs[0]["p_wrong"] = 0.4
    assert "warning" not in summary(recs)


def test_main_exit_codes(tmp_path, capsys):
    ok = write(tmp_path, [good()])
    assert main([str(ok), "--no-files"]) == 0
    assert "OK" in capsys.readouterr().out
    bad = write(tmp_path, [good(p_wrong=2)])
    assert main([str(bad), "--no-files"]) == 1
    assert main([str(tmp_path / "missing.jsonl")]) == 1
