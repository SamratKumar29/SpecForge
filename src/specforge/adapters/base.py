"""Repository adapter protocol (plan.md §2.3)."""

from pathlib import Path
from typing import Protocol

from specforge.models import ApiSymbol


class RepoAdapter(Protocol):
    name: str
    repo_url: str
    license: str

    def base_ref(self) -> tuple[str, str]:
        """(tag, 40-char commit)"""
        ...

    def render_dockerfile(self) -> str: ...

    def workdir(self) -> str: ...

    def feature_test_path(self, slug: str) -> str: ...

    def allowed_patch_paths(self) -> list[str]: ...

    def public_api(self, repo: Path) -> list[ApiSymbol]: ...

    def test_style_examples(self, repo: Path, symbols: list[str]) -> str: ...

    def subsystem_of(self, path: str) -> str: ...
