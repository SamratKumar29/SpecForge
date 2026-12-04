import json
import subprocess
from pathlib import Path

import pytest

from specforge import cli
from specforge.harness import compute_reward
from specforge.sandbox import docker

SHA = "a" * 40


class FakeAdapter:
    def base_ref(self):
        return "8.5.1", SHA

    def workdir(self):
        return "/app"

    def render_dockerfile(self):
        return "FROM scratch\n"


def _mounts(cmd):
    return {v.split(":")[1]: v.split(":")[0] for i, v in enumerate(cmd) if cmd[i - 1] == "-v"}


def _completed(cmd, rc=0, out=""):
    return subprocess.CompletedProcess(cmd, rc, out, "")


def test_build_base_renders_dockerfile_and_tags_image(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(docker.subprocess, "run", lambda cmd, **kw: calls.append(cmd) or _completed(cmd))
    assert docker.build_base(FakeAdapter(), tmp_path) == f"specforge/click-base:{SHA[:12]}"
    assert (tmp_path / "baseline" / SHA / "Dockerfile").read_text() == "FROM scratch\n"
    assert calls[0][:4] == ["docker", "build", "-q", "-t"]


def test_build_base_failure_raises(monkeypatch, tmp_path):
    monkeypatch.setattr(docker.subprocess, "run", lambda cmd, **kw: _completed(cmd, rc=1))
    with pytest.raises(docker.SandboxError):
        docker.build_base(FakeAdapter(), tmp_path)


def test_baseline_p2p_intersects_runs_and_caches(monkeypatch, tmp_path):
    runs = [
        {"t::a": "passed", "t::b": "passed", "t::c": "xfailed"},
        {"t::a": "passed", "t::b": "failed", "t::c": "passed"},
        {"t::a": "passed", "t::b": "passed", "t::c": "passed"},
    ]
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        if cmd[1] == "run":
            env = {cmd[i + 1].split("=")[0]: cmd[i + 1].split("=", 1)[1] for i, v in enumerate(cmd) if v == "-e"}
            out = Path(_mounts(cmd)["/out"]) / Path(env["SF_OUTCOMES"]).name
            out.write_text(json.dumps(runs[len([c for c in calls if c[1] == "run"]) - 1]))
        return _completed(cmd)

    monkeypatch.setattr(docker.subprocess, "run", fake_run)
    assert docker.baseline_p2p(FakeAdapter(), tmp_path) == ["t::a"]
    assert all("none" in c for c in calls if c[1] == "run")
    assert json.loads((tmp_path / "baseline" / SHA / "p2p.json").read_text()) == ["t::a"]
    n = len(calls)
    assert docker.baseline_p2p(FakeAdapter(), tmp_path) == ["t::a"]
    assert len(calls) == n


def _fake_container(outcomes, seen):
    """Stands in for `docker run`: writes outcomes, then runs the real compute_reward."""

    def fake_run(cmd, **kw):
        mounts = _mounts(cmd)
        tests, logs = Path(mounts["/tests"]), Path(mounts["/logs/verifier"])
        seen.update(cmd=cmd, test_sh=(tests / "test.sh").read_text(), mounts=mounts)
        (logs / "outcomes.json").write_text(json.dumps(outcomes))
        compute_reward.main([
            "--outcomes", str(logs / "outcomes.json"),
            "--f2p", str(tests / "fail_to_pass.json"), "--p2p", str(tests / "pass_to_pass.json"),
            "--out-dir", str(logs),
        ])
        return _completed(cmd)

    return fake_run


@pytest.mark.parametrize(
    "outcomes, expected",
    [
        ({"f::1": "passed", "f::2": "passed", "p::1": "passed"}, 1.0),
        ({"f::1": "passed", "f::2": "failed", "p::1": "passed"}, 0.5),
        ({"f::1": "passed", "f::2": "passed", "p::1": "failed"}, 0.0),
        ({"f::1": "skipped", "f::2": "xfailed"}, 0.0),
    ],
)
def test_run_tests_uses_harness_reward(monkeypatch, outcomes, expected):
    seen = {}
    monkeypatch.setattr(docker.subprocess, "run", _fake_container(outcomes, seen))
    res = docker.run_tests(FakeAdapter(), "diff\n", {"test_sf_x.py": "pass\n"}, ["f::2", "f::1"], ["p::1"])
    assert res.reward == expected
    assert res.outcomes == outcomes
    assert seen["cmd"][seen["cmd"].index("--network") + 1] == "none"
    assert seen["cmd"][-1] == "bash /solution/solve.sh; bash /tests/test.sh"
    assert f"git checkout -q {SHA} -- tests" in seen["test_sh"]
    assert 'cp "/tests/test_sf_x.py"' in seen["test_sh"]


def test_run_tests_without_patch_skips_solve(monkeypatch):
    seen = {}
    monkeypatch.setattr(docker.subprocess, "run", _fake_container({"f::1": "failed"}, seen))
    res = docker.run_tests(FakeAdapter(), None, {}, ["f::1"], [])
    assert res.reward == 0.0
    assert seen["cmd"][-1] == "bash /tests/test.sh"


def test_run_tests_without_reward_raises(monkeypatch):
    monkeypatch.setattr(docker.subprocess, "run", lambda cmd, **kw: _completed(cmd, rc=125, out="boom"))
    with pytest.raises(docker.SandboxError, match="no reward"):
        docker.run_tests(FakeAdapter(), None, {}, ["f::1"], [])


def test_sandbox_run_cli(monkeypatch, capsys):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    task = root / "fixtures" / "golden_task"
    if not (root / "work" / "click" / "LICENSE.txt").exists():
        pytest.skip("run `make clone` first")
    got = {}

    def fake_run_tests(adapter, patch, test_files, f2p, p2p, network="none"):
        got.update(patch=patch, files=sorted(test_files), network=network, f2p=len(f2p))
        return docker.RunResult(1.0, {}, {"f2p_passed": 1, "f2p_total": 1, "p2p_failed": 0, "p2p_total": 2}, "")

    monkeypatch.setattr(docker, "build_base", lambda adapter, work=Path("work"): "img")
    monkeypatch.setattr(docker, "run_tests", fake_run_tests)
    assert cli.main(["sandbox", "run", str(task), "--with-solution"]) == 0
    assert capsys.readouterr().out.splitlines()[0] == "reward 1.0"
    assert got["patch"].startswith("diff --git") and got["files"] == ["test_sf_path_extensions.py"]
    assert got["network"] == "none" and got["f2p"] == 13
    assert cli.main(["sandbox", "run", str(task)]) == 0
    assert got["patch"] is None
