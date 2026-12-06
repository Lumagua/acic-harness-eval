#!/usr/bin/env python3
"""Tests of rehearse_t13.py on throwaway folders. Run: python3 test_rehearse_t13.py. No answer and no truth is read."""

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rehearse_t13  # noqa: E402
import score  # noqa: E402


def agent_folder(root: Path, n_files: int = 4) -> Path:
    folder = root / "agent"
    folder.mkdir()
    rng = np.random.default_rng(1)
    names = ["ab0c0d1e2f", "6e54736813", "cd2e2f3a4b", "1234567890"]  # two look like numbers, as some real ids do
    for name in names[:n_files]:
        z = np.array([1, 1, 1, 0, 0, 0, 0, 0])
        pd.DataFrame({"x_1": rng.normal(size=8), "z": z, "y": rng.normal(3, 2, 8)}).to_csv(
            folder / f"{name}.csv.gz", index=False)
    return folder


def test_the_fake_truth_keeps_ids_treatment_and_observed_outcome_and_invents_the_rest():
    with tempfile.TemporaryDirectory() as tmp:
        agent = agent_folder(Path(tmp))
        truth = Path(tmp) / "fake_truth"
        assert rehearse_t13.make_fake_truth(truth, agent) == 4
        t = score.load_truth(truth)
        assert list(t["dataset_id"].astype(str)) == sorted(f.name[:-7] for f in agent.glob("*.csv.gz"))
        assert list(t["setting"]) == [1, 1, 1, 2] and (t["split"] == "measure").all()
        for did in t["dataset_id"].astype(str):
            seen = pd.read_csv(agent / f"{did}.csv.gz")
            u = pd.read_csv(truth / "units" / f"{did}.csv.gz")
            assert (u["z"] == seen["z"]).all()
            assert np.allclose(np.where(u["z"] == 1, u["y.1"], u["y.0"]), seen["y"])  # so sd_y is the real one
            assert abs(score.sd_y(truth, did) - seen["y"].std(ddof=1)) < 1e-9
            tau = (u["y.1"] - u["y.0"])[u["z"] == 1].mean()
            assert abs(float(t.loc[t["dataset_id"].astype(str) == did, "satt"].iloc[0]) - tau) < 1e-9


def test_the_fake_truth_does_not_depend_on_anything_but_the_agent_files_and_the_seed():
    with tempfile.TemporaryDirectory() as tmp:
        agent = agent_folder(Path(tmp))
        a, b, c = (Path(tmp) / n for n in "abc")
        rehearse_t13.make_fake_truth(a, agent)
        rehearse_t13.make_fake_truth(b, agent)
        rehearse_t13.make_fake_truth(c, agent, seed=7)
        assert (a / "datasets.csv").read_text() == (b / "datasets.csv").read_text()
        assert (a / "datasets.csv").read_text() != (c / "datasets.csv").read_text()


def test_the_script_never_names_the_real_truth_folder_in_code():
    src = (HERE / "rehearse_t13.py").read_text()
    assert '"truth"' not in src and "'truth'" not in src, "a path to truth/ in the code"
    assert src.count("fake_truth") >= 3


def test_the_wrapper_refuses_other_scripts_and_any_redirection_of_its_own():
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp) / "py"
        w.write_text(rehearse_t13.WRAPPER.format(here=tmp, stage=tmp, python=sys.executable))
        for args in (["generate.R"], ["score.py", "score", "B", "x", "--truth", "somewhere"],
                     ["score.py", "compare", "B", "A1", "--out", "scores"], ["score.py", "other"]):
            r = subprocess.run([sys.executable, str(w), *args], capture_output=True, text=True)
            assert r.returncode != 0 and "refusing" in r.stderr, (args, r.stderr)


def test_the_wrapper_passes_the_seal_check_only_when_the_date_is_its_only_failure():
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp) / "py"
        w.write_text(rehearse_t13.WRAPPER.format(here=tmp, stage=tmp, python=sys.executable))
        cases = {"print('PASS seal: a'); print('FAIL date: not before 2026-11-29'); raise SystemExit(1)": 0,
                 "print('FAIL seal: a'); print('FAIL date: not before 2026-11-29'); raise SystemExit(1)": 1,
                 "print('FAIL arm B frozen at b-freeze'); raise SystemExit(1)": 1,
                 "print('PASS seal: a'); print('PASS date: not before 2026-11-29')": 0}
        for body, expected in cases.items():
            (Path(tmp) / "prereg_check.py").write_text(body + "\n")
            r = subprocess.run([sys.executable, str(w), "prereg_check.py"], capture_output=True, text=True)
            assert r.returncode == expected, (body, r.returncode, r.stdout)


def main():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, f in tests:
        try:
            f()
            print("PASS", name)
        except Exception as e:  # noqa: BLE001
            failed += 1
            print("FAIL", name, "-", repr(e)[:300])
    print(f"{len(tests) - failed} of {len(tests)} tests pass")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
