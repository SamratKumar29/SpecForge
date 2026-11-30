"""pytest plugin: write {nodeid: outcome} as JSON to $SF_OUTCOMES at session end.

Stdlib only; copied into every task as tests/harness/outcome_plugin.py and loaded
with `-p outcome_plugin`. Outcomes: passed, failed, error, skipped, xfailed,
xpassed, collection_error. A teardown error overrides the call outcome.
"""

import json
import os

_outcomes: dict[str, str] = {}


def _outcome(report) -> str | None:
    xfail = hasattr(report, "wasxfail")
    if report.when == "call":
        if report.passed:
            return "xpassed" if xfail else "passed"
        if report.skipped:
            return "xfailed" if xfail else "skipped"
        return "failed"
    if report.failed:
        return "error"
    if report.when == "setup" and report.skipped:
        return "xfailed" if xfail else "skipped"
    return None


def pytest_runtest_logreport(report):
    outcome = _outcome(report)
    if outcome is not None:
        _outcomes[report.nodeid] = outcome


def pytest_collectreport(report):
    if report.failed:
        _outcomes[report.nodeid or "<collection>"] = "collection_error"


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("SF_OUTCOMES")
    if not path:
        return
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(_outcomes, fh, indent=1, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, path)
