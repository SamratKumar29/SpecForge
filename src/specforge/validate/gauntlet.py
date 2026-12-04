"""P0 gauntlet: static -> base suite -> nop -> oracle x3 -> no-network sandbox. Writes evidence/validation/<task>.json."""

import time
from pathlib import Path

from specforge.jsonio import read_json, write_json
from specforge.models import CheckResult, TaskSpec, ValidationResult
from specforge.sandbox import docker
from specforge.validate import harbor_runner, static

ORACLE_RUNS = 3


def _timed(name, fn) -> CheckResult:
    start = time.monotonic()
    try:
        result = fn()
    except (docker.SandboxError, harbor_runner.HarborError) as exc:
        return CheckResult(name=name, status="error", priority="P0", metrics={"error": str(exc)[-500:]},
                           duration_s=round(time.monotonic() - start, 3))
    result.duration_s = round(time.monotonic() - start, 3)
    return result


def run_gauntlet(
    task_dir: Path,
    spec: TaskSpec,
    adapter,
    repo: Path,
    evidence: Path = Path("evidence"),
    work: Path = Path("work"),
    runs: Path = Path("runs"),
    harbor_fn=harbor_runner.run_harbor,
    baseline_fn=docker.baseline_p2p,
    build_fn=docker.build_base,
    sandbox_fn=docker.run_tests,
    version_fn=harbor_runner.harbor_version,
) -> ValidationResult:
    task_dir = Path(task_dir)
    logs = evidence / "logs" / spec.task_id
    f2p = read_json(task_dir / "tests/fail_to_pass.json")
    p2p = read_json(task_dir / "tests/pass_to_pass.json")
    checks: list[CheckResult] = []

    def static_check() -> CheckResult:
        findings = static.check_task(task_dir, adapter, repo, spec, baseline_fn(adapter, work))
        text = "".join(f"{f}\n" for f in findings)
        (logs / "static").mkdir(parents=True, exist_ok=True)
        (logs / "static" / "findings.txt").write_text(text, encoding="utf-8")
        return CheckResult(
            name="static", status="pass" if not findings else "fail", priority="P0", expected=0, actual=len(findings),
            metrics={"failed_checks": ",".join(sorted({f.check for f in findings}))},
            log_path=(logs / "static" / "findings.txt").as_posix(), duration_s=0,
        )

    def base_suite() -> CheckResult:
        baseline = baseline_fn(adapter, work)
        ok = baseline == sorted(p2p) and bool(baseline)
        return CheckResult(name="base_suite", status="pass" if ok else "fail", priority="P0",
                           metrics={"baseline_p2p": len(baseline), "task_p2p": len(p2p)}, duration_s=0)

    def harbor_check(name: str, agent: str, expected: float) -> CheckResult:
        run = harbor_fn(task_dir, agent, runs / spec.task_id / name)
        log_dir = harbor_runner.copy_logs(run, logs / name)
        d = run.details
        ok = (run.reward == expected and run.exception is None and d.get("p2p_failed") == 0
              and d.get("f2p_passed") == (len(f2p) if expected == 1.0 else 0))
        return CheckResult(
            name=name, status="pass" if ok else "fail", priority="P0", expected=expected, actual=run.reward,
            metrics={k: d[k] for k in ("f2p_passed", "f2p_total", "p2p_failed", "p2p_total") if k in d},
            log_path=log_dir.as_posix(), duration_s=0,
        )

    def no_network() -> CheckResult:
        build_fn(adapter, work)
        files = {p.name: p.read_text(encoding="utf-8") for p in sorted((task_dir / "tests").glob("test_*.py"))}
        patch = (task_dir / "solution/solution.patch").read_text(encoding="utf-8")
        res = sandbox_fn(adapter, patch, files, f2p, p2p, network="none")
        d = res.details
        write_json(logs / "no_network" / "grading_details.json", d)
        ok = res.reward == 1.0 and d.get("p2p_failed") == 0
        return CheckResult(
            name="no_network", status="pass" if ok else "fail", priority="P0", expected=1.0, actual=res.reward,
            metrics={k: d[k] for k in ("f2p_passed", "f2p_total", "p2p_failed", "p2p_total") if k in d},
            log_path=(logs / "no_network").as_posix(), duration_s=0,
        )

    steps = [("static", static_check), ("base_suite", base_suite), ("nop", lambda: harbor_check("nop", "nop", 0.0))]
    steps += [(f"oracle_{i}", lambda i=i: harbor_check(f"oracle_{i}", "oracle", 1.0)) for i in range(1, ORACLE_RUNS + 1)]
    steps.append(("no_network", no_network))

    failed = False
    for name, fn in steps:
        if failed:
            checks.append(CheckResult(name=name, status="skipped", priority="P0", duration_s=0))
            continue
        check = _timed(name, fn)
        checks.append(check)
        failed = check.status != "pass"

    result = ValidationResult(
        task_id=spec.task_id, base_commit=adapter.base_ref()[1], harbor_version=version_fn(),
        checks=checks, p0_passed=all(c.status == "pass" for c in checks if c.priority == "P0"), p1_passed=None,
    )
    write_json(evidence / "validation" / f"{spec.task_id}.json", result)
    return result
