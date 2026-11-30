import json
import os
import subprocess
import sys

from specforge.harness import HARNESS_DIR, render

SAMPLE_TESTS = """
import pytest

@pytest.fixture
def bad_setup():
    raise RuntimeError("setup")

@pytest.fixture
def bad_teardown():
    yield
    raise RuntimeError("teardown")

def test_pass(): pass
def test_fail(): assert False
def test_skip(): pytest.skip("skip")
@pytest.mark.xfail(reason="x")
def test_xfail(): assert False
@pytest.mark.xfail(reason="x")
def test_xpass(): pass
def test_setup_error(bad_setup): pass
def test_teardown_error(bad_teardown): pass
"""


def test_outcome_plugin_records_every_outcome(tmp_path):
    (tmp_path / "test_mod.py").write_text(SAMPLE_TESTS)
    (tmp_path / "test_broken.py").write_text("import no_such_module_sf\n")
    out = tmp_path / "outcomes.json"
    env = {**os.environ, "PYTHONPATH": str(HARNESS_DIR), "SF_OUTCOMES": str(out)}
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcome_plugin",
         "--continue-on-collection-errors", "-W", "error", "--rootdir", str(tmp_path),
         str(tmp_path)],
        cwd=tmp_path, env=env, capture_output=True, text=True,
    )
    assert "warning" not in proc.stdout.lower(), proc.stdout
    assert json.loads(out.read_text()) == {
        "test_broken.py": "collection_error",
        "test_mod.py::test_fail": "failed",
        "test_mod.py::test_pass": "passed",
        "test_mod.py::test_setup_error": "error",
        "test_mod.py::test_skip": "skipped",
        "test_mod.py::test_teardown_error": "error",
        "test_mod.py::test_xfail": "xfailed",
        "test_mod.py::test_xpass": "xpassed",
    }


def test_scripts_render_to_valid_bash(tmp_path):
    ctx = {"workdir": "/app", "base_commit": "a" * 40, "feature_tests": ["test_sf_x.py"]}
    for name in ("test.sh.j2", "solve.sh.j2"):
        text = render(name, **ctx)
        assert "{{" not in text and "{%" not in text
        script = tmp_path / name.removesuffix(".j2")
        script.write_text(text)
        subprocess.run(["bash", "-n", str(script)], check=True)
    test_sh = (tmp_path / "test.sh").read_text()
    assert f"git checkout -q {'a' * 40} -- tests" in test_sh
    assert 'cp "/tests/test_sf_x.py" "tests/test_sf_x.py"' in test_sh
    assert "--continue-on-collection-errors" in test_sh
    assert "reward.json" not in test_sh
