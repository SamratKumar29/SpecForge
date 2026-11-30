#!/usr/bin/env bash
# Remove leftovers of Harbor trials (docs/harbor-notes.md H6): stopped containers and
# `<trial>__env-main` images whose compose project is `<trial>__env`. Idempotent.
# Running containers and images still in use are left alone.
set -euo pipefail

label=com.docker.compose.project
# Trial name = sanitized lowercased `<task_name[:32]>__<7-char shortuuid>` (H/models/trial/config.py:585-588).
project_re='__[a-z0-9]{7}__env$'

containers=$(docker ps -a --filter "label=$label" \
    --filter status=created --filter status=exited --filter status=dead \
    --format "{{.ID}} {{.Label \"$label\"}}" | awk -v re="$project_re" '$2 ~ re {print $1}')
if [[ -n "$containers" ]]; then
    echo "removing containers:" $containers
    docker rm $containers >/dev/null
fi

images=$(docker images --filter "label=$label" --filter label=com.docker.compose.service=main \
    --format '{{.Repository}}:{{.Tag}}' | grep -E '__[a-z0-9]{7}__env-main:' || true)
removed=0
for img in $images; do
    proj=$(docker image inspect --format "{{index .Config.Labels \"$label\"}}" "$img")
    [[ "$proj" =~ $project_re && "$img" == "$proj-main:"* ]] || continue
    if docker rmi "$img" >/dev/null 2>&1; then
        echo "removed image $img"
        removed=$((removed + 1))
    else
        echo "kept image $img (in use)"
    fi
done
echo "docker-clean: $(wc -w <<<"$containers") container(s), $removed image(s) removed"
