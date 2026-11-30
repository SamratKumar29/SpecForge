#!/usr/bin/env bash
# Smoke test for the OpenRouter key. Usage: bash scripts/openrouter_check.sh [model] [stream]
set -euo pipefail

# Load .env from the repo root if present.
if [ -f .env ]; then set -a; . ./.env; set +a; fi
: "${OPENROUTER_API_KEY:?OPENROUTER_API_KEY is not set (put it in .env)}"

# Precedence: CLI arg > .env > default. BASE_URL is the API root, without /chat/completions.
MODEL="${1:-${SPECFORGE_LLM_MODEL:-openrouter/free}}"
STREAM="${2:-false}"
BASE_URL="${SPECFORGE_LLM_BASE_URL:-https://openrouter.ai/api/v1}"
BASE_URL="${BASE_URL%/}"
BASE_URL="${BASE_URL%/chat/completions}"
echo "model=$MODEL endpoint=$BASE_URL/chat/completions stream=$STREAM" >&2

if [ "$STREAM" = "true" ]; then
  curl -N --max-time 60 "$BASE_URL/chat/completions" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $OPENROUTER_API_KEY" \
    -d "{\"model\":\"$MODEL\",\"stream\":true,\"messages\":[{\"role\":\"user\",\"content\":\"Hello\"}]}"
else
  curl -sS --max-time 60 -w '\nHTTP %{http_code}\n' "$BASE_URL/chat/completions" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $OPENROUTER_API_KEY" \
    -d "{\"model\":\"$MODEL\",\"stream\":false,\"messages\":[{\"role\":\"user\",\"content\":\"Hello\"}]}"
fi
echo