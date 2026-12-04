"""Docker sandbox: runs the same test.sh/solve.sh/compute_reward.py that Harbor runs.

Reward logic is not reimplemented here: run_tests() renders the harness templates,
mounts them at /tests and /solution like Harbor does, and reads the files test.sh writes.
"""

import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from specforge.harness import HARNESS_DIR, RUNTIME_FILES, render
from specforge.jsonio import read_json, write_json

BASELINE_RUNS = 3


class SandboxError(RuntimeError):
    pass


@dataclass
class RunResult:
    reward: float
    outcomes: dict[str, str]
    details: dict
    log: str


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def image_name(adapter) -> str:
    return f"specforge/click-base:{adapter.base_ref()[1][:12]}"


def build_base(adapter, work: Path = Path("work")) -> str:
    """Build specforge/click-base:<sha12> from the rendered Dockerfile; returns the image name."""
    image = image_name(adapter)
    ctx = work / "baseline" / adapter.base_ref()[1]
    ctx.mkdir(parents=True, exist_ok=True)
    (ctx / "Dockerfile").write_text(adapter.render_dockerfile(), encoding="utf-8")
    proc = _run(["docker", "build", "-q", "-t", image, "-f", str(ctx / "Dockerfile"), str(ctx)])
    if proc.returncode != 0:
        raise SandboxError(f"docker build failed:\n{proc.stderr[-2000:]}")
    return image


def baseline_p2p(adapter, work: Path = Path("work"), runs: int = BASELINE_RUNS) -> list[str]:
    """Tests that passed in every one of `runs` full-suite runs; cached in work/baseline/<sha>/p2p.json."""
    sha = adapter.base_ref()[1]
    out = (work / "baseline" / sha).resolve()
    cache = out / "p2p.json"
    if cache.exists():
        return read_json(cache)
    image = build_base(adapter, work)
    passed_sets = []
    for i in range(1, runs + 1):
        outcomes_file = out / f"outcomes{i}.json"
        outcomes_file.unlink(missing_ok=True)
        proc = _run([
            "docker", "run", "--rm", "--network", "none",
            "-v", f"{HARNESS_DIR}:/harness:ro", "-v", f"{out}:/out",
            "-e", "PYTHONPATH=/harness", "-e", f"SF_OUTCOMES=/out/outcomes{i}.json",
            image, "python", "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcome_plugin", "-q", "-rfE",
        ])
        (out / f"run{i}.log").write_text(proc.stdout + proc.stderr, encoding="utf-8")
        if proc.returncode != 0:
            raise SandboxError(f"baseline run {i} failed, see {out / f'run{i}.log'}")
        outcomes = read_json(outcomes_file)
        passed_sets.append({k for k, v in outcomes.items() if v == "passed"})
    p2p = sorted(set.intersection(*passed_sets))
    write_json(cache, p2p)
    return p2p


def run_tests(
    adapter,
    patch: str | None,
    test_files: dict[str, str],
    f2p: list[str],
    p2p: list[str],
    network: str = "none",
) -> RunResult:
    """Apply `patch` (if any) with solve.sh, then grade with test.sh in a fresh container."""
    sha, workdir = adapter.base_ref()[1], adapter.workdir()
    image = image_name(adapter)
    with tempfile.TemporaryDirectory(prefix="specforge-run-") as tmp:
        root = Path(tmp)
        tests, solution, logs = root / "tests", root / "solution", root / "logs"
        for d in (tests / "harness", solution, logs):
            d.mkdir(parents=True)
        (tests / "test.sh").write_text(
            render("test.sh.j2", workdir=workdir, base_commit=sha, feature_tests=sorted(test_files)),
            encoding="utf-8",
        )
        for name in RUNTIME_FILES:
            shutil.copyfile(HARNESS_DIR / name, tests / "harness" / name)
        for name, content in test_files.items():
            (tests / name).write_text(content, encoding="utf-8")
        write_json(tests / "fail_to_pass.json", sorted(f2p))
        write_json(tests / "pass_to_pass.json", sorted(p2p))
        steps = []
        if patch is not None:
            (solution / "solution.patch").write_text(patch, encoding="utf-8")
            (solution / "solve.sh").write_text(render("solve.sh.j2", workdir=workdir), encoding="utf-8")
            steps.append("bash /solution/solve.sh")
        steps.append("bash /tests/test.sh")
        proc = _run([
            "docker", "run", "--rm", "--network", network,
            "-v", f"{tests}:/tests:ro", "-v", f"{solution}:/solution:ro", "-v", f"{logs}:/logs/verifier",
            image, "bash", "-c", "; ".join(steps),
        ])
        reward_file = logs / "reward.txt"
        if not reward_file.exists():
            raise SandboxError(f"no reward written (docker exit {proc.returncode}):\n{(proc.stdout + proc.stderr)[-2000:]}")
        outcomes_file = logs / "outcomes.json"
        return RunResult(
            reward=float(reward_file.read_text(encoding="utf-8")),
            outcomes=json.loads(outcomes_file.read_text(encoding="utf-8")),
            details=json.loads((logs / "grading_details.json").read_text(encoding="utf-8")),
            log=proc.stdout + proc.stderr,
        )
