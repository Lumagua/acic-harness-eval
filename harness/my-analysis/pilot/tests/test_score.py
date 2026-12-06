"""score.py on a synthetic project with planted errors; every expected value is computed by hand in the comments."""

import csv
import json
import math
import sys
from pathlib import Path

import pytest
from statsmodels.stats.proportion import proportion_confint

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from score import ScoreError, main, remedies, score  # noqa: E402

# id: (stratum, truth, analyst p, auditor p, verdict)
PLANTED = {
    "C001": ("disagreement", "wrong", 0.8, 0.9, "disagree"),
    "C002": ("disagreement", "wrong", 0.2, 0.6, "disagree"),
    "C003": ("disagreement", "right", 0.1, 0.7, "disagree"),   # false alarm of the auditor
    "C004": ("headline", "right", 0.3, 0.05, "agree"),
    "C005": ("sample", "wrong", 0.5, 0.1, "agree"),            # escaped both
    "C006": ("sample", "right", 0.1, 0.05, "agree"),
    "C007": ("sample", "right", 0.01, 0.05, "agree"),
}
W = 16 / 3   # 16 agreements in the frame (C005..C020), 3 sampled


def claim(cid, run="main", **over):
    rec = {"id": cid, "run": run, "session": "2026-11-12", "text": f"claim {cid}", "value": 1.0, "unit": "",
           "script": "src/01_a.py", "file": "results/a.csv", "why_wrong": "x", "p_wrong": 0.2, "model": "claude-opus-5-5"}
    rec.update(over)
    return rec


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def project(tmp_path, truth_override=None, remedy_rows=None, predicates=None):
    (tmp_path / "results").mkdir(parents=True)
    (tmp_path / "pilot").mkdir()
    claims, audit = [], []
    for i in range(1, 21):
        cid = f"C{i:03d}"
        stratum, truth, pa, pu, verdict = PLANTED.get(cid, ("", "", 0.2, 0.1, "agree"))
        claims.append(claim(cid, p_wrong=pa))
        audit.append({"run": "main", "id": cid, "verdict": verdict, "recomputed": 1.0, "p_wrong": pu, "evidence": "x",
                      "model": "claude-sonnet-5-5", "audited_at": "2026-11-16T10:00:00+00:00"})
    claims[3].update(key="ate", value=10.0, se=1.0)     # headline, main
    claims[7].update(key="m2", value=5.0, se=0.5)
    claims[8].update(key="m3", value=3.0)               # no se: not scored by the Kohler metric
    claims += [claim("C001", run="r1", key="ate", value=10.5), claim("C002", run="r1", key="m2", value=6.5),
               claim("C001", run="r2", key="ate", value=12.5)]
    (tmp_path / "results/claims.jsonl").write_text("\n".join(json.dumps(c) for c in claims) + "\n")
    (tmp_path / "pilot/audit.jsonl").write_text("\n".join(json.dumps(a) for a in audit) + "\n")
    strata, sheet = [], []
    for cid, (stratum, truth, *_rest) in PLANTED.items():
        sample = stratum == "sample"
        strata.append({"id": cid, "stratum": stratum, "weight": W if sample else 1.0,
                       "frame_size": 16 if sample else "", "sample_size": 3 if sample else ""})
        sheet.append({"id": cid, "text": "", "truth": (truth_override or {}).get(cid, truth),
                      "error_type": "wrong-number" if truth == "wrong" else "", "note": ""})
    write_csv(tmp_path / "pilot/truth_strata.csv", strata)
    write_csv(tmp_path / "pilot/truth.csv", sheet)
    (tmp_path / "pilot/prereg.md").write_text("- seed: 1\n- headline_key: `ate`\n- min_labelled: 30\n")
    if remedy_rows:
        write_csv(tmp_path / "pilot/remedies.csv", remedy_rows)
    if predicates:
        (tmp_path / "pilot/predicates.json").write_text(json.dumps(predicates))
    return tmp_path


def run(root, **kw):
    return score(root, reps=500, log=lambda s: None, **kw)


