"""Deterministic opportunity map: API surface, test inventory, docs headings, recent changelog."""

import ast
import re
from collections import Counter
from pathlib import Path
from typing import Any

from specforge.adapters.base import RepoAdapter

_RECENT_SECTIONS = 3


def _test_inventory(repo: Path, adapter: RepoAdapter) -> dict[str, int]:
    counts: dict[str, int] = {}
    for f in sorted((repo / "tests").rglob("test_*.py")):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        n = sum(
            isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith("test_")
            for node in ast.walk(tree)
        )
        counts[f.relative_to(repo).as_posix()] = n
    return counts


def _docs_headings(repo: Path) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for f in sorted((repo / "docs").glob("*.md")):
        in_fence = False
        heads: list[str] = []
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith("```"):
                in_fence = not in_fence
            elif not in_fence and re.match(r"#{1,6} \S", line):
                heads.append(line.strip())
        out[f.name] = heads
    return out


def _recent_changes(repo: Path) -> list[dict[str, str]]:
    text = (repo / "CHANGES.md").read_text(encoding="utf-8")
    parts = re.split(r"^## (?=Version )", text, flags=re.M)[1 : 1 + _RECENT_SECTIONS]
    return [{"heading": p.splitlines()[0].strip(), "body": "\n".join(p.splitlines()[1:]).strip()} for p in parts]


def build(repo: Path, adapter: RepoAdapter) -> dict[str, Any]:
    repo = Path(repo)
    api = adapter.public_api(repo)
    tests = _test_inventory(repo, adapter)
    by_subsystem: Counter[str] = Counter(s.subsystem for s in api)
    tests_by_subsystem: Counter[str] = Counter()
    for path, n in tests.items():
        tests_by_subsystem[adapter.subsystem_of(path)] += n
    tag, commit = adapter.base_ref()
    return {
        "base_tag": tag,
        "base_commit": commit,
        "api": [s.model_dump() for s in api],
        "subsystems": {
            name: {"symbols": by_subsystem[name], "tests": tests_by_subsystem[name]}
            for name in sorted(set(by_subsystem) | set(tests_by_subsystem))
        },
        "tests": tests,
        "docs_headings": _docs_headings(repo),
        "recent_changes": _recent_changes(repo),
    }
