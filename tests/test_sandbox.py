import json
from pathlib import Path

from specforge.sandbox import docker


def test_run_tests_writes_inputs_and_builds_no_patch_command(monkeypatch):
    calls = []
    captured = {}

    monkeypatch.setattr(docker, "build_base", lambda: "specforge/click-base:test")
    monkeypatch.setattr(
        docker,
        "_config",
        lambda: {"base_commit": "a" * 40, "image": {"workdir": "/repo"}},
    )
    monkeypatch.setattr(docker, "_copy_harness", lambda dest: dest.mkdir(parents=True))
    monkeypatch.setattr(
        docker,
        "render",
        lambda template, **kwargs: f"template={template} workdir={kwargs['workdir']} features={kwargs['feature_tests']}",
    )

    def fake_run(args, **kwargs):
        calls.append((args, kwargs))
        tests_mount = next(arg for arg in args if arg.endswith(":/tests:ro"))
        logs_mount = next(arg for arg in args if arg.endswith(":/logs"))
        tests_dir = Path(tests_mount.removesuffix(":/tests:ro"))
        logs_dir = Path(logs_mount.removesuffix(":/logs"))
        captured["cmd"] = args
        captured["test_sh"] = (tests_dir / "test.sh").read_text(encoding="utf-8")
        captured["feature"] = (tests_dir / "test_feature.py").read_text(encoding="utf-8")
        captured["f2p"] = json.loads((tests_dir / "fail_to_pass.json").read_text(encoding="utf-8"))
        captured["p2p"] = json.loads((tests_dir / "pass_to_pass.json").read_text(encoding="utf-8"))
        verifier = logs_dir / "verifier"
        verifier.mkdir(parents=True)
        (verifier / "outcomes.json").write_text(json.dumps({"test_feature.py::test_fixed": "passed"}), encoding="utf-8")
        (verifier / "grading_details.json").write_text(
            json.dumps(
                {
                    "reward": 1.0,
                    "f2p_passed": 1,
                    "f2p_total": 1,
                    "p2p_failed": 0,
                    "p2p_total": 1,
                }
            ),
            encoding="utf-8",
        )

    monkeypatch.setattr(docker, "_run", fake_run)

    result = docker.run_tests(
        patch=None,
        test_files={"test_feature.py": "def test_fixed(): pass\n"},
        f2p={"test_feature.py::test_fixed"},
        p2p={"test_feature.py::test_existing"},
        network="none",
    )

    assert len(calls) == 1
    assert captured["cmd"][:4] == ["docker", "run", "--rm", "--network"]
    assert captured["cmd"][4] == "none"
    assert "/solution:ro" not in " ".join(captured["cmd"])
    assert captured["cmd"][-3:] == ["specforge/click-base:test", "bash", "-lc", "/tests/test.sh"][-3:]
    assert captured["cmd"][-1] == "/tests/test.sh"
    assert captured["feature"] == "def test_fixed(): pass\n"
    assert captured["f2p"] == ["test_feature.py::test_fixed"]
    assert captured["p2p"] == ["test_feature.py::test_existing"]
    assert "features=['test_feature.py']" in captured["test_sh"]
    assert result.reward == 1.0
    assert result.outcomes == {"test_feature.py::test_fixed": "passed"}
    assert result.f2p_passed == 1
    assert result.p2p_failed == 0


def test_run_tests_mounts_solution_and_applies_patch(monkeypatch):
    captured = {}

    monkeypatch.setattr(docker, "build_base", lambda: "specforge/click-base:test")
    monkeypatch.setattr(
        docker,
        "_config",
        lambda: {"base_commit": "b" * 40, "image": {"workdir": "/repo"}},
    )
    monkeypatch.setattr(docker, "_copy_harness", lambda dest: dest.mkdir(parents=True))
    monkeypatch.setattr(docker, "render", lambda *args, **kwargs: "#!/bin/sh\n")

    def fake_run(args, **kwargs):
        solution_mount = next(arg for arg in args if arg.endswith(":/solution:ro"))
        logs_mount = next(arg for arg in args if arg.endswith(":/logs"))
        solution_dir = Path(solution_mount.removesuffix(":/solution:ro"))
        logs_dir = Path(logs_mount.removesuffix(":/logs"))
        captured["cmd"] = args
        captured["patch"] = (solution_dir / "solution.patch").read_text(encoding="utf-8")
        verifier = logs_dir / "verifier"
        verifier.mkdir(parents=True)
        (verifier / "outcomes.json").write_text("{}", encoding="utf-8")
        (verifier / "grading_details.json").write_text(
            json.dumps(
                {
                    "reward": 0.0,
                    "f2p_passed": 0,
                    "f2p_total": 0,
                    "p2p_failed": 0,
                    "p2p_total": 0,
                }
            ),
            encoding="utf-8",
        )

    monkeypatch.setattr(docker, "_run", fake_run)

    docker.run_tests(
        patch="diff --git a/file.py b/file.py\n",
        test_files={},
        f2p=[],
        p2p=[],
        network="host",
    )

    assert captured["patch"] == "diff --git a/file.py b/file.py\n"
    assert captured["cmd"][4] == "host"
    assert any(arg.endswith(":/solution:ro") for arg in captured["cmd"])
    assert captured["cmd"][-1] == "git apply --verbose /solution/solution.patch && /tests/test.sh"


def test_run_task_reads_task_package_and_delegates(tmp_path, monkeypatch):
    task = tmp_path / "task"
    tests = task / "tests"
    solution = task / "solution"
    tests.mkdir(parents=True)
    solution.mkdir()
    (tests / "test_b.py").write_text("def test_b(): pass\n", encoding="utf-8")
    (tests / "test_a.py").write_text("def test_a(): pass\n", encoding="utf-8")
    (tests / "helper.py").write_text("ignored = True\n", encoding="utf-8")
    (tests / "fail_to_pass.json").write_text(json.dumps(["test_a.py::test_a"]), encoding="utf-8")
    (tests / "pass_to_pass.json").write_text(json.dumps(["test_b.py::test_b"]), encoding="utf-8")
    (solution / "solution.patch").write_text("patch contents", encoding="utf-8")
    expected = docker.Outcomes({}, 0.5, 1, 1, 0, 1)
    captured = {}

    def fake_run_tests(patch, test_files, f2p, p2p, network="none"):
        captured.update(
            patch=patch,
            test_files=test_files,
            f2p=f2p,
            p2p=p2p,
            network=network,
        )
        return expected

    monkeypatch.setattr(docker, "run_tests", fake_run_tests)

    result = docker.run_task(task, with_solution=True, network="host")

    assert result is expected
    assert captured == {
        "patch": "patch contents",
        "test_files": {
            "test_a.py": "def test_a(): pass\n",
            "test_b.py": "def test_b(): pass\n",
        },
        "f2p": ["test_a.py::test_a"],
        "p2p": ["test_b.py::test_b"],
        "network": "host",
    }
