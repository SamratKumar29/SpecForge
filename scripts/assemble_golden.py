#!/usr/bin/env python3
"""Write the derived files of the hand-built golden task (S1.3).

Hand-written inputs: instruction.md, task.toml, solution/solution.patch and the
feature test. Everything else is rendered here. Needs `bash scripts/baseline.sh`
(for p2p.json) and the base image. Temporary: replaced by the packager in S2.4.
"""

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import jinja2

from specforge.harness import HARNESS_DIR, RUNTIME_FILES, render

TASK = Path("fixtures/golden_task")
FEATURE_TEST = "test_sf_path_extensions.py"


def write(path: Path, text: str, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if executable:
        path.chmod(0o755)


def main() -> int:
    cfg = tomllib.loads(Path("config/click.toml").read_text())
    img, sha = cfg["image"], cfg["base_commit"]
    workdir = img["workdir"]

    dockerfile = jinja2.Environment(
        undefined=jinja2.StrictUndefined, keep_trailing_newline=True
    ).from_string(Path("src/specforge/adapters/click/Dockerfile.j2").read_text())
    write(TASK / "environment/Dockerfile", dockerfile.render(
        base_image=img["base"], workdir=workdir, repo_url=cfg["repo_url"],
        base_commit=sha, build_requirements=img["build_requirements"],
        test_requirements=img["test_requirements"]))
    write(TASK / "solution/solve.sh", render("solve.sh.j2", workdir=workdir), True)
    write(TASK / "tests/test.sh", render(
        "test.sh.j2", workdir=workdir, base_commit=sha, feature_tests=[FEATURE_TEST]), True)
    for name in RUNTIME_FILES:
        (TASK / "tests/harness").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HARNESS_DIR / name, TASK / "tests/harness" / name)

    collect = subprocess.run(
        ["docker", "run", "--rm", "--network", "none",
         "-v", f"{(TASK / 'tests').resolve()}/{FEATURE_TEST}:{workdir}/tests/{FEATURE_TEST}:ro",
         f"specforge/click-base:{sha[:12]}",
         "python", "-m", "pytest", "-p", "no:cacheprovider", "--collect-only", "-q",
         f"tests/{FEATURE_TEST}"],
        capture_output=True, text=True, check=True,
    )
    f2p = sorted(line for line in collect.stdout.splitlines() if "::" in line)
    p2p = json.loads(Path(f"work/baseline/{sha}/p2p.json").read_text())
    if not f2p or set(f2p) & set(p2p):
        sys.exit(f"bad F2P/P2P: {len(f2p)} F2P, overlap {set(f2p) & set(p2p)}")
    write(TASK / "tests/fail_to_pass.json", json.dumps(f2p, indent=2) + "\n")
    write(TASK / "tests/pass_to_pass.json", json.dumps(sorted(p2p), indent=2) + "\n")
    print(f"golden task assembled: {len(f2p)} F2P, {len(p2p)} P2P")
    return 0


if __name__ == "__main__":
    sys.exit(main())
