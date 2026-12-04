import json
import shutil
import tomllib
from pathlib import Path

import pytest

from specforge.jsonio import read_json
from specforge.models import TaskSpec
from specforge.validate.static import check_task
from specforge.validate.test_lint import is_message_like, lint_tests

ROOT = Path(__file__).parent.parent
GOLDEN = ROOT / "fixtures" / "golden_task"
REPO = ROOT / "work" / "click"
CFG = tomllib.loads((ROOT / "config" / "click.toml").read_text(encoding="utf-8"))
needs_checkout = pytest.mark.skipif(not (REPO / "LICENSE.txt").exists(), reason="run `make clone`")


class FakeAdapter:
    cfg = CFG
    feature_path = None

    def base_ref(self):
        return CFG["tag"], CFG["base_commit"]

    def workdir(self):
        return "/app"

    def allowed_patch_paths(self):
        return ["src/click/", "docs/", "CHANGES.md"]

    def feature_test_path(self, slug):
        return self.feature_path or f"tests/test_sf_{slug}.py"


SPEC = TaskSpec.model_validate(read_json(GOLDEN / "spec.json")["spec"])
BASELINE = json.loads((GOLDEN / "tests/pass_to_pass.json").read_text(encoding="utf-8"))


@pytest.fixture
def task(tmp_path):
    dest = tmp_path / "task"
    shutil.copytree(GOLDEN, dest)
    return dest


def checks(task, spec=SPEC, baseline=BASELINE, adapter=None):
    found = check_task(task, adapter or FakeAdapter(), REPO, spec, baseline)
    return {f.check for f in found if f.check != "checkout"}


def edit(path, fn):
    path.write_text(fn(path.read_text(encoding="utf-8")), encoding="utf-8")


def lint(source, **kw):
    args = dict(requirement_ids=["R1"], interface_text="", exact_strings=[], new_names=[])
    args.update(kw)
    return {f.check for f in lint_tests(source, **args)}


TESTS_OK = "\n".join(f"# covers: R1\ndef test_{i}():\n    pass\n" for i in range(6))


@needs_checkout
def test_golden_passes_every_check(task):
    assert check_task(task, FakeAdapter(), REPO, SPEC, BASELINE) == []


def test_missing_file_fails_layout(task):
    (task / "tests/test.sh").unlink()
    assert "layout" in checks(task)


def test_second_feature_test_file_fails_layout(task):
    shutil.copy(task / "tests/test_sf_path_extensions.py", task / "tests/test_sf_other.py")
    assert "layout" in checks(task)


def test_unparsable_toml_fails_toml(task):
    (task / "task.toml").write_text("[metadata\n", encoding="utf-8")
    assert "toml" in checks(task)


@pytest.mark.parametrize("value", ["b" * 40, "cf19179", "CF19179E8E2FD54C601378CEC9E0D21BB12B6FB1"])
def test_wrong_base_commit_fails(task, value):
    edit(task / "task.toml", lambda t: t.replace(CFG["base_commit"], value))
    assert "base_commit" in checks(task)


@pytest.mark.parametrize("line", ["COPY . /app", "COPY src ./src", "ADD x.tar /app/x"])
def test_copy_into_workdir_fails_dockerfile(task, line):
    edit(task / "environment/Dockerfile", lambda t: t + line + "\n")
    assert "dockerfile" in checks(task)


def test_copy_elsewhere_is_allowed(task):
    edit(task / "environment/Dockerfile", lambda t: t + "COPY x /opt/x\n")
    assert "dockerfile" not in checks(task)


@pytest.mark.parametrize("path", ["tests/test_x.py", "setup.cfg", "src/other/x.py"])
def test_patch_outside_allowed_paths_fails(task, path):
    extra = f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n@@ -0,0 +1 @@\n+x\n"
    edit(task / "solution/solution.patch", lambda t: t + extra)
    assert "patch_paths" in checks(task)


@needs_checkout
def test_patch_that_does_not_apply_fails(task):
    edit(task / "solution/solution.patch", lambda t: t.replace("## Version 8.5.1", "## Version 0.0.0", 1))
    assert "patch_apply" in checks(task)


@needs_checkout
def test_existing_feature_filename_fails():
    adapter = FakeAdapter()
    adapter.feature_path = "tests/test_options.py"
    found = {f.check for f in check_task(GOLDEN, adapter, REPO, SPEC, BASELINE)}
    assert "feature_filename" in found


