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
