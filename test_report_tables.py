#!/usr/bin/env python3
"""Tests of report_tables.py on made-up scores (fixture_scores.py). Run: python3 test_report_tables.py.

No answer of an arm and nothing under truth/ is read: the answers are made up, the truth is synthetic, and they pass
through the real score.py and analysis.py. Expected values are worked out by hand from the fixture's design.
"""

import math
import re
import sys
import tempfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import report_tables  # noqa: E402
from fixture_scores import DESIGN, make_fixture  # noqa: E402

ODD, EVEN = 39, 38  # settings 1..77: the fixture's error is 1.5 times larger in the odd ones


def rows_of(md: str, title_start: str) -> list[list[str]]:
    block = md.split(f"## {title_start}")[1].split("\n## ")[0]
    lines = [line for line in block.splitlines() if line.startswith("|") and not line.startswith("|---")]
    return [[c.strip() for c in line.strip("|").split("|")] for line in lines]


def by_first(rows):
    return {r[0]: dict(zip(rows[0], r)) for r in rows[1:]}


def check_all():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        _, results = make_fixture(root / "full")
        md = report_tables.build(results)

        # --- by hand, from the design: error e in even settings and 1.5 e in odd ones
        rmse = lambda e: math.sqrt((ODD * (1.5 * e) ** 2 + EVEN * e ** 2) / 77)  # noqa: E731
        arms = by_first(rows_of(md, "2. Every arm"))
        assert arms["B"]["RMSE"] == f"{rmse(0.10):.3f}" == "0.128", arms["B"]
        assert arms["R-OLS"]["RMSE"] == f"{rmse(0.50):.3f}"
        assert arms["A1"]["Coverage"] == f"{100 * EVEN / 77:.1f}%" == "49.4%"  # half-width 0.35 covers 0.30, not 0.45
        assert arms["A2"]["Coverage"] == "0.0%" and arms["B"]["Coverage"] == "100.0%"
        assert arms["B"]["Answered"] == "231 of 231" and arms["B"]["PEHE files"] == "231"
        spread = rmse(0.40) - rmse(0.20)
        assert arms["A (mean of the three runs)"]["Spread of A's RMSE"] == f"{spread:.3f}"
        assert arms["B"]["Spread of A's RMSE"] == "n/a"
        d_even = 0.10 ** 2 - (0.30 ** 2 + 0.20 ** 2 + 0.40 ** 2) / 3
        mean_d = (EVEN * d_even + ODD * 2.25 * d_even) / 77
        head = rows_of(md, "1. The confirmatory comparison")
        assert len(head) == 3 and all(r[0] == "B vs A (confirmatory)" for r in head[1:])
        assert head[1][5] == f"{mean_d:.3f}" == "-0.142" and head[1][7] == "100.0%", head[1]
        assert re.fullmatch(r"-0\.\d{3} to -0\.\d{3}", head[1][6]), head[1][6]

        # --- every table: no raw missing value, a source that exists, as many rows as its file
        assert "nan" not in md.lower().replace("n/a", "")
        for source in re.findall(r"^Source: `([^`]+)`", md, flags=re.M):
            assert (results.parent / source).exists() or (HERE / source).exists(), source
        assert len(rows_of(md, "4. Verdict on each prediction")) == 13
        assert len(rows_of(md, "5. All paired comparisons")) == 1 + len(pd.read_csv(results / "comparisons.csv"))
        scen = pd.read_csv(results / "scenario_table.csv")
        levels = scen[["knob", "level"]].drop_duplicates()
        for title in ("6. RMSE by level", "7. Coverage by level"):
            t = rows_of(md, title)
            assert len(t) == 1 + len(levels) and t[0][3:] == list(dict.fromkeys(scen["arm"])), t[0]
        one = scen[(scen["arm"] == "B") & (scen["knob"] == "model.trt") & (scen["level"] == "step")].iloc[0]
        cell = [r for r in rows_of(md, "6. RMSE by level") if r[:2] == ["model.trt", "step"]][0]
        assert cell[2] == str(int(one["n_settings"])) and cell[3 + list(dict.fromkeys(scen["arm"])).index("B")] == f"{one['rmse']:.3f}"

        # --- every cell of the arms table is the file's value, rounded as the header says
        src = pd.read_csv(results / "arm_summary.csv").set_index("arm")
        for arm in src.index:
            assert arms[arm]["Bias"] == f"{src.loc[arm, 'bias']:.3f}" and arms[arm]["PEHE"] == f"{src.loc[arm, 'pehe']:.3f}"
            assert arms[arm]["Coverage"] == f"{100 * src.loc[arm, 'coverage']:.1f}%"

        # --- costs: taken from the project's files, total rows only
        costs = by_first(rows_of(md, f"{len(re.findall(r'^## ', md, flags=re.M)) - 3}. Cost and"))
        total = pd.read_csv(HERE / "costs" / "per_arm.csv")
        b = total[(total["arm"] == "B") & (total["scope"] == "ARM TOTAL")]["cost_usd"].iloc[0]
        assert costs["B"]["Cost, USD"] == f"{b:.2f}" and costs["B"]["Interventions"] == "2" and costs["A1"]["Minutes"] == "0"

        # --- an arm that leaves two datasets out
        _, partial = make_fixture(root / "partial", unanswered={"A2": ["s01k0", "s02k1"]})
        arms2 = by_first(rows_of(report_tables.build(partial), "2. Every arm"))
        assert arms2["A2"]["Answered"] == "229 of 231" and arms2["A1"]["Answered"] == "231 of 231"
        assert arms2["A2"]["RMSE"] != arms2["A2"]["RMSE, answered only"]  # the fill is R-OLS, with a larger error

        # --- before the scores are opened there is nothing to lay out
        try:
            report_tables.build(HERE / "results")
        except SystemExit as stop:
            assert "arm_summary.csv" in str(stop) and not (HERE / "scores" / "OPENED.json").exists()
        else:
            assert (HERE / "scores" / "OPENED.json").exists(), "tables written from this project before the scores were opened"
    assert set(DESIGN) == {"R-OLS", "R-BART", "R-BART-plain", "A1", "A2", "A3", "B", "C", "C-all"}