def test_weighted_brier_and_detection(tmp_path):
    out = run(project(tmp_path))
    s = out["scores"]
    # analyst: census .04+.64+.01+.09 = .78; sample W*(.25+.01+.0001) ; total weight 4 + 16 = 20
    assert s["brier_analyst"] == pytest.approx((0.78 + W * 0.2601) / 20)
    # auditor: census .01+.16+.49+.0025 = .6625; sample W*(.81+.0025+.0025)
    assert s["brier_auditor"] == pytest.approx((0.6625 + W * 0.815) / 20)
    assert s["brier_diff_auditor_minus_analyst"] == pytest.approx(s["brier_auditor"] - s["brier_analyst"])
    # mean p: census .8+.2+.1+.3 = 1.4, sample W*(.5+.1+.01); skill score against the base rate (2 + W) / 20
    assert s["mean_p_analyst"] == pytest.approx((1.4 + 0.61 * W) / 20)
    base = (2 + W) / 20
    assert s["bss_analyst"] == pytest.approx(1 - s["brier_analyst"] / (base * (1 - base)))
    # AUROC, wrong vs right pairs weighted by w_i * w_j: C001 (.8) beats all 2+2W; C002 (.2) beats C003, C006, C007
    # = 1+2W; C005 (.5, w W) beats all four = W(2+2W). Denominator (2+W)(2+2W).
    assert s["auroc_analyst"] == pytest.approx((3 + 6 * W + 2 * W**2) / ((2 + W) * (2 + 2 * W)))
    sh = out["shares"]
    lo, hi = proportion_confint(1, 3, alpha=0.05, method="beta")
    assert sh["error_share"] == pytest.approx((2 + W) / 20)
    assert sh["error_share_ci"] == pytest.approx([(2 + 16 * lo) / 20, (2 + 16 * hi) / 20])
    assert sh["wrong_caught"] == 2 and sh["precision"] == pytest.approx(2 / 3)
    assert sh["recall"] == pytest.approx(2 / (2 + W))
    assert sh["recall_ci"] == pytest.approx([2 / (2 + 16 * hi), 2 / (2 + 16 * lo)])
    assert out["labelled"] == 7 and out["descriptive_only"]
    assert out["counts"]["audited"] == 20 and out["counts"]["disagree"] == 3
    assert out["counts"]["by_stratum"] == {"disagreement": 3, "unverifiable": 0, "headline": 1, "doubtful": 0, "sample": 3}


def test_bootstrap_intervals_cover_the_estimates(tmp_path):
    out = run(project(tmp_path))
    for key in ("brier_analyst", "brier_auditor", "auroc_analyst"):
        lo, hi = out["scores_ci"][key]
        assert lo <= out["scores"][key] <= hi and lo < hi


def test_escaped_both_clopper_pearson(tmp_path):
    e = run(project(tmp_path))["shares"]["escaped_both"]
    lo, hi = proportion_confint(1, 3, alpha=0.05, method="beta")
    assert (e["wrong_in_sample"], e["sample_size"], e["agreements_in_frame"]) == (1, 3, 16)
    assert e["sample_share_ci"] == pytest.approx([lo, hi])
    assert e["estimated_number"] == pytest.approx(16 / 3) and e["estimated_number_ci"] == pytest.approx([16 * lo, 16 * hi])


def test_no_wrong_in_sample_still_gives_an_interval(tmp_path):
    # regression (ricerca/09): with 0 wrong sampled agreements the old bootstrap gave recall 1.000 [1.000, 1.000]
    sh = run(project(tmp_path, truth_override={"C005": "right"}))["shares"]
    hi = proportion_confint(0, 3, alpha=0.05, method="beta")[1]
    assert sh["recall"] == pytest.approx(1.0)
    assert sh["recall_ci"] == pytest.approx([2 / (2 + 16 * hi), 1.0]) and sh["recall_ci"][0] < 0.5
    assert sh["escaped_both"]["estimated_number_ci"] == pytest.approx([0.0, 16 * hi])


def test_unknown_truth_widens_to_manski_bounds(tmp_path):
    out = run(project(tmp_path, truth_override={"C006": "unknown"}))
    e = out["shares"]["escaped_both"]
    assert (e["wrong_in_sample"], e["unknown_in_sample"], e["sample_size"]) == (1, 1, 3)
    assert e["sample_share"] == pytest.approx(0.5)              # 1 wrong of the 2 known
    assert e["sample_share_ci"] == pytest.approx([proportion_confint(1, 3, method="beta")[0],
                                                  proportion_confint(2, 3, method="beta")[1]])
    # C006 is left out of the Brier: census .78 plus C005 W*.25 and C007 W*.0001, over weight 4 + 2W
    assert out["unknown_truths"] == 1
    assert out["scores"]["brier_analyst"] == pytest.approx((0.78 + W * 0.2501) / (4 + 2 * W))


def test_reliability_bins(tmp_path):
    bins = run(project(tmp_path))["reliability_analyst"]
    assert [b["n"] for b in bins] == [1, 3, 2, 1]
    # bin [0.1, 0.3): C002 (wrong, w 1), C003 (right, w 1), C006 (right, w W)
    assert bins[1]["observed"] == pytest.approx(1 / (2 + W))
    assert bins[1]["mean_p"] == pytest.approx((0.2 + 0.1 + W * 0.1) / (2 + W))


