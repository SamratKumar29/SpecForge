import argparse
import sys
from pathlib import Path

from specforge import __version__


def cmd_schema(args: argparse.Namespace) -> int:
    from specforge.jsonio import write_json
    from specforge.models import SCHEMA_MODELS

    out = Path(args.out)
    for model in SCHEMA_MODELS:
        print(write_json(out / f"{model.__name__}.json", model.model_json_schema()))
    return 0


def _checkout_head(repo: Path) -> str:
    import subprocess

    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()


def cmd_analyze(args: argparse.Namespace) -> int:
    from specforge.adapters.click.adapter import ClickAdapter
    from specforge.analysis import opportunity_map
    from specforge.jsonio import write_json

    repo = Path(args.repo)
    if not (repo / "LICENSE.txt").exists():
        print(f"error: no click checkout at {repo}; run `make clone`", file=sys.stderr)
        return 1
    adapter = ClickAdapter(repo)
    base = adapter.base_ref()[1]
    head = _checkout_head(repo)
    if head != base:
        print(f"error: {repo} is at {head}, expected base_commit {base}", file=sys.stderr)
        return 1
    print(write_json(Path(args.out), opportunity_map.build(repo, adapter)))
    return 0


def cmd_sandbox_run(args: argparse.Namespace) -> int:
    import json
    import tomllib

    from specforge.adapters.click.adapter import ClickAdapter
    from specforge.sandbox import docker

    task = Path(args.task_dir)
    repo = Path(args.repo)
    if not (repo / "LICENSE.txt").exists():
        print(f"error: no click checkout at {repo}; run `make clone`", file=sys.stderr)
        return 1
    adapter = ClickAdapter(repo)
    meta = tomllib.loads((task / "task.toml").read_text(encoding="utf-8"))["metadata"]
    if meta["base_commit"] != adapter.base_ref()[1]:
        print(f"error: {task} base_commit differs from config/click.toml", file=sys.stderr)
        return 1
    tests = task / "tests"
    test_files = {p.name: p.read_text(encoding="utf-8") for p in sorted(tests.glob("test_*.py"))}
    patch = (task / "solution" / "solution.patch").read_text(encoding="utf-8") if args.with_solution else None
    try:
        docker.build_base(adapter)
        result = docker.run_tests(
            adapter, patch, test_files,
            json.loads((tests / "fail_to_pass.json").read_text(encoding="utf-8")),
            json.loads((tests / "pass_to_pass.json").read_text(encoding="utf-8")),
            network=args.network,
        )
    except docker.SandboxError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    d = result.details
    print(f"reward {result.reward}")
    print(f"f2p {d['f2p_passed']}/{d['f2p_total']} p2p_failed {d['p2p_failed']}/{d['p2p_total']}")
    return 0


def cmd_package(args: argparse.Namespace) -> int:
    from specforge.adapters.click.adapter import ClickAdapter
    from specforge.jsonio import read_json
    from specforge.models import ReferenceSolution, TaskSpec, TestSuite
    from specforge.package.packager import package_task

    repo = Path(args.repo)
    if not (repo / "LICENSE.txt").exists():
        print(f"error: no click checkout at {repo}; run `make clone`", file=sys.stderr)
        return 1
    data = read_json(args.source)
    try:
        out = package_task(
            TaskSpec.model_validate(data["spec"]),
            TestSuite.model_validate(data["suite"]),
            ReferenceSolution.model_validate(data["solution"]),
            ClickAdapter(repo),
            Path(args.out),
            data.get("metadata"),
        )
    except (FileExistsError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(out)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    from specforge.adapters.click.adapter import ClickAdapter
    from specforge.jsonio import read_json
    from specforge.models import TaskSpec
    from specforge.validate.gauntlet import run_gauntlet

    task, repo = Path(args.task_dir), Path(args.repo)
    spec_file = Path(args.spec) if args.spec else task / "spec.json"
    if not (repo / "LICENSE.txt").exists():
        print(f"error: no click checkout at {repo}; run `make clone`", file=sys.stderr)
        return 1
    if not spec_file.exists():
        print(f"error: {spec_file} not found; pass --spec", file=sys.stderr)
        return 1
    spec = TaskSpec.model_validate(read_json(spec_file)["spec"])
    result = run_gauntlet(task, spec, ClickAdapter(repo), repo, evidence=Path(args.evidence))
    for c in result.checks:
        print(f"{c.name:<11} {c.status:<7} expected={c.expected} actual={c.actual} {c.metrics}")
    print(f"P0 {'passed' if result.p0_passed else 'FAILED'}")
    return 0 if result.p0_passed else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="specforge",
        description="Coding task factory for Harbor task packages.",
    )
    parser.add_argument("--version", action="version", version=f"specforge {__version__}")
    sub = parser.add_subparsers(dest="command")

    schema = sub.add_parser("schema", help="write JSON Schemas of the pipeline models")
    schema.add_argument("--out", default="docs/schemas", help="output directory (default: docs/schemas)")
    schema.set_defaults(func=cmd_schema)

    analyze = sub.add_parser("analyze", help="write the opportunity map of the pinned click checkout")
    analyze.add_argument("--repo", default="work/click")
    analyze.add_argument("--out", default="work/analysis/opportunity_map.json")
    analyze.set_defaults(func=cmd_analyze)

    sandbox = sub.add_parser("sandbox", help="run a task package in the local Docker sandbox")
    sandbox_sub = sandbox.add_subparsers(dest="sandbox_command", required=True)
    run = sandbox_sub.add_parser("run", help="grade a task package with test.sh (optionally after solve.sh)")
    run.add_argument("task_dir")
    run.add_argument("--with-solution", action="store_true", help="apply solution/solution.patch first")
    run.add_argument("--network", default="none", help="docker network mode (default: none)")
    run.add_argument("--repo", default="work/click")
    run.set_defaults(func=cmd_sandbox_run)

    package = sub.add_parser("package", help="write a task package from a spec.json")
    package.add_argument("--from", dest="source", required=True, help="spec.json with spec, suite, solution")
    package.add_argument("--out", required=True, help="task directory to create (must be empty or absent)")
    package.add_argument("--repo", default="work/click")
    package.set_defaults(func=cmd_package)

    validate = sub.add_parser("validate", help="run the P0 gauntlet on a task package")
    validate.add_argument("task_dir")
    validate.add_argument("--spec", help="spec.json with a `spec` key (default: <task_dir>/spec.json)")
    validate.add_argument("--evidence", default="evidence")
    validate.add_argument("--repo", default="work/click")
    validate.set_defaults(func=cmd_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
