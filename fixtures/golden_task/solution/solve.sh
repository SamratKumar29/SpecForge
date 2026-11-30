#!/bin/bash
# SpecForge reference solution: apply the patch to the base commit.
set -euo pipefail
cd /app
git apply --verbose /solution/solution.patch
