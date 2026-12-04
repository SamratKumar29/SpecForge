# Restrict `click.Path` to allowed file extensions

## Summary

Command-line tools often take a configuration or data file that must be of a specific kind, for example JSON or YAML. Today every click user has to write a callback to check the file name. Add an `extensions` parameter to the `click.Path` parameter type so that click rejects file names with any other extension as a normal usage error.

## Requirements

- **R1.** `click.Path` accepts a new keyword argument `extensions`, an iterable of strings. The default is `None`, which disables the check, so existing code behaves exactly as before.
- **R2.** When `extensions` is set and a value's file name does not end with one of the extensions, conversion fails with `click.BadParameter` (on the command line: a usage error with exit code 2). The message is `{Name} {filename!r} must end with one of: {extensions}.` where `{Name}` is the same capitalised type name the other `Path` errors use (`Path`, `File` or `Directory`), `{filename!r}` is the value as given (quoted with `repr`), and `{extensions}` is the normalised extensions (see R4) in the order given, joined by `", "`.
- **R3.** The comparison is case-insensitive: with `extensions=[".json"]`, `CONFIG.JSON` is accepted.
- **R4.** A leading dot is optional and the case of the given extensions does not matter. They are normalised to lowercase with exactly one leading dot and exposed, in the order given, as the tuple attribute `Path.extensions` (`None` when the check is disabled). `extensions=["JSON", ".Yaml"]` gives `(".json", ".yaml")`.
- **R5.** An extension may contain several parts: `".tar.gz"` accepts `backup.tar.gz` and rejects `backup.gz`. A file name is accepted when it ends with one of the extensions.
- **R6.** The check does not depend on the path existing. A missing path with a wrong extension is rejected with the R2 message, both with `exists=False` and with `exists=True` (the extension error is reported instead of the "does not exist" error).
- **R7.** Values that are not file names are never checked: an existing directory, and `-` when `allow_dash=True`.

## Interface

**`click.Path`** (parameter)

```python
click.Path(
    exists: bool = False,
    file_okay: bool = True,
    dir_okay: bool = True,
    writable: bool = False,
    readable: bool = True,
    resolve_path: bool = False,
    allow_dash: bool = False,
    path_type: type | None = None,
    executable: bool = False,
    extensions: collections.abc.Iterable[str] | None = None,
)
```

The new `extensions` parameter is the only change to the signature.

**`Path.extensions`** (attribute)

```python
tuple[str, ...] | None
```

The normalised extensions (R4).

## Examples

### Accepted extension

```python
@click.command()
@click.option("--config", type=click.Path(extensions=[".json", ".yaml"]))
def cli(config):
    click.echo(config)
```

Expected: `cli --config settings.yaml` prints `settings.yaml`.

### Rejected extension

```python
CliRunner().invoke(cli, ["--config", "notes.txt"])
```

Expected (verbatim): exit code 2 and `Error: Invalid value for '--config': Path 'notes.txt' must end with one of: .json, .yaml.`

### File type name

```python
click.Path(dir_okay=False, extensions=["json"])
```

Expected (verbatim): `File 'notes.txt' must end with one of: .json.` for the value `notes.txt`.

## Exact strings

Tests may assert these strings verbatim:

- `must end with one of: .json, .yaml.`
- `Path 'notes.txt' must end with one of: .json, .yaml.`
- `File 'notes.txt' must end with one of: .json.`

## Out of scope

- `Path.to_info_dict()` output does not change.
- Shell completion is unchanged.
- Hidden files and names without an extension get no special treatment beyond the "ends with" rule.
