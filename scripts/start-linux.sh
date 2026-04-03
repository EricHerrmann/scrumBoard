#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${SCRIPT_DIR}/common.sh"

cd "${PROJECT_ROOT}"

NEEDS_REBUILD=0
CURRENT_CONTEXT_HASH=""
SAVED_CONTEXT_HASH=""

if CURRENT_CONTEXT_HASH="$(compute_context_hash 2>/dev/null)"; then
  SAVED_CONTEXT_HASH="$(read_saved_context_hash || true)"
fi

if ! image_exists; then
  echo "No local pm-app image found."
  if prompt_yes_no "Build image now? [Y/n]: " "Y"; then
    NEEDS_REBUILD=1
  else
    echo "Cannot start without an image. Run ./scripts/rebuild-linux.sh or retry start."
    exit 1
  fi
elif [ -n "${CURRENT_CONTEXT_HASH}" ] && [ "${CURRENT_CONTEXT_HASH}" != "${SAVED_CONTEXT_HASH}" ]; then
  echo "Detected source changes since the last recorded rebuild."
  if prompt_yes_no "Rebuild image before startup? [y/N]: " "N"; then
    NEEDS_REBUILD=1
  fi
fi

if [ "${NEEDS_REBUILD}" -eq 1 ]; then
  docker compose build pm-app
  if [ -n "${CURRENT_CONTEXT_HASH}" ]; then
    write_saved_context_hash "${CURRENT_CONTEXT_HASH}"
  fi
fi

docker compose up -d
docker compose ps

if ! wait_for_app_health "http://127.0.0.1:8000/health" 45; then
  echo "App container started but health endpoint did not become ready in time."
  docker compose logs --tail=80 pm-app || true
  exit 1
fi

echo "App is running at http://localhost:8000"
