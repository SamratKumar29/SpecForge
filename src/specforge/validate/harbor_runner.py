"""Run the exact PDF Harbor commands and read the reward from the trial files (docs/harbor-notes.md H5)."""

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

LOG_FILES = ("verifier/reward.txt", "verifier/grading_details.json", "verifier/test-stdout.txt", "agent/oracle.txt", "result.json")


class HarborError(RuntimeError):
    pass


@dataclass
class HarborRun:
    reward: float | None
    details: dict = field(default_factory=dict)
    exception: str | None = None
    trial_dir: Path | None = None
    stdout: str = ""


def harbor_bin() -> str:
    venv = Path(sys.executable).parent / "harbor"
    return str(venv) if venv.exists() else "harbor"


def harbor_version() -> str:
    proc = subprocess.run([harbor_bin(), "--version"], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise HarborError(f"harbor --version failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


def run_harbor(task_dir: Path, agent: str, out_dir: Path) -> HarborRun:
    """`harbor run -p <task> -a <agent> -k 1 -o <out> --no-delete -y`; `out_dir` is recreated."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    proc = subprocess.run(
        [harbor_bin(), "run", "-p", str(task_dir), "-a", agent, "-k", "1", "-o", str(out_dir), "--no-delete", "-y"],
        capture_output=True, text=True, check=False,
    )
    jobs = [p for p in out_dir.glob("*") if p.is_dir()] if out_dir.exists() else []
    trials = [t for j in jobs for t in j.iterdir() if t.is_dir() and (t / "result.json").exists()]
    if len(trials) != 1:
        raise HarborError(f"expected one trial under {out_dir}, found {len(trials)} (exit {proc.returncode}):\n{(proc.stdout + proc.stderr)[-2000:]}")
    trial = trials[0]
    result = json.loads((trial / "result.json").read_text(encoding="utf-8"))
    rewards = ((result.get("verifier_result") or {}).get("rewards")) or {}
    details_file = trial / "verifier" / "grading_details.json"
    exc = result.get("exception_info")
    return HarborRun(
        reward=float(rewards["reward"]) if "reward" in rewards else None,
        details=json.loads(details_file.read_text(encoding="utf-8")) if details_file.exists() else {},
        exception=json.dumps(exc, sort_keys=True) if exc else None,
        trial_dir=trial,
        stdout=proc.stdout + proc.stderr,
    )


def copy_logs(run: HarborRun, dest: Path) -> Path:
    """Copy the trimmed trial logs (reward, details, verifier stdout, oracle output, result) to `dest`."""
    dest.mkdir(parents=True, exist_ok=True)
    for rel in LOG_FILES:
        src = run.trial_dir / rel
        if src.is_file():
            shutil.copyfile(src, dest / Path(rel).name)
    return dest
