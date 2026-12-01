import argparse
import subprocess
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


def cmd_analyze(args: argparse.Namespace) -> int:
    from specforge.adapters.click.adapter import ClickAdapter
    from specforge.analysis import opportunity_map
    from specforge.jsonio import write_json

    repo = Path(args.repo)
    adapter = ClickAdapter(repo=repo, config=Path(args.config))
    _, base_commit = adapter.base_ref()
    try:
        head = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"error: cannot read HEAD of {repo}: {exc}", file=sys.stderr)
        return 1
    if head != base_commit:
        print(f"error: {repo} is at {head}, expected base_commit {base_commit}", file=sys.stderr)
        return 1
    print(write_json(args.out, opportunity_map.build(adapter, repo)))
    return 0


def cmd_sandbox_run(args: argparse.Namespace) -> int:
    from specforge.sandbox.docker import run_task

    outcomes = run_task(Path(args.task), with_solution=args.with_solution, network=args.network)
    print(
        f"reward={outcomes.reward} f2p={outcomes.f2p_passed}/{outcomes.f2p_total} "
        f"p2p_failed={outcomes.p2p_failed}/{outcomes.p2p_total}"
    )
    return 0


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

    analyze = sub.add_parser("analyze", help="write the opportunity map of the target repo")
    analyze.add_argument("--repo", default="work/click", help="repo clone (default: work/click)")
    analyze.add_argument("--config", default="config/click.toml", help="adapter config")
    analyze.add_argument(
        "--out", default="work/analysis/opportunity_map.json", help="output JSON file"
    )
    analyze.set_defaults(func=cmd_analyze)

    sandbox = sub.add_parser("sandbox", help="run Docker sandbox commands")
    sandbox_sub = sandbox.add_subparsers(dest="sandbox_command")
    sandbox_run = sandbox_sub.add_parser("run", help="run a task package in Docker")
    sandbox_run.add_argument("task", help="task directory")
    sandbox_run.add_argument("--with-solution", action="store_true", help="apply solution/solution.patch first")
    sandbox_run.add_argument("--network", default="none", help="docker network mode (default: none)")
    sandbox_run.set_defaults(func=cmd_sandbox_run)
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
