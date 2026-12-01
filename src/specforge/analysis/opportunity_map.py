"""Deterministic repo inventory feeding feature proposal. Reads text only; no timestamps, no absolute paths."""

import ast
import re
from pathlib import Path
from typing import Any

from specforge.adapters.base import RepoAdapter

_CHANGELOG_SECTIONS = 3
_FENCE = re.compile(r"^\s*(```|~~~)")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_VERSION = re.compile(r"^## Version (\S+)")
_RELEASED = re.compile(r"^Released (.+)$")


def _rel(repo: Path, path: Path) -> str:
    return path.relative_to(repo).as_posix()


def _count_tests(path: Path) -> int:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=path.name)
    return sum(
        isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
        for n in ast.walk(tree)
    )


def test_inventory(repo: Path, adapter: RepoAdapter) -> list[dict[str, Any]]:
    rows = []
    for f in sorted((repo / "tests").rglob("test_*.py")):
        rel = _rel(repo, f)
        rows.append({"path": rel, "subsystem": adapter.subsystem_of(rel), "tests": _count_tests(f)})
    return rows


def docs_headings(repo: Path, adapter: RepoAdapter) -> list[dict[str, Any]]:
    rows = []
    for f in sorted((repo / "docs").glob("*.md")):
        headings, in_fence = [], False
        for line in f.read_text(encoding="utf-8").splitlines():
            if _FENCE.match(line):
                in_fence = not in_fence
            elif not in_fence and (m := _HEADING.match(line)):
                headings.append({"level": len(m.group(1)), "title": m.group(2)})
        rel = _rel(repo, f)
        rows.append({"path": rel, "subsystem": adapter.subsystem_of(rel), "headings": headings})
    return rows


def changelog_sections(repo: Path, count: int = _CHANGELOG_SECTIONS) -> list[dict[str, Any]]:
    sections: list[dict[str, Any]] = []
    for line in (repo / "CHANGES.md").read_text(encoding="utf-8").splitlines():
        if m := _VERSION.match(line):
            if len(sections) == count:
                break
            sections.append({"version": m.group(1), "released": None, "entries": []})
        elif sections:
            cur = sections[-1]
            if m := _RELEASED.match(line):
                cur["released"] = m.group(1)
            elif line.startswith("- "):
                cur["entries"].append(line[2:].strip())
            elif line.startswith("  ") and cur["entries"]:
                cur["entries"][-1] += " " + line.strip()
    return sections


def _subsystems(
    api: list[dict[str, Any]], tests: list[dict[str, Any]], docs: list[dict[str, Any]]
) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}

    def row(name: str) -> dict[str, int]:
        return out.setdefault(
            name, {"symbols": 0, "exported_symbols": 0, "test_files": 0, "tests": 0, "doc_files": 0}
        )

    for s in api:
        r = row(s["subsystem"])
        r["symbols"] += 1
        r["exported_symbols"] += int(s["exported"])
    for t in tests:
        r = row(t["subsystem"])
        r["test_files"] += 1
        r["tests"] += t["tests"]
    for d in docs:
        row(d["subsystem"])["doc_files"] += 1
    return out


def build(adapter: RepoAdapter, repo: Path) -> dict[str, Any]:
    repo = Path(repo)
    tag, commit = adapter.base_ref()
    api = [s.model_dump(mode="json") for s in adapter.public_api(repo)]
    tests = test_inventory(repo, adapter)
    docs = docs_headings(repo, adapter)
    return {
        "repo": adapter.name,
        "tag": tag,
        "base_commit": commit,
        "api_surface": api,
        "tests": {
            "total_files": len(tests),
            "total_tests": sum(t["tests"] for t in tests),
            "modules": tests,
        },
        "docs": docs,
        "changelog": changelog_sections(repo),
        "subsystems": _subsystems(api, tests, docs),
    }
