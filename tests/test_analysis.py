import hashlib
import subprocess
from pathlib import Path

import pytest

from specforge import cli
from specforge.adapters.click.adapter import ClickAdapter
from specforge.analysis import opportunity_map

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "work" / "click"

pytestmark = pytest.mark.skipif(not REPO.exists(), reason="run `make clone` first")


def test_opportunity_map_contains_key_symbols_and_is_deterministic(monkeypatch):
    monkeypatch.chdir(ROOT)
    adapter = ClickAdapter()
    first = opportunity_map.build(REPO, adapter)
    names = {s["name"] for s in first["api"]}
    assert {"click.Option", "click.Path", "click.testing.CliRunner"} <= names
    assert first["recent_changes"][0]["heading"] == "Version 8.5.1"
    assert first["subsystems"]["types"]["tests"] > 0

    from specforge.jsonio import dumps

    h1 = hashlib.sha256(dumps(first).encode()).hexdigest()
    h2 = hashlib.sha256(dumps(opportunity_map.build(REPO, adapter)).encode()).hexdigest()
    assert h1 == h2


def test_analyze_refuses_wrong_checkout(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(cli, "_checkout_head", lambda repo: "0" * 40)
    assert cli.main(["analyze", "--out", str(tmp_path / "o.json")]) == 1
    assert "base_commit" in capsys.readouterr().err
    assert not (tmp_path / "o.json").exists()


def test_analyze_writes_file(monkeypatch, tmp_path):
    monkeypatch.chdir(ROOT)
    out = tmp_path / "o.json"
    assert cli.main(["analyze", "--out", str(out)]) == 0
    assert out.read_bytes().endswith(b"\n")
    head = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert head in out.read_text()