def test_unsorted_f2p_fails(task):
    f = task / "tests/fail_to_pass.json"
    f.write_text(json.dumps(sorted(json.loads(f.read_text()), reverse=True)), encoding="utf-8")
    assert "f2p_p2p" in checks(task)


def test_overlapping_f2p_p2p_fails(task):
    f2p = json.loads((task / "tests/fail_to_pass.json").read_text())
    p2p = sorted(BASELINE + [f2p[0]])
    (task / "tests/pass_to_pass.json").write_text(json.dumps(p2p), encoding="utf-8")
    assert "f2p_p2p" in checks(task, baseline=p2p)


def test_p2p_differing_from_baseline_fails(task):
    assert "f2p_p2p" in checks(task, baseline=BASELINE[:-1])


def test_patch_line_in_instruction_fails_leak(task):
    edit(task / "instruction.md", lambda t: t + "\nst: os.stat_result | None = os.stat(rv)\n")
    assert "leak" in checks(task)


def test_signature_in_interface_section_is_not_a_leak(task):
    assert "leak" not in checks(task)


def test_forbidden_import_fails_lint(task):
    edit(task / "tests/test_sf_path_extensions.py", lambda t: "import socket\n" + t)
    assert "lint_imports" in checks(task)


def test_private_click_access_fails_lint(task):
    edit(task / "tests/test_sf_path_extensions.py", lambda t: t + "\n_x = click._compat\n")
    assert "lint_private" in checks(task)


def test_missing_covers_comment_fails_lint(task):
    edit(task / "tests/test_sf_path_extensions.py", lambda t: t.replace("# covers: R7\n", "", 1))
    assert "lint_covers" in checks(task)


def test_uncovered_requirement_fails_lint(task):
    extra = SPEC.requirements[0].model_copy(update={"id": "R8"})
    spec = SPEC.model_copy(update={"requirements": SPEC.requirements + [extra]})
    assert "lint_covers" in checks(task, spec=spec)


def test_unlisted_message_fails_lint(task):
    edit(task / "tests/test_sf_path_extensions.py", lambda t: t + '\n\ndef test_extra():\n    assert "Totally new message" in ""\n')
    assert "lint_strings" in checks(task)


@needs_checkout
def test_new_name_missing_from_interface_fails_lint(task):
    spec = SPEC.model_copy(update={"interface": []})
    assert "lint_interface" in checks(task, spec=spec)


def test_test_count_bounds():
    assert "lint_test_count" not in lint(TESTS_OK)
    assert "lint_test_count" in lint(TESTS_OK.split("\n\n")[0])
    many = "\n".join(f"# covers: R1\ndef test_{i}():\n    pass\n" for i in range(21))
    assert "lint_test_count" in lint(many)


def test_covers_with_unknown_id_fails():
    assert "lint_covers" in lint(TESTS_OK.replace("R1", "R9", 1))


def test_allowed_imports_pass():
    src = "import os\nimport click\nfrom click.testing import CliRunner\nimport pytest\nfrom pathlib import Path\n"
    assert "lint_imports" not in lint(src + TESTS_OK)


@pytest.mark.parametrize("mod", ["socket", "urllib.request", "http.client", "requests", "subprocess", "click.types"])
def test_disallowed_imports(mod):
    assert "lint_imports" in lint(f"import {mod}\n" + TESTS_OK)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("json", False),
        ("--name", False),
        ("5", False),
        ("value=notes.txt", False),
        ("Invalid value", True),
        ("must be one of: a, b", True),
        ("Error:", True),
    ],
)
def test_a13_predicate(text, expected):
    assert is_message_like(text) is expected


def test_exempt_literals_are_not_checked_and_listed_ones_pass():
    body = 'def test_a():\n    assert "json" in x and "--name" in x and "Invalid value" in x\n'
    assert "lint_strings" in lint(TESTS_OK + body)
    assert "lint_strings" not in lint(TESTS_OK + body, exact_strings=["Invalid value"])
    assert "lint_strings" not in lint(TESTS_OK + 'def test_b():\n    assert "json" in x\n')
    assert "lint_strings" not in lint(TESTS_OK + 'def test_c():\n    assert "does not exist" not in x\n')
