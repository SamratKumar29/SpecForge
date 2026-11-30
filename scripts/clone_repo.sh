#!/usr/bin/env bash
# Clone pallets/click to work/click, pin TAG^{commit} and record it in config/click.toml.
# Usage: bash scripts/clone_repo.sh [--refresh]
#   Without --refresh an existing config/click.toml is only verified, never rewritten.
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/pallets/click}"
TAG="${TAG:-8.5.1}"
DEST="${DEST:-work/click}"
CONFIG="${CONFIG:-config/click.toml}"
REFRESH=0
[ "${1:-}" = "--refresh" ] && REFRESH=1

if [ ! -d "$DEST/.git" ]; then
  mkdir -p "$(dirname "$DEST")"
  git clone --quiet --no-checkout "$REPO_URL" "$DEST"
fi
git -C "$DEST" fetch --quiet --tags --force origin '+refs/heads/main:refs/remotes/origin/main'

# Peeled commit, not the annotated tag object.
BASE_COMMIT="$(git -C "$DEST" rev-parse --verify "${TAG}^{commit}")"
UPSTREAM_MAIN="$(git -C "$DEST" rev-parse --verify origin/main)"
git -C "$DEST" -c advice.detachedHead=false checkout --quiet --force "$BASE_COMMIT"

case "$BASE_COMMIT" in
  *[!0-9a-f]*) echo "base_commit is not hex: $BASE_COMMIT" >&2; exit 1;;
esac
[ "${#BASE_COMMIT}" -eq 40 ] || { echo "base_commit is not 40 chars: $BASE_COMMIT" >&2; exit 1; }

LICENSE_FILE="$DEST/LICENSE.txt"
if grep -q "Redistribution and use in source and binary forms" "$LICENSE_FILE" \
   && grep -q "Neither the name of the copyright holder" "$LICENSE_FILE"; then
  LICENSE="BSD-3-Clause"
else
  echo "Unrecognised license text in $LICENSE_FILE" >&2; exit 1
fi

if [ -f "$CONFIG" ] && [ "$REFRESH" -eq 0 ]; then
  recorded="$(python3 -c 'import sys,tomllib;print(tomllib.load(open(sys.argv[1],"rb"))["base_commit"])' "$CONFIG")"
  if [ "$recorded" != "$BASE_COMMIT" ]; then
    echo "$CONFIG base_commit=$recorded but $TAG^{commit}=$BASE_COMMIT" >&2; exit 1
  fi
  echo "verified $CONFIG: $TAG -> $BASE_COMMIT"
  exit 0
fi

mkdir -p "$(dirname "$CONFIG")"
# Keep hand-maintained tables (e.g. [image]) that follow the generated top-level keys.
TABLES=""
[ -f "$CONFIG" ] && TABLES="$(awk 'f||/^\[/{f=1;print}' "$CONFIG")"
cat > "$CONFIG" <<EOF
# Written by scripts/clone_repo.sh --refresh. Do not edit by hand.
repo = "pallets/click"
repo_url = "$REPO_URL"
tag = "$TAG"
base_commit = "$BASE_COMMIT"
upstream_main_commit = "$UPSTREAM_MAIN"
upstream_checked_at = "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
license = "$LICENSE"
EOF
[ -n "$TABLES" ] && printf '\n%s\n' "$TABLES" >> "$CONFIG"
echo "wrote $CONFIG: $TAG -> $BASE_COMMIT (main $UPSTREAM_MAIN, $LICENSE)"
