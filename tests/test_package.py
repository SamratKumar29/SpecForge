import tomllib
from pathlib import Path

import pytest

from specforge import cli
from specforge.jsonio import read_json
from specforge.models import ReferenceSolution, TaskSpec, TestSuite
from specforge.package.packager import package_task

GOLDEN = Path(__file__).parent.parent / "fixtures" / "golden_task"


class FakeAdapter:
    repo_url = "https://github.com/pallets/click"
    license = "BSD-3-Clause"

    def __init__(self, tag, sha):
        self._ref = (tag, sha)

    def base_ref(self):
        return self._ref

    def workdir(self):
        return "/app"

    def render_dockerfile(self):
        return "FROM scratch\n"

    def feature_test_path(self, slug):
        return f"tests/test_sf_{slug}.py"


def _load():
    data = read_json(GOLDEN / "spec.json")
    return (
        TaskSpec.model_validate(data["spec"]),
        TestSuite.model_validate(data["suite"]),
        ReferenceSolution.model_validate(data["solution"]),
        data["metadata"],
    )


def _package(out, **overrides):
    spec, suite, solution, metadata = _load()
    spec = spec.model_copy(update=overrides.get("spec", {}))
    suite = suite.model_copy(update=overrides.get("suite", {}))
    return package_task(spec, suite, solution, FakeAdapter(*overrides.get("ref", (spec.base_tag, spec.base_commit))), out, metadata)


def _files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_matches_golden_except_adapter_rendered_dockerfile(tmp_path):
    out = _package(tmp_path / "t")
    got, want = _files(out), _files(GOLDEN)
    want.pop("spec.json")
    assert got.pop("environment/Dockerfile") == b"FROM scratch\n"
    want.pop("environment/Dockerfile")
    assert got == want


def test_is_deterministic_and_host_independent(tmp_path):
    a, b = _package(tmp_path / "a"), _package(tmp_path / "b")
    assert _files(a) == _files(b)
    for name, content in _files(a).items():
        assert str(tmp_path).encode() not in content, name


def test_task_toml_records_base_commit_and_extra_metadata(tmp_path):
    toml = tomllib.loads((_package(tmp_path / "t") / "task.toml").read_text())
    spec, _, _, metadata = _load()
    assert toml["metadata"]["base_commit"] == spec.base_commit
    assert toml["metadata"]["hand_built"] is True
    assert toml["verifier"]["environment_mode"] == "shared"
    assert metadata["generator"] == "hand-built"


def test_refuses_non_empty_output(tmp_path):
    (tmp_path / "x").write_text("keep")
    with pytest.raises(FileExistsError):
        _package(tmp_path)


def test_rejects_filename_not_matching_slug(tmp_path):
    with pytest.raises(ValueError, match="does not match slug"):
        _package(tmp_path / "t", suite={"filename": "test_other.py"})


def test_rejects_base_ref_mismatch(tmp_path):
    with pytest.raises(ValueError, match="base ref"):
        _package(tmp_path / "t", ref=("8.5.1", "b" * 40))


def test_cli_package_requires_click_checkout(tmp_path, capsys):
    rc = cli.main(["package", "--from", str(GOLDEN / "spec.json"), "--out", str(tmp_path / "o"), "--repo", str(tmp_path)])
    assert rc == 1
    assert "no click checkout" in capsys.readouterr().err
