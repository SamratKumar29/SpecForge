"""Lint a feature test module against its spec. Pure: parses source text, never imports it."""

import ast
import re
from collections.abc import Iterable

from specforge.validate import Finding

ALLOWED_IMPORTS = frozenset({
    "__future__", "click", "click.testing", "pytest",
    "collections", "contextlib", "dataclasses", "datetime", "decimal", "enum", "fractions", "functools",
    "io", "itertools", "json", "math", "operator", "os", "pathlib", "re", "string", "sys", "tempfile",
    "textwrap", "types", "typing", "warnings",
})
MIN_TESTS, MAX_TESTS = 6, 20
_COVERS = re.compile(r"^\s*#\s*covers:\s*(.*)$")
_REQ_ID = re.compile(r"^R\d+$")


def is_message_like(text: str) -> bool:
    """A13: longer than 3 chars and prose-like (whitespace, or trailing sentence punctuation)."""
    return len(text) > 3 and (any(c.isspace() for c in text) or text[-1] in ".:!?")


def _words(text: str) -> set[str]:
    return set(re.findall(r"[A-Za-z_]\w*", text))


def _tests(tree: ast.AST) -> list[ast.FunctionDef]:
    return [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]


def _covers(lines: list[str], fn: ast.FunctionDef) -> list[str] | None:
    """Ids from the `# covers:` comment block directly above the test (decorators included)."""
    first = min([fn.lineno] + [d.lineno for d in fn.decorator_list])
    i = first - 2
    while i >= 0 and lines[i].lstrip().startswith("#"):
        m = _COVERS.match(lines[i])
        if m:
            return [t for t in re.split(r"[,\s]+", m.group(1).strip()) if t]
        i -= 1
    return None


def _root_and_attrs(node: ast.Attribute) -> tuple[ast.expr, list[str]]:
    attrs = []
    cur: ast.expr = node
    while isinstance(cur, ast.Attribute):
        attrs.append(cur.attr)
        cur = cur.value
    return cur, attrs


def _checked_literals(tree: ast.AST) -> list[str]:
    """String literals in asserts and `match=`, excluding f-string fragments and `not in` operands."""
    skipped = {id(v) for n in ast.walk(tree) if isinstance(n, ast.JoinedStr) for v in n.values}
    skipped |= {id(n.left) for n in ast.walk(tree) if isinstance(n, ast.Compare) and isinstance(n.ops[0], ast.NotIn)}
    roots: list[ast.AST] = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    roots += [k.value for n in ast.walk(tree) if isinstance(n, ast.Call) for k in n.keywords if k.arg == "match"]
    out = []
    for root in roots:
        for n in ast.walk(root):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skipped:
                out.append(n.value)
    return out


def lint_tests(
    source: str,
    *,
    requirement_ids: Iterable[str],
    interface_text: str,
    exact_strings: Iterable[str],
    new_names: Iterable[str],
) -> list[Finding]:
    findings: list[Finding] = []
    req_ids, exact = set(requirement_ids), set(exact_strings)
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [Finding("lint_syntax", str(exc))]
    lines = source.splitlines()

    for node in ast.walk(tree):
        mods: list[str] = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods = [node.module]
        for mod in mods:
            top = mod.split(".")[0]
            if mod not in ALLOWED_IMPORTS and (top == "click" or top not in ALLOWED_IMPORTS):
                findings.append(Finding("lint_imports", f"import of {mod!r} is not allowed"))

    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            root, attrs = _root_and_attrs(node)
            private = [a for a in attrs if a.startswith("_") and not a.startswith("__")]
            if isinstance(root, ast.Name) and root.id == "click" and private:
                findings.append(Finding("lint_private", f"line {node.lineno}: private click access {private[0]!r}"))

    tests = _tests(tree)
    if not MIN_TESTS <= len(tests) <= MAX_TESTS:
        findings.append(Finding("lint_test_count", f"{len(tests)} tests, expected {MIN_TESTS}-{MAX_TESTS}"))

    covered: set[str] = set()
    for fn in tests:
        ids = _covers(lines, fn)
        if not ids:
            findings.append(Finding("lint_covers", f"{fn.name} has no '# covers:' comment"))
            continue
        for rid in ids:
            if not _REQ_ID.match(rid) or rid not in req_ids:
                findings.append(Finding("lint_covers", f"{fn.name} covers unknown requirement {rid!r}"))
            else:
                covered.add(rid)
    for rid in sorted(req_ids - covered):
        findings.append(Finding("lint_covers", f"requirement {rid} is not covered by any test"))

    used = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            used.add(n.id)
        elif isinstance(n, ast.Attribute):
            used.add(n.attr)
        elif isinstance(n, ast.keyword) and n.arg:
            used.add(n.arg)
    in_interface = _words(interface_text)
    for name in sorted((used & set(new_names)) - in_interface):
        findings.append(Finding("lint_interface", f"new public name {name!r} is used but not in the interface"))

    for text in dict.fromkeys(_checked_literals(tree)):
        if is_message_like(text) and text not in exact:
            findings.append(Finding("lint_strings", f"asserted message {text!r} is not in exact_strings"))
    return findings
