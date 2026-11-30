#!/bin/bash
# SpecForge verifier. No `set -e`: the reward must be written even when tests fail.
set -uo pipefail

LOG_DIR=/logs/verifier
HARNESS=/tests/harness
mkdir -p "$LOG_DIR"
cd /app || { echo "verifier: cannot cd to /app" >&2; exit 1; }

# Restore the upstream tests so edits to tests/ cannot change the grade (R9).
git checkout -q cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 -- tests || { echo "verifier: cannot restore tests/" >&2; exit 1; }
git clean -fdxq -- tests
cp "/tests/test_sf_path_extensions.py" "tests/test_sf_path_extensions.py"

export SF_OUTCOMES="$LOG_DIR/outcomes.json"
rm -f "$SF_OUTCOMES"
# A collection error would otherwise abort the session and hide the P2P results.
PYTHONPATH="$HARNESS" python -m pytest -p no:cacheprovider -p outcome_plugin \
    --continue-on-collection-errors tests/ >"$LOG_DIR/pytest.log" 2>&1
echo "pytest exit code: $?"
tail -n 3 "$LOG_DIR/pytest.log"

python "$HARNESS/compute_reward.py" \
    --outcomes "$SF_OUTCOMES" \
    --f2p /tests/fail_to_pass.json \
    --p2p /tests/pass_to_pass.json \
    --out-dir "$LOG_DIR"
