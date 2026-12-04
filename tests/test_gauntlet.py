import json
from pathlib import Path

import pytest

from specforge.jsonio import read_json
from specforge.sandbox.docker import RunResult
from specforge.validate import harbor_runner
from specforge.validate.gauntlet import run_gauntlet
from test_static import BASELINE, GOLDEN, REPO, SPEC, FakeAdapter, needs_checkout

DETAILS = {"f2p_passed": 13, "f2p_total": 13, "p2p_failed": 0, "p2p_total": len(BASELINE)}
NOP_DETAILS = {**DETAILS, "f2p_passed": 0}


def fake_harbor(reward_by_agent, details_by_agent):
    calls = []

    def fn(task_dir, agent, out_dir):
        calls.append(agent)
        trial = out_dir / "job" / "trial"
        (trial / "verifier").mkdir(parents=True)
        (trial / "result.json").write_text("{}", encoding="utf-8")
        return harbor_runner.HarborRun(reward_by_agent[agent], details_by_agent[agent], None, trial)

    fn.calls = calls
    return fn


def gauntlet(tmp_path, harbor, sandbox_reward=1.0, baseline=BASELINE):
    sandbox_calls = []

    def sandbox(adapter, patch, files, f2p, p2p, network="none"):
        sandbox_calls.append(network)
        return RunResult(sandbox_reward, {}, DETAILS, "")

    result = run_gauntlet(
        GOLDEN, SPEC, FakeAdapter(), REPO, evidence=tmp_path / "ev", work=tmp_path / "w", runs=tmp_path / "runs",
        harbor_fn=harbor, baseline_fn=lambda a, w: baseline, build_fn=lambda a, w: "img", sandbox_fn=sandbox,
        version_fn=lambda: "0.25.0",
    )
    return result, sandbox_calls


GOOD = ({"nop": 0.0, "oracle": 1.0}, {"nop": NOP_DETAILS, "oracle": DETAILS})


@needs_checkout
def test_all_p0_checks_pass_and_evidence_is_written(tmp_path):
    harbor = fake_harbor(*GOOD)
    result, sandbox_calls = gauntlet(tmp_path, harbor)
    assert result.p0_passed
    assert [c.name for c in result.checks] == ["static", "base_suite", "nop", "oracle_1", "oracle_2", "oracle_3", "no_network"]
    assert harbor.calls == ["nop", "oracle", "oracle", "oracle"]
    assert sandbox_calls == ["none"]
    written = read_json(tmp_path / "ev" / "validation" / f"{SPEC.task_id}.json")
    assert written["p0_passed"] is True and written["harbor_version"] == "0.25.0"


@needs_checkout
def test_nop_with_failing_regression_tests_fails_and_skips_the_rest(tmp_path):
    bad = {**NOP_DETAILS, "p2p_failed": 1}
    result, sandbox_calls = gauntlet(tmp_path, fake_harbor(GOOD[0], {**GOOD[1], "nop": bad}))
    status = {c.name: c.status for c in result.checks}
    assert status["nop"] == "fail" and status["oracle_1"] == "skipped" and status["no_network"] == "skipped"
    assert not result.p0_passed and sandbox_calls == []


@needs_checkout
def test_oracle_reward_below_one_fails(tmp_path):
    result, _ = gauntlet(tmp_path, fake_harbor({"nop": 0.0, "oracle": 0.5}, GOOD[1]))
    assert {c.name: c.status for c in result.checks}["oracle_1"] == "fail"


@needs_checkout
def test_baseline_mismatch_fails_static(tmp_path):
    result, _ = gauntlet(tmp_path, fake_harbor(*GOOD), baseline=BASELINE[:-1])
    assert result.checks[0].status == "fail" and not result.p0_passed


@needs_checkout
def test_failed_no_network_run_fails(tmp_path):
    result, _ = gauntlet(tmp_path, fake_harbor(*GOOD), sandbox_reward=0.0)
    assert result.checks[-1].status == "fail"


def test_run_harbor_reads_reward_and_copies_logs(tmp_path, monkeypatch):
    def fake_run(cmd, **kw):
        trial = Path(cmd[cmd.index("-o") + 1]) / "job" / "t__abc1234"
        (trial / "verifier").mkdir(parents=True)
        (trial / "result.json").write_text(json.dumps({"verifier_result": {"rewards": {"reward": 1.0}}}))
        (trial / "verifier" / "grading_details.json").write_text('{"p2p_failed": 0}')
        (trial / "verifier" / "reward.txt").write_text("1.0")
        fake_run.cmd = cmd
        return type("P", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    monkeypatch.setattr(harbor_runner.subprocess, "run", fake_run)
    run = harbor_runner.run_harbor(GOLDEN, "oracle", tmp_path / "o")
    assert run.reward == 1.0 and run.details == {"p2p_failed": 0} and run.exception is None
    assert fake_run.cmd[1:] == ["run", "-p", str(GOLDEN), "-a", "oracle", "-k", "1", "-o", str(tmp_path / "o"), "--no-delete", "-y"]
    dest = harbor_runner.copy_logs(run, tmp_path / "logs")
    assert sorted(p.name for p in dest.iterdir()) == ["grading_details.json", "result.json", "reward.txt"]


def test_run_harbor_without_a_trial_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(harbor_runner.subprocess, "run", lambda *a, **k: type("P", (), {"returncode": 1, "stdout": "", "stderr": "boom"})())
    with pytest.raises(harbor_runner.HarborError, match="expected one trial"):
        harbor_runner.run_harbor(GOLDEN, "nop", tmp_path / "o")
