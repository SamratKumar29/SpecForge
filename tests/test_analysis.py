import hashlib
import subprocess
from pathlib import Path

import pytest

from specforge.cli import main
from specforge.jsonio import read_json

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "work" / "click"
CONFIG = ROOT / "config" / "click.toml"

pytestmark = pytest.mark.skipif(not (REPO / "src" / "click").is_dir(), reason="work/click not cloned")


def _analyze(out: Path) -> int:
    return main(["analyze", "--repo", str(REPO), "--config", str(CONFIG), "--out", str(out)])


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_api_surface_has_key_symbols(tmp_path):
    out = tmp_path / "map.json"
    assert _analyze(out) == 0
    names = {s["name"] for s in read_json(out)["api_surface"]}
    assert {"click.Option", "click.Path", "click.testing.CliRunner"} <= names


def test_output_identical_across_runs(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    assert _analyze(a) == 0
    assert _analyze(b) == 0
    assert _sha(a) == _sha(b)


def test_output_has_no_absolute_paths(tmp_path):
    out = tmp_path / "map.json"
    assert _analyze(out) == 0
    text = out.read_text(encoding="utf-8")
    assert str(ROOT) not in text
    assert str(tmp_path) not in text


def test_changelog_has_three_sections(tmp_path):
    out = tmp_path / "map.json"
    assert _analyze(out) == 0
    sections = read_json(out)["changelog"]
    assert [s["version"] for s in sections][0] == "8.5.1"
    assert len(sections) == 3
    assert all(s["entries"] for s in sections)


def test_analyze_fails_on_wrong_head(tmp_path, capsys):
    clone = tmp_path / "click"
    subprocess.run(["git", "init", "-q", str(clone)], check=True)
    subprocess.run(
        ["git", "-C", str(clone), "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-q", "--allow-empty", "-m", "x"],
        check=True,
    )
    (clone / "LICENSE.txt").write_text((REPO / "LICENSE.txt").read_text(encoding="utf-8"))
    out = tmp_path / "map.json"
    rc = main(["analyze", "--repo", str(clone), "--config", str(CONFIG), "--out", str(out)])
    assert rc == 1
    assert not out.exists()
    assert "expected base_commit" in capsys.readouterr().err
