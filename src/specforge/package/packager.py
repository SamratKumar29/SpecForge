"""Write a Harbor task package from (TaskSpec, TestSuite, ReferenceSolution, adapter). Deterministic."""

import shutil
from pathlib import Path

import jinja2

from specforge.harness import HARNESS_DIR, RUNTIME_FILES, render
from specforge.jsonio import write_json
from specforge.models import ReferenceSolution, TaskSpec, TestSuite

_ENV = jinja2.Environment(
    loader=jinja2.FileSystemLoader(Path(__file__).parent / "templates"),
    undefined=jinja2.StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)


def _write(path: Path, text: str, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    if executable:
        path.chmod(0o755)


def package_task(
    spec: TaskSpec,
    suite: TestSuite,
    solution: ReferenceSolution,
    adapter,
    out: Path,
    metadata: dict | None = None,
) -> Path:
    """Write the task package into `out` (the task directory itself); refuses a non-empty `out`."""
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"{out} exists and is not empty")
    if Path(adapter.feature_test_path(spec.slug)).name != suite.filename:
        raise ValueError(f"suite.filename {suite.filename!r} does not match slug {spec.slug!r}")
    tag, sha = adapter.base_ref()
    if (spec.base_tag, spec.base_commit) != (tag, sha):
        raise ValueError("spec base_tag/base_commit differ from the adapter's base ref")

    workdir = adapter.workdir()
    _write(out / "instruction.md", _ENV.get_template("instruction.md.j2").render(spec=spec))
    _write(out / "task.toml", _ENV.get_template("task.toml.j2").render(
        spec=spec, repo_url=adapter.repo_url, license=adapter.license, workdir=workdir,
        extra=metadata if metadata is not None else {"generator": "specforge"},
    ))
    _write(out / "environment/Dockerfile", adapter.render_dockerfile())
    _write(out / "solution/solve.sh", render("solve.sh.j2", workdir=workdir), executable=True)
    _write(out / "solution/solution.patch", solution.patch)
    _write(out / "tests/test.sh", render(
        "test.sh.j2", workdir=workdir, base_commit=sha, feature_tests=[suite.filename]), executable=True)
    for name in RUNTIME_FILES:
        (out / "tests/harness").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HARNESS_DIR / name, out / "tests/harness" / name)
    _write(out / "tests" / suite.filename, suite.content)
    write_json(out / "tests/fail_to_pass.json", sorted(suite.fail_to_pass))
    write_json(out / "tests/pass_to_pass.json", sorted(suite.pass_to_pass))
    return out
