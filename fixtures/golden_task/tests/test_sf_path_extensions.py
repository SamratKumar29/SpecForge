import os

import pytest

import click
from click.testing import CliRunner


def make_cli(path_type):
    @click.command()
    @click.option("--config", type=path_type)
    def cli(config):
        click.echo(f"value={config}")

    return cli


def invoke(path_type, value):
    return CliRunner().invoke(make_cli(path_type), ["--config", value])


# covers: R1
def test_default_disables_check():
    assert click.Path().extensions is None
    result = invoke(click.Path(), "notes.txt")
    assert result.exit_code == 0
    assert "value=notes.txt" in result.output


# covers: R1
def test_allowed_extension_is_accepted():
    result = invoke(click.Path(extensions=[".json", ".yaml"]), "settings.yaml")
    assert result.exit_code == 0
    assert "value=settings.yaml" in result.output


# covers: R2
def test_disallowed_extension_is_usage_error():
    result = invoke(click.Path(extensions=[".json", ".yaml"]), "notes.txt")
    assert result.exit_code == 2
    assert "Path 'notes.txt' must end with one of: .json, .yaml." in result.output


# covers: R2
def test_message_uses_file_name_for_files_only():
    result = invoke(click.Path(dir_okay=False, extensions=["json"]), "notes.txt")
    assert result.exit_code == 2
    assert "File 'notes.txt' must end with one of: .json." in result.output


# covers: R2
def test_convert_raises_bad_parameter():
    with pytest.raises(click.BadParameter) as exc_info:
        click.Path(extensions=[".json", ".yaml"]).convert("notes.txt", None, None)
    assert "must end with one of: .json, .yaml." in exc_info.value.format_message()


# covers: R3
@pytest.mark.parametrize("value", ["CONFIG.JSON", "config.Json"])
def test_comparison_is_case_insensitive(value):
    result = invoke(click.Path(extensions=[".json"]), value)
    assert result.exit_code == 0
    assert f"value={value}" in result.output


# covers: R4
def test_extensions_are_normalised():
    path_type = click.Path(extensions=["JSON", ".Yaml"])
    assert path_type.extensions == (".json", ".yaml")
    result = invoke(path_type, "notes.txt")
    assert result.exit_code == 2
    assert "must end with one of: .json, .yaml." in result.output


# covers: R5
def test_multi_part_extension():
    path_type = click.Path(extensions=[".tar.gz"])
    assert invoke(path_type, "backup.tar.gz").exit_code == 0
    assert invoke(path_type, "backup.gz").exit_code == 2


# covers: R6
@pytest.mark.parametrize("exists", [False, True])
def test_missing_path_is_checked(exists, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path_type = click.Path(exists=exists, extensions=[".json", ".yaml"])
    result = invoke(path_type, "notes.txt")
    assert result.exit_code == 2
    assert "Path 'notes.txt' must end with one of: .json, .yaml." in result.output
    assert "does not exist" not in result.output


# covers: R7
def test_existing_directory_is_not_checked(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    os.mkdir("configs")
    result = invoke(click.Path(exists=True, extensions=[".json"]), "configs")
    assert result.exit_code == 0
    assert "value=configs" in result.output


# covers: R7
def test_dash_is_not_checked():
    result = invoke(click.Path(allow_dash=True, extensions=[".json"]), "-")
    assert result.exit_code == 0
    assert "value=-" in result.output
