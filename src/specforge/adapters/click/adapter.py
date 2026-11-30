"""pallets/click adapter. Reads source text only; never imports click from the clone."""

import ast
import tomllib
from pathlib import Path

import jinja2

from specforge.analysis import api_surface
from specforge.models import ApiSymbol

_SUBSYSTEM_BY_MODULE = {
    "formatting": "formatting",
    "_textwrap": "formatting",
    "shell_completion": "shell_completion",
    "termui": "termui",
    "_termui_impl": "termui",
    "testing": "testing",
    "types": "types",
    "utils": "utils",
    "_utils": "utils",
    "_compat": "utils",
    "_winconsole": "utils",
}
_SUBSYSTEM_BY_TEST = {
    "test_formatting": "formatting",
    "test_shell_completion": "shell_completion",
    "test_termui": "termui",
    "test_testing": "testing",
    "test_types": "types",
    "test_utils": "utils",
}
_MAX_EXAMPLES_PER_SYMBOL = 3
_MAX_EXAMPLE_LINES = 40


class ClickAdapter:
    name = "click"
    repo_url = "https://github.com/pallets/click"

    def __init__(self, repo: Path = Path("work/click"), config: Path = Path("config/click.toml")) -> None:
        self.repo = Path(repo)
        self.cfg = tomllib.loads(Path(config).read_text(encoding="utf-8"))
        self.repo_url = self.cfg["repo_url"]
        self.license = self._read_license()

    def _read_license(self) -> str:
        text = (self.repo / "LICENSE.txt").read_text(encoding="utf-8")
        if "Redistribution and use in source and binary forms" in text and (
            "Neither the name of the copyright holder" in text
        ):
            return "BSD-3-Clause"
        raise ValueError(f"unrecognised license text in {self.repo / 'LICENSE.txt'}")

    def base_ref(self) -> tuple[str, str]:
        return self.cfg["tag"], self.cfg["base_commit"]

    def render_dockerfile(self) -> str:
        img = self.cfg["image"]
        template = (Path(__file__).parent / "Dockerfile.j2").read_text(encoding="utf-8")
        env = jinja2.Environment(undefined=jinja2.StrictUndefined, keep_trailing_newline=True)
        return env.from_string(template).render(
            base_image=img["base"], workdir=img["workdir"], repo_url=self.cfg["repo_url"],
            base_commit=self.cfg["base_commit"], build_requirements=img["build_requirements"],
            test_requirements=img["test_requirements"],
        )

    def workdir(self) -> str:
        return self.cfg["image"]["workdir"]

    def feature_test_path(self, slug: str) -> str:
        return f"tests/test_sf_{slug}.py"

    def allowed_patch_paths(self) -> list[str]:
        return ["src/click/", "docs/", "CHANGES.md"]

    def subsystem_of(self, path: str) -> str:
        p = Path(path)
        if p.parts[:1] == ("tests",):
            top = p.parts[1] if len(p.parts) > 1 else ""
            return _SUBSYSTEM_BY_TEST.get(Path(top).stem, "core")
        return _SUBSYSTEM_BY_MODULE.get(p.stem, "core")

    def public_api(self, repo: Path) -> list[ApiSymbol]:
        return api_surface.collect(Path(repo), self.subsystem_of)

    def test_style_examples(self, repo: Path, symbols: list[str]) -> str:
        wanted = sorted({s.rsplit(".", 1)[-1] for s in symbols})
        found: dict[str, list[str]] = {w: [] for w in wanted}
        for f in sorted((Path(repo) / "tests").rglob("test_*.py")):
            rel = f.relative_to(repo).as_posix()
            source = f.read_text(encoding="utf-8")
            for node in ast.walk(ast.parse(source)):
                if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
                    continue
                text = ast.get_source_segment(source, node) or ""
                body = "\n".join(text.splitlines()[:_MAX_EXAMPLE_LINES])
                names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
                names |= {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}
                for w in wanted:
                    if w in names and len(found[w]) < _MAX_EXAMPLES_PER_SYMBOL:
                        found[w].append(f"# {rel}::{node.name} (line {node.lineno})\n{body}")
        return "\n\n".join(block for w in wanted for block in found[w])
