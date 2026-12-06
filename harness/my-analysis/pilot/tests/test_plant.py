import json
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_claims import check_file  # noqa: E402
from plant import find_value, main, mutate, not_covered, plant  # noqa: E402
from score import ScoreError, planted  # noqa: E402


def claim(cid, text, value, **over):
    rec = {"id": cid, "run": "main", "session": "2026-11-12", "text": text, "value": value, "unit": "",
           "script": "src/01_a.py", "file": "results/a.csv", "why_wrong": "x", "p_wrong": 0.1, "model": "claude-opus-5-5"}
    rec.update(over)
    return rec


# texts and values as the analyst wrote them in the e2e test of 05/11
E2E = [claim("C001", "The raw export data/raw/orders.csv has 3040 rows.", 3040),
       claim("C004", "40 rows are exact duplicates of an earlier row.", 40),
       claim("C009", "Overall conversion is 14.00% of the 3000 de-duplicated customers.", 14.0),
       claim("C013", "Conversion is 1.37 percentage points higher in the treated arm than in control.", 1.365),
       claim("C016", "Revenue per customer is 0.13 euros lower in treated than control.", -0.13),
       claim("C015", "The data do not show that the discount raised conversion.", None),
       claim("C020", "Of the 11 customers with code -1, most are in control.", 9)]


def test_find_value_reads_the_text_as_written():
    assert find_value(E2E[2]["text"], 14.0)[1].group() == "14.00"
    assert find_value(E2E[3]["text"], 1.365)[1].group() == "1.37"      # rounded half up, as people write it
    assert find_value(E2E[4]["text"], -0.13)[1].group() == "0.13"      # "lower" carries the sign
    assert find_value(E2E[0]["text"], 3040)[1].group() == "3040"
    assert find_value(E2E[6]["text"], 9)[1] is None                    # its number is not in the text


def test_mutate_changes_value_and_text_together():
    rng = random.Random(1)
    for c in E2E[:5]:
        m = mutate(c, rng)
        token = find_value(m["text"], m["value"])[1]
        assert token is not None and m["value"] != c["value"] and m["text"] != c["text"]
        assert len(token.group()) - token.group().find(".") == len(find_value(c["text"], c["value"])[1].group()) - \
            find_value(c["text"], c["value"])[1].group().find(".")          # same decimals as the original
        assert (m["value"] < 0) == (c["value"] < 0)                         # sign kept, so the sentence stays sensible
    assert isinstance(mutate(E2E[1], rng)["value"], int)
    assert mutate(E2E[5], rng) is None and mutate(E2E[6], rng) is None    # a conclusion; a number not in its text


def test_plant_mixes_controls_and_relabels():
    manual = [claim("C001", "Joining the loyalty programme raises conversion by 8 points.", 8)]
    records, key = plant(E2E, 3, 5, manual)
    assert [r["id"] for r in records] == [f"C{i}" for i in range(9001, 9001 + len(records))]
    kinds = [key[r["id"]]["kind"] for r in records]
    assert kinds.count("planted") == 4 and kinds.count("control") == 4    # as many controls as planted, 4 claims left
    sources = [key[r["id"]]["source"] for r in records]
    planted_src = {s for r, s in zip(records, sources) if key[r["id"]]["kind"] == "planted"}
    control_src = {s for r, s in zip(records, sources) if key[r["id"]]["kind"] == "control"}
    assert "manual" in planted_src and not planted_src & control_src
    for r in records:
        k = key[r["id"]]
        if k["kind"] == "control":
            assert r["value"] == k["original"] == k["planted"]
        elif k["source"] != "manual":
            assert r["value"] == k["planted"] != k["original"]
    assert plant(E2E, 3, 5, manual) == (records, key)                     # fixed by the seed
    assert plant(E2E, 3, 6, manual) != (records, key)


def test_main_writes_valid_claims_and_never_redraws_after_the_audit(tmp_path, capsys):
    for d in ("src", "results", "pilot"):
        (tmp_path / d).mkdir()
    (tmp_path / "src/01_a.py").write_text("")
    (tmp_path / "results/a.csv").write_text("")
    (tmp_path / "results/claims.jsonl").write_text("".join(json.dumps(c) + "\n" for c in E2E))
    (tmp_path / "pilot/prereg.md").write_text("- seed: 42\n- headline_key: ate\n- planted: 4\n")
    assert main(["--root", str(tmp_path)]) == 0
    records, problems = check_file(tmp_path / "pilot/planted/claims.jsonl", tmp_path)
    assert not problems and len(records) == 7                              # 4 planted (prereg) + the 3 claims left
    out = capsys.readouterr().out
    assert "4 planted (0 by hand) and 3 controls" in out
    assert "not planted: the quantities - and 1 conclusion(s)" in out                # C015: plant one by hand
    (tmp_path / "pilot/planted/audit.jsonl").write_text("")
    assert main(["--root", str(tmp_path)]) == 1


def test_not_covered_names_the_plan_quantities_left():
    claims = [{**E2E[3], "key": "conv_diff"}, {**E2E[4], "key": "rev_diff"}, E2E[5]]
    key = {"C9001": {"kind": "planted", "source": "C013"}, "C9002": {"kind": "control", "source": "C016"}}
    assert not_covered(claims, key) == (["rev_diff"], 1)


def test_score_planted_recall_and_false_alarms():
    key = {"C9001": {"kind": "planted"}, "C9002": {"kind": "planted"}, "C9003": {"kind": "planted"},
           "C9004": {"kind": "planted"}, "C9005": {"kind": "control"}, "C9006": {"kind": "control"}}
    v = {"C9001": "disagree", "C9002": "disagree", "C9003": "disagree", "C9004": "unverifiable",
         "C9005": "agree", "C9006": "disagree"}
    out = planted(key, {i: {"verdict": x} for i, x in v.items()})
    p, c = out["planted"], out["control"]
    assert (p["n"], p["caught"], p["unverifiable"], p["missed"]) == (4, 3, 1, ["C9004"])
    assert p["share"] == 0.75 and p["share_ci"][0] == pytest.approx(0.1941, abs=1e-4)   # Clopper-Pearson 3/4
    assert (c["n"], c["flagged"], c["share"]) == (2, 1, 0.5)
    with pytest.raises(ScoreError, match="not audited"):
        planted(key, {"C9001": {"verdict": "agree"}})
