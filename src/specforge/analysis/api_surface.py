"""Deterministic AST walk of the package source. Parses text only; never imports repo code."""

import ast
import copy
from collections.abc import Callable
from pathlib import Path

from specforge.models import ApiSymbol

Subsystem = Callable[[str], str]


def _is_overload(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    return any(ast.unparse(d).split(".")[-1] == "overload" for d in node.decorator_list)


def _pick(defs: dict[str, ast.AST], node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
    # Prefer the implementation over `@overload` stubs.
    if node.name not in defs or not _is_overload(node):
        defs[node.name] = node


def _base_name(node: ast.expr) -> str:
    if isinstance(node, ast.Subscript):
        node = node.value
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    return ast.unparse(node)


def _params(args: ast.arguments) -> list[str]:
    names = [a.arg for a in [*args.posonlyargs, *args.args]]
    if args.vararg:
        names.append("*" + args.vararg.arg)
    names += [a.arg for a in args.kwonlyargs]
    if args.kwarg:
        names.append("**" + args.kwarg.arg)
    return names


def _strip_self(args: ast.arguments) -> ast.arguments:
    args = copy.deepcopy(args)
    if args.posonlyargs:
        args.posonlyargs = args.posonlyargs[1:]
    elif args.args:
        args.args = args.args[1:]
    return args


class _Index:
    def __init__(self) -> None:
        self.classes: dict[str, ast.ClassDef] = {}

    def effective_init(self, cls: ast.ClassDef, seen: frozenset[str] = frozenset()) -> ast.FunctionDef | None:
        for item in cls.body:
            if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                return item
        for base in cls.bases:
            name = _base_name(base)
            parent = self.classes.get(name)
            if parent is not None and name not in seen:
                found = self.effective_init(parent, seen | {cls.name})
                if found is not None:
                    return found
        return None

    def ancestors(self, cls: ast.ClassDef, seen: frozenset[str] = frozenset()) -> set[str]:
        out: set[str] = set()
        for base in cls.bases:
            name = _base_name(base)
            parent = self.classes.get(name)
            if parent is not None and name not in seen:
                out.add(name)
                out |= self.ancestors(parent, seen | {cls.name})
        return out


def collect(
    repo: Path, subsystem_of: Subsystem, package: str = "click", src: str = "src"
) -> list[ApiSymbol]:
    pkg_dir = repo / src / package
    files = sorted(pkg_dir.rglob("*.py"))
    trees: dict[str, tuple[str, ast.Module]] = {}
    for f in files:
        parts = f.relative_to(repo / src).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        trees[".".join(parts)] = (f.relative_to(repo).as_posix(), ast.parse(f.read_text(encoding="utf-8")))

    index = _Index()
    for module in sorted(trees):
        for node in trees[module][1].body:
            if isinstance(node, ast.ClassDef):
                index.classes.setdefault(node.name, node)

    exports: dict[str, str] = {}  # defined_in -> public name in the top-level package
    for node in trees[package][1].body:
        if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
            for alias in node.names:
                exports[f"{package}.{node.module}.{alias.name}"] = alias.asname or alias.name

    symbols: list[ApiSymbol] = []
    for module in sorted(trees):
        rel, tree = trees[module]
        if module == package:
            continue
        module_private = any(p.startswith("_") for p in module.split("."))
        classes: dict[str, ast.AST] = {}
        funcs: dict[str, ast.AST] = {}
        consts: dict[str, ast.AST] = {}
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                classes[node.name] = node
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                _pick(funcs, node)
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        consts[t.id] = node
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                consts[node.target.id] = node

        def make(name: str, node: ast.AST, kind: str, **extra) -> None:
            defined_in = f"{module}.{name}"
            exported = defined_in in exports
            if not exported and (module_private or name.startswith("_") or kind == "constant"):
                return
            public = f"{package}.{exports[defined_in]}" if exported else defined_in
            symbols.append(ApiSymbol(
                name=public, defined_in=defined_in, kind=kind, exported=exported,
                subsystem=subsystem_of(rel), path=rel, line=node.lineno,
                **{"signature": "", "params": [], "bases": [], "ancestors": [], "methods": [], **extra},
            ))

        for name, node in classes.items():
            init = index.effective_init(node)
            methods = {
                m.name for m in node.body
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and not m.name.startswith("_")
            }
            args = _strip_self(init.args) if init else None
            make(
                name, node, "class",
                signature=f"({ast.unparse(args)})" if args else "",
                params=_params(args) if args else [],
                bases=[ast.unparse(b) for b in node.bases],
                ancestors=sorted(index.ancestors(node)),
                methods=sorted(methods),
            )
        for name, node in funcs.items():
            ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
            make(
                name, node, "function",
                signature=f"({ast.unparse(node.args)}){ret}", params=_params(node.args),
            )
        for name, node in consts.items():
            make(name, node, "constant")

    return sorted(symbols, key=lambda s: s.name)
