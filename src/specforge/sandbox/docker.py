"""Docker CLI sandbox for building and validating click task packages."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import tomllib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from specforge.adapters.click.adapter import ClickAdapter
from specforge.harness import HARNESS_DIR, RUNTIME_FILES, render

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "config" / "click.toml"
BASELINE_RUNS = 3


@dataclass(frozen=True)
class Outcomes:
    """Raw pytest outcomes from one sandbox run, plus computed reward."""

    outcomes: dict[str, str]
    reward: float
    f2p_passed: int
    f2p_total: int
    p2p_failed: int
    p2p_total: int


def _run(args: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, text=True, **kwargs)


def _config() -> dict:
    return tomllib.loads(CONFIG.read_text(encoding="utf-8"))


def _base_commit() -> str:
    return _config()["base_commit"]


def _image_name(base_commit: str | None = None) -> str:
    sha = base_commit or _base_commit()
    return f"specforge/click-base:{sha[:12]}"


def build_base() -> str:
    """Build the click base image unless it already exists; return its tag."""
    adapter = ClickAdapter(repo=ROOT / "work" / "click", config=CONFIG)
    _, sha = adapter.base_ref()
    image = _image_name(sha)
    exists = _run(["docker", "image", "inspect", image], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if exists.returncode == 0:
        return image

    out = ROOT / "work" / "baseline" / sha
    out.mkdir(parents=True, exist_ok=True)
    dockerfile = out / "Dockerfile"
    dockerfile.write_text(adapter.render_dockerfile(), encoding="utf-8")
    _run(["docker", "build", "-q", "-t", image, "-f", str(dockerfile), str(out)], check=True)
    return image


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _copy_harness(dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for name in RUNTIME_FILES:
        shutil.copyfile(HARNESS_DIR / name, dest / name)


def _stable_passed(path: Path) -> set[str]:
    outcomes = json.loads(path.read_text(encoding="utf-8"))
    return {nodeid for nodeid, outcome in outcomes.items() if outcome == "passed"}


def _reward_details(out_dir: Path) -> tuple[dict[str, str], dict]:
    outcomes = json.loads((out_dir / "outcomes.json").read_text(encoding="utf-8"))
    details = json.loads((out_dir / "grading_details.json").read_text(encoding="utf-8"))
    return outcomes, details


def _as_outcomes(outcomes: dict[str, str], details: dict) -> Outcomes:
    return Outcomes(
        outcomes=outcomes,
        reward=details["reward"],
        f2p_passed=details["f2p_passed"],
        f2p_total=details["f2p_total"],
        p2p_failed=details["p2p_failed"],
        p2p_total=details["p2p_total"],
    )


def baseline_p2p() -> list[str]:
    """Return cached stable upstream P2P tests, creating the cache when needed."""
    sha = _base_commit()
    out = ROOT / "work" / "baseline" / sha
    cache = out / "p2p.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))

    image = build_base()
    out.mkdir(parents=True, exist_ok=True)
    for i in range(1, BASELINE_RUNS + 1):
        outcome_file = out / f"outcomes{i}.json"
        log_file = out / f"run{i}.log"
        outcome_file.unlink(missing_ok=True)
        with log_file.open("w", encoding="utf-8") as log:
            _run(
                [
                    "docker", "run", "--rm", "--network", "none",
                    "-v", f"{HARNESS_DIR}:/harness:ro",
                    "-v", f"{out}:/out",
                    "-e", "PYTHONPATH=/harness",
                    "-e", f"SF_OUTCOMES=/out/outcomes{i}.json",
                    image,
                    "python", "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcome_plugin", "-q", "-rfE",
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )
    stable = sorted(set.intersection(*(_stable_passed(out / f"outcomes{i}.json") for i in range(1, BASELINE_RUNS + 1))))
    _write_json(cache, stable)
    return stable


def run_tests(
    patch: str | None,
    test_files: Mapping[str, str],
    f2p: Iterable[str],
    p2p: Iterable[str],
    network: str = "none",
) -> Outcomes:
    """Run the Harbor verifier script in the base image and return computed outcomes."""
    image = build_base()
    cfg = _config()
    sha = cfg["base_commit"]
    workdir = cfg["image"]["workdir"]
    feature_tests = sorted(test_files)
    # The container runs as root and writes root-owned files into the mounted logs/,
    # so host-side cleanup can fail; the outcomes are already read at that point.
    with tempfile.TemporaryDirectory(prefix="specforge-sandbox-", ignore_cleanup_errors=True) as td:
        tmp = Path(td)
        tests_dir = tmp / "tests"
        harness_dir = tests_dir / "harness"
        logs_dir = tmp / "logs"
        solution_dir = tmp / "solution"
        tests_dir.mkdir()
        logs_dir.mkdir()
        solution_dir.mkdir()
        for name, content in test_files.items():
            (tests_dir / name).write_text(content, encoding="utf-8")
        _write_json(tests_dir / "fail_to_pass.json", sorted(f2p))
        _write_json(tests_dir / "pass_to_pass.json", sorted(p2p))
        _copy_harness(harness_dir)
        test_sh = tests_dir / "test.sh"
        test_sh.write_text(render("test.sh.j2", workdir=workdir, base_commit=sha, feature_tests=feature_tests), encoding="utf-8")
        test_sh.chmod(0o755)
        if patch is not None:
            (solution_dir / "solution.patch").write_text(patch, encoding="utf-8")

        cmd = [
            "docker", "run", "--rm", "--network", network,
            "-v", f"{tests_dir}:/tests:ro",
            "-v", f"{logs_dir}:/logs",
        ]
        if patch is not None:
            cmd += ["-v", f"{solution_dir}:/solution:ro"]
        cmd += [image, "bash", "-lc"]
        if patch is None:
            cmd.append("/tests/test.sh")
        else:
            cmd.append(f"git apply --verbose /solution/solution.patch && /tests/test.sh")
        _run(cmd, check=True)
        outcomes, details = _reward_details(logs_dir / "verifier")
        return _as_outcomes(outcomes, details)


def run_task(task: Path, with_solution: bool = False, network: str = "none") -> Outcomes:
    """Run a task directory using its tests and optional reference patch."""
    task = Path(task)
    test_files = {
        path.name: path.read_text(encoding="utf-8")
        for path in sorted((task / "tests").glob("test_*.py"))
    }
    f2p = json.loads((task / "tests" / "fail_to_pass.json").read_text(encoding="utf-8"))
    p2p = json.loads((task / "tests" / "pass_to_pass.json").read_text(encoding="utf-8"))
    patch = None
    if with_solution:
        patch = (task / "solution" / "solution.patch").read_text(encoding="utf-8")
    return run_tests(patch, test_files, f2p, p2p, network=network)
