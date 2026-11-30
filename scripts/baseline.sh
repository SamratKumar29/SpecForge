#!/usr/bin/env bash
# Build the click base image from config/click.toml and run the full suite 3x with no network.
# Temporary: moves into src/specforge/sandbox/docker.py in S2.3.
set -euo pipefail

CONFIG="${CONFIG:-config/click.toml}"
PY="${PY:-.venv/bin/python}"
RUNS="${RUNS:-3}"

BASE_COMMIT="$("$PY" -c 'import sys,tomllib;print(tomllib.load(open(sys.argv[1],"rb"))["base_commit"])' "$CONFIG")"
IMAGE="specforge/click-base:${BASE_COMMIT:0:12}"
OUT="work/baseline/$BASE_COMMIT"
mkdir -p "$OUT"

"$PY" - "$CONFIG" "$OUT/Dockerfile" <<'EOF'
import sys, tomllib, jinja2
cfg = tomllib.load(open(sys.argv[1], "rb"))
img = cfg["image"]
tpl = jinja2.Environment(undefined=jinja2.StrictUndefined, keep_trailing_newline=True).from_string(
    open("src/specforge/adapters/click/Dockerfile.j2").read())
open(sys.argv[2], "w").write(tpl.render(
    base_image=img["base"], workdir=img["workdir"], repo_url=cfg["repo_url"],
    base_commit=cfg["base_commit"], build_requirements=img["build_requirements"],
    test_requirements=img["test_requirements"]))
EOF

docker build -q -t "$IMAGE" -f "$OUT/Dockerfile" "$OUT" >/dev/null
echo "image $IMAGE $(docker image inspect -f '{{.Id}}' "$IMAGE")"

head_sha="$(docker run --rm --network none "$IMAGE" git -C /app rev-parse HEAD)"
dirty="$(docker run --rm --network none "$IMAGE" git -C /app status --porcelain)"
echo "HEAD $head_sha"
[ "$head_sha" = "$BASE_COMMIT" ] || { echo "HEAD != base_commit" >&2; exit 1; }
[ -z "$dirty" ] || { echo "git status not clean:"; echo "$dirty"; exit 1; } >&2
echo "git status --porcelain: clean"

for i in $(seq 1 "$RUNS"); do
  rc=0
  docker run --rm --network none "$IMAGE" python -m pytest -p no:cacheprovider -q -rfE \
    > "$OUT/run$i.log" 2>&1 || rc=$?
  echo "run $i: exit=$rc | $(tail -n 1 "$OUT/run$i.log")"
  [ "$rc" -eq 0 ] || { echo "baseline run $i failed, see $OUT/run$i.log" >&2; exit 1; }
done
