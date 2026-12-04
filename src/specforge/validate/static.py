"""Deterministic static checks on a task package. Needs a click checkout for git object lookups only."""

import json
import os
import re
import subprocess
import tempfile
import tomllib
from pathlib import Path

from specforge.models import TaskSpec
from specforge.validate import Finding
from specforge.validate.test_lint import lint_tests

REQUIRED = (
    "instruction.md", "task.toml", "environment/Dockerfile", "solution/solve.sh", "solution/solution.patch",
    "tests/test.sh", "tests/fail_to_pass.json", "tests/pass_to_pass.json",
    "tests/harness/outcome_plugin.py", "tests/harness/compute_reward.py",
)
LEAK_MIN_CHARS = 25
_HEX40 = re.compile(r"^[0-9a-f]{40}$")


def _git(repo: Path, *args: str, stdin: str | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(repo), *args], input=stdin, capture_output=True, text=True, check=False,
        env={**os.environ, **(env or {})},
    )


def patch_files(patch: str) -> list[str]:
    return [b for _, b in re.findall(r"^diff --git a/(\S+) b/(\S+)$", patch, flags=re.M)]


def added_lines(patch: str) -> list[tuple[str, str]]:
    """(file, line text) for every added line of a unified diff."""
    out, current = [], ""
    for line in patch.splitlines():
        if line.startswith("diff --git "):
            current = line.rsplit(" b/", 1)[-1]
        elif line.startswith("+") and not line.startswith("+++"):
            out.append((current, line[1:]))
    return out


def _strip_interface(instruction: str) -> str:
    return re.sub(r"(?ms)^## Interface\b.*?(?=^## |\Z)", "", instruction)


def _new_public_names(repo: Path, base: str, patch: str) -> set[str]:
    """Public identifiers added to src/click/*.py by the patch that the base file does not contain."""
    names: set[str] = set()
    base_text: dict[str, str] = {}
    for path, line in added_lines(patch):
        if not (path.startswith("src/click/") and path.endswith(".py")):
            continue
        if path not in base_text:
            proc = _git(repo, "show", f"{base}:{path}")
            base_text[path] = proc.stdout if proc.returncode == 0 else ""
        known = set(re.findall(r"[A-Za-z_]\w*", base_text[path]))
        names |= {w for w in re.findall(r"[A-Za-z_]\w*", line) if not w.startswith("_") and w not in known}
    return names


def check_task(
    task_dir: Path,
    adapter,
    repo: Path,
    spec: TaskSpec,
    baseline_p2p: list[str],
    upstream_ref: str | None = None,
) -> list[Finding]:
    task, repo = Path(task_dir), Path(repo)
    findings: list[Finding] = []
    base = adapter.base_ref()[1]
    if upstream_ref is None:
        upstream_ref = getattr(adapter, "cfg", {}).get("upstream_main_commit")

    missing = [p for p in REQUIRED if not (task / p).is_file()]
    findings += [Finding("layout", f"missing {p}") for p in missing]
    feature_tests = sorted(p.name for p in (task / "tests").glob("test_sf_*.py"))
    if len(feature_tests) != 1:
        findings.append(Finding("layout", f"expected exactly one tests/test_sf_*.py, found {feature_tests}"))
    if missing or len(feature_tests) != 1:
        return findings

    try:
        meta = tomllib.loads((task / "task.toml").read_text(encoding="utf-8")).get("metadata", {})
    except tomllib.TOMLDecodeError as exc:
        return findings + [Finding("toml", f"task.toml does not parse: {exc}")]
    task_base = str(meta.get("base_commit", ""))
    if not _HEX40.match(task_base):
        findings.append(Finding("base_commit", f"{task_base!r} is not 40 lowercase hex characters"))
    elif task_base != base:
        findings.append(Finding("base_commit", f"{task_base} differs from config base_commit {base}"))

    workdir = adapter.workdir()
    for line in (task / "environment/Dockerfile").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if parts and parts[0].upper() in ("COPY", "ADD") and len(parts) > 2:
            dest = parts[-1]
            if dest.startswith(workdir) or not dest.startswith("/"):
                findings.append(Finding("dockerfile", f"{parts[0]} into {workdir}: {line.strip()}"))

    patch = (task / "solution/solution.patch").read_text(encoding="utf-8")
    allowed = adapter.allowed_patch_paths()
    for path in patch_files(patch):
        if path.startswith("tests/"):
            findings.append(Finding("patch_paths", f"patch touches {path}"))
        elif not any(path.startswith(a) for a in allowed):
            findings.append(Finding("patch_paths", f"{path} is outside {allowed}"))

    new_names: set[str] = set()
    if not (repo / "LICENSE.txt").exists():
        findings.append(Finding("checkout", f"no click checkout at {repo}"))
    else:
        findings += _git_checks(repo, base, patch, upstream_ref, adapter.feature_test_path(spec.slug))
        new_names = _new_public_names(repo, base, patch)
    interface_text = "\n".join(f"{i.qualified_name} {i.signature or ''} {i.semantics}" for i in spec.interface)
    findings += lint_tests(
        (task / "tests" / feature_tests[0]).read_text(encoding="utf-8"),
        requirement_ids=[r.id for r in spec.requirements],
        interface_text=interface_text,
        exact_strings=spec.exact_strings,
        new_names=new_names,
    )

    f2p = json.loads((task / "tests/fail_to_pass.json").read_text(encoding="utf-8"))
    p2p = json.loads((task / "tests/pass_to_pass.json").read_text(encoding="utf-8"))
    if f2p != sorted(f2p) or p2p != sorted(p2p):
        findings.append(Finding("f2p_p2p", "fail_to_pass or pass_to_pass is not sorted"))
    if set(f2p) & set(p2p):
        findings.append(Finding("f2p_p2p", "fail_to_pass and pass_to_pass overlap"))
    if p2p != sorted(baseline_p2p):
        findings.append(Finding("f2p_p2p", "pass_to_pass differs from the baseline"))

    visible = _strip_interface((task / "instruction.md").read_text(encoding="utf-8"))
    for path, line in added_lines(patch):
        text = line.strip()
        if len(text) >= LEAK_MIN_CHARS and text in visible:
            findings.append(Finding("leak", f"{path}: patch line appears in instruction.md: {text!r}"))
    return findings


def _git_checks(repo: Path, base: str, patch: str, upstream_ref: str | None, feature_path: str) -> list[Finding]:
    findings = []
    with tempfile.TemporaryDirectory(prefix="specforge-idx-") as tmp:
        env = {"GIT_INDEX_FILE": str(Path(tmp) / "index")}
        read = _git(repo, "read-tree", base, env=env)
        if read.returncode != 0:
            findings.append(Finding("patch_apply", f"cannot read base tree: {read.stderr.strip()}"))
        else:
            proc = _git(repo, "apply", "--cached", "--check", "-", stdin=patch, env=env)
            if proc.returncode != 0:
                findings.append(Finding("patch_apply", f"git apply --check failed: {proc.stderr.strip()}"))
    for ref in filter(None, (base, upstream_ref)):
        if _git(repo, "cat-file", "-e", f"{ref}:{feature_path}").returncode == 0:
            findings.append(Finding("feature_filename", f"{feature_path} exists at {ref[:12]}"))
    return findings
