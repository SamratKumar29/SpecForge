"""Compute a task reward from pytest outcomes (SpecForge harness, stdlib only).

A test passes only if its outcome is "passed"; missing, failed, error, skipped,
xfailed and xpassed all count as failures. Any failing P2P test gives 0.0,
otherwise reward = passed F2P / total F2P. Writes reward.txt and
grading_details.json (never reward.json, which Harbor would prefer). If the
inputs are missing or invalid, nothing is written and the exit code is 2, so
Harbor reports a null reward instead of a misleading 0.0.
"""

import argparse
import json
import sys
from pathlib import Path


class GradingError(Exception):
    pass


def _failing(outcomes: dict[str, str], ids: list[str]) -> dict[str, str]:
    return {i: outcomes.get(i, "missing") for i in ids if outcomes.get(i) != "passed"}


def grade(outcomes: dict[str, str], f2p: list[str], p2p: list[str]) -> dict:
    f2p, p2p = sorted(set(f2p)), sorted(set(p2p))
    if not f2p:
        raise GradingError("fail_to_pass list is empty")
    f2p_failing = _failing(outcomes, f2p)
    p2p_failing = _failing(outcomes, p2p)
    f2p_passed = len(f2p) - len(f2p_failing)
    return {
        "reward": 0.0 if p2p_failing else f2p_passed / len(f2p),
        "f2p_total": len(f2p),
        "f2p_passed": f2p_passed,
        "f2p_failed": len(f2p_failing),
        "p2p_total": len(p2p),
        "p2p_passed": len(p2p) - len(p2p_failing),
        "p2p_failed": len(p2p_failing),
        "f2p_failing": f2p_failing,
        "p2p_failing": p2p_failing,
    }


def _load_json(path: str, kind: type, what: str):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, kind):
        raise GradingError(f"{path}: expected {what}")
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outcomes", required=True)
    ap.add_argument("--f2p", required=True)
    ap.add_argument("--p2p", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args(argv)
    try:
        outcomes = _load_json(args.outcomes, dict, "a JSON object")
        f2p = _load_json(args.f2p, list, "a JSON array of node IDs")
        p2p = _load_json(args.p2p, list, "a JSON array of node IDs")
        details = grade(outcomes, f2p, p2p)
    except (OSError, ValueError, GradingError) as exc:
        print(f"compute_reward: no reward written: {exc}", file=sys.stderr)
        return 2
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "grading_details.json").write_text(
        json.dumps(details, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (out / "reward.txt").write_text(f"{details['reward']}\n", encoding="utf-8")
    print(
        f"reward={details['reward']} f2p={details['f2p_passed']}/{details['f2p_total']}"
        f" p2p_failed={details['p2p_failed']}/{details['p2p_total']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
