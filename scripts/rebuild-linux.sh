#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${SCRIPT_DIR}/common.sh"

cd "${PROJECT_ROOT}"

docker compose build pm-app
if CURRENT_CONTEXT_HASH="$(compute_context_hash 2>/dev/null)"; then
  write_saved_context_hash "${CURRENT_CONTEXT_HASH}"
fi
docker compose up -d
docker compose ps

if ! wait_for_app_health "http://127.0.0.1:8000/health" 45; then
  echo "App container started but health endpoint did not become ready in time."
  docker compose logs --tail=80 pm-app || true
  exit 1
fi

echo "Rebuilt image and started app at http://localhost:8000"
