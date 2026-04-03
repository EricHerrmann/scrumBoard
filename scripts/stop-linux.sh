#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${PROJECT_ROOT}"

FULL_DOWN=0
REMOVE_IMAGES=0

for arg in "$@"; do
  case "$arg" in
    --down)
      FULL_DOWN=1
      ;;
    --remove-images)
      FULL_DOWN=1
      REMOVE_IMAGES=1
      ;;
    *)
      echo "Unknown argument: $arg"
      echo "Usage: ./scripts/stop-linux.sh [--down] [--remove-images]"
      exit 1
      ;;
  esac
done

if [ "${FULL_DOWN}" -eq 1 ]; then
  if [ "${REMOVE_IMAGES}" -eq 1 ]; then
    docker compose down --rmi local
  else
    docker compose down
  fi
else
  docker compose stop
fi

docker compose ps
