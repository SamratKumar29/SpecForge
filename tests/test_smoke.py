import pytest

from specforge import __version__
from specforge.cli import main


def test_version_flag(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"specforge {__version__}"


def test_no_args_prints_help(capsys):
    assert main([]) == 0
    assert "usage: specforge" in capsys.readouterr().out
