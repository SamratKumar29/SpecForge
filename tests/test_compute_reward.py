import json

import pytest

from specforge.harness import compute_reward

F2P = ["tests/test_sf.py::test_a", "tests/test_sf.py::test_b"]
P2P = ["tests/test_old.py::test_x", "tests/test_old.py::test_y"]
ALL_PASS = {i: "passed" for i in F2P + P2P}


def run(tmp_path, outcomes, f2p=F2P, p2p=P2P):
    if outcomes is not None:
        (tmp_path / "outcomes.json").write_text(json.dumps(outcomes))
    (tmp_path / "f2p.json").write_text(json.dumps(f2p))
    (tmp_path / "p2p.json").write_text(json.dumps(p2p))
    out = tmp_path / "out"
    code = compute_reward.main(
        ["--outcomes", str(tmp_path / "outcomes.json"), "--f2p", str(tmp_path / "f2p.json"),
         "--p2p", str(tmp_path / "p2p.json"), "--out-dir", str(out)]
    )
    return code, out


@pytest.mark.parametrize(
    "changes, reward, f2p_failed, p2p_failed",
    [
        pytest.param({}, 1.0, 0, 0, id="all_pass"),
        pytest.param({P2P[0]: "failed"}, 0.0, 0, 1, id="one_p2p_fail"),
        pytest.param({F2P[1]: "failed"}, 0.5, 1, 0, id="partial_f2p"),
        pytest.param({F2P[0]: None}, 0.5, 1, 0, id="f2p_missing_collection_error"),
        pytest.param({F2P[0]: "skipped"}, 0.5, 1, 0, id="f2p_skipped"),
        pytest.param({F2P[0]: "error"}, 0.5, 1, 0, id="f2p_setup_error"),
        pytest.param({F2P[0]: "xpassed"}, 0.5, 1, 0, id="f2p_xpassed"),
        pytest.param({P2P[1]: "xfailed"}, 0.0, 0, 1, id="p2p_xfailed"),
        pytest.param({F2P[0]: "failed", F2P[1]: "failed"}, 0.0, 2, 0, id="nop_like_all_f2p_fail"),
    ],
)
def test_reward(tmp_path, changes, reward, f2p_failed, p2p_failed):
    outcomes = {k: v for k, v in {**ALL_PASS, **changes}.items() if v is not None}
    code, out = run(tmp_path, outcomes)
    assert code == 0
    assert (out / "reward.txt").read_text() == f"{reward}\n"
    details = json.loads((out / "grading_details.json").read_text())
    assert details["reward"] == reward
    assert (details["f2p_failed"], details["p2p_failed"]) == (f2p_failed, p2p_failed)
    assert details["f2p_total"] == len(F2P) and details["p2p_total"] == len(P2P)
    if F2P[0] in changes and changes[F2P[0]] is None:
        assert details["f2p_failing"] == {F2P[0]: "missing"}


def test_no_outcomes_file_writes_no_reward(tmp_path, capsys):
    code, out = run(tmp_path, None)
    assert code != 0
    assert not (out / "reward.txt").exists()
    assert not (out / "grading_details.json").exists()
    assert "no reward written" in capsys.readouterr().err


def test_empty_f2p_is_an_error(tmp_path):
    code, out = run(tmp_path, ALL_PASS, f2p=[])
    assert code != 0
    assert not (out / "reward.txt").exists()


def test_malformed_outcomes_is_an_error(tmp_path):
    code, out = run(tmp_path, ["not", "a", "dict"])
    assert code != 0
    assert not (out / "reward.txt").exists()


def test_never_writes_reward_json(tmp_path):
    code, out = run(tmp_path, ALL_PASS)
    assert code == 0
    assert sorted(p.name for p in out.iterdir()) == ["grading_details.json", "reward.txt"]