def test_reruns_headline_and_kohler(tmp_path):
    rr = run(project(tmp_path))["reruns"]
    h = rr["headline"]
    assert h["values"] == [10.0, 10.5, 12.5] and h["mean"] == pytest.approx(11.0)
    assert h["sd"] == pytest.approx(math.sqrt(1.75))
    k = rr["kohler"]
    # ate: r1 +0.5 (within 1.96), r2 +2.5 (beyond); m2: r1 +1.5 > 0.98 (beyond), r2 missing; m3 has no se
    assert (k["pairs"], k["pairs_beyond"], k["missing_pairs"]) == (3, 2, 1)
    assert (k["keys"], k["keys_beyond_in_any_run"], k["keys_without_se"]) == (2, 2, ["m3"])


def test_archived_reruns_are_read(tmp_path):
    root = project(tmp_path)
    (root / "pilot/reruns/r3").mkdir(parents=True)
    (root / "pilot/reruns/r3/claims.jsonl").write_text(json.dumps(claim("C001", run="r3", key="ate", value=11.0)) + "\n")
    rr = run(root)["reruns"]
    assert rr["runs"] == ["r1", "r2", "r3"] and rr["headline"]["values"] == [10.0, 10.5, 12.5, 11.0]
    assert rr["kohler"]["pairs"] == 4


def test_remedies_brier_and_posterior():
    rows = [{"id": "R1", "level": "1", "p_hold": "0.5", "k": "3", "exposures": "3", "recurrences": "0"},   # held
            {"id": "R2", "level": "1", "p_hold": "0.8", "k": "3", "exposures": "2", "recurrences": "1"},   # failed
            {"id": "R3", "level": "4", "p_hold": "0.9", "k": "3", "exposures": "1", "recurrences": "0"},   # open
            {"id": "R4", "level": "4", "p_hold": "0.95", "k": "2", "exposures": "5", "recurrences": "0"}]  # held
    r = remedies(rows)
    assert (r["resolved"], r["open"]) == (3, 1)
    assert r["brier_p_hold"] == pytest.approx((0.25 + 0.64 + 0.0025) / 3)
    assert r["posterior_by_level"][1]["mean"] == pytest.approx(0.5)            # Beta(2, 2)
    assert r["posterior_by_level"][4]["mean"] == pytest.approx(2 / 3)          # Beta(2, 1)
    with pytest.raises(ScoreError):
        remedies([{**rows[0], "level": "7"}])


def test_empty_truth_stops_unless_partial(tmp_path):
    root = project(tmp_path, truth_override={"C007": ""})
    with pytest.raises(ScoreError, match="still empty"):
        run(root)
    out = run(root, partial=True)
    assert out["partial"] and out["labelled"] == 6
    assert out["shares"]["escaped_both"]["sample_size"] == 2
    # the two filled sample rows now stand for the 16 agreements: weight 8
    assert out["shares"]["error_share"] == pytest.approx((2 + 8) / 20)


def test_cli_writes_scores_and_plot(tmp_path):
    rows = [{"id": "R1", "level": "2", "p_hold": "0.7", "k": "2", "exposures": "2", "recurrences": "0", "written": ""},
            {"id": "R2", "level": "4", "p_hold": "0.9", "k": "1", "exposures": "", "recurrences": "",
             "written": "2026-11-12T15:00+01:00"}]
    predicates = {"R1": {"manual": "seen only in prose"},
                  "R2": {"exposure": {"tool": "Read", "path": "audit"}, "recurrence": {"tool": "Read", "outcome": "ok"}}}
    root = project(tmp_path, remedy_rows=rows)
    assert main(["--root", str(root), "--reps", "200"]) == 1          # remedies without predicates: refused
    root = project(tmp_path / "p", remedy_rows=rows, predicates=predicates)
    (root / "pilot/events").mkdir()
    (root / "pilot/events/events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in [
        {"ts": "2026-11-12T14:30:00Z", "event": "PreToolUse", "run": "main", "tool_use_id": "t1", "tool_name": "Read",
         "tool_input": {"file_path": "pilot/audit.jsonl"}, "ok": None}]))          # denied: an exposure, no recurrence
    assert main(["--root", str(root), "--plot", "--reps", "200"]) == 0
    saved = json.loads((root / "pilot/scores/scores.json").read_text())
    assert saved["remedies"]["posterior_by_level"]["2"]["held"] == 1
    assert saved["remedies"]["posterior_by_level"]["4"]["held"] == 1
    assert saved["remedies"]["counted_by_hand"] == ["R1"]
    assert (root / "pilot/scores/reliability.png").stat().st_size > 1000
    (root / "pilot/truth.csv").write_text("id,truth\nC001,maybe\n")
    assert main(["--root", str(root)]) == 1