def test_number_formats():
    nan = float("nan")
    assert report_tables.f3(0.12345) == "0.123" and report_tables.f3(-0.0004) == "-0.000" and report_tables.f3(nan) == "n/a"
    assert report_tables.pct(0.9004) == "90.0%" and report_tables.f2(1.455) in ("1.46", "1.45") and report_tables.whole(231.0) == "231"
    assert report_tables.interval(report_tables.f3)(nan, 0.1) == "n/a"
    assert report_tables.sig3(0.00010516288) == "0.000105" and report_tables.sig3(-6.374387e-05) == "-0.0000637"
    assert report_tables.sig3(0.108234) == "0.108" and report_tables.sig3(-0.14153) == "-0.142" and report_tables.sig3(nan) == "n/a"
    assert report_tables.sig3(-0.13) == "-0.130" and report_tables.sig3(-1.09e-13) == "-1.1e-13" and report_tables.sig3(0.0) == "0"
    assert report_tables.sig3(12.345) == "12.3" and report_tables.sig3(1234.5) == "1234"
    assert report_tables.numbers('{"d": 0.000105, "big": 0.0211}') == "d 0.000105; big 0.021"
    assert report_tables.numbers('{"a": 0.12345, "n": 231, "ok": true, "x": null}') == "a 0.123; n 231; ok True; x n/a"
    assert report_tables.text("a|b") == "a\\|b" and report_tables.text(nan) == ""


def main():
    failed = 0
    for name, f in (("tables from made-up scores", check_all), ("number formats", test_number_formats)):
        try:
            f()
            print("PASS", name)
        except Exception as e:  # noqa: BLE001
            failed += 1
            import traceback
            print("FAIL", name, "-", repr(e)[:300])
            traceback.print_exc()
    print(f"{2 - failed} of 2 test groups pass")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
