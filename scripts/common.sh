#!/usr/bin/env bash

STATE_DIR_NAME=".docker-state"
STATE_FILE_NAME="build-context.sha256"

sha256_file() {
  local file_path="$1"
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$file_path" | awk '{print $1}'
  else
    shasum -a 256 "$file_path" | awk '{print $1}'
  fi
}

compute_context_hash() {
  if ! command -v git >/dev/null 2>&1; then
    return 1
  fi
  if ! git -C "$PROJECT_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    return 1
  fi

  local files
  files="$(
    {
      git -C "$PROJECT_ROOT" ls-files -- Dockerfile docker-compose.yml .dockerignore backend frontend
      git -C "$PROJECT_ROOT" ls-files --others --exclude-standard -- Dockerfile docker-compose.yml .dockerignore backend frontend
    } | sort -u
  )"

  if [ -z "$files" ]; then
    return 1
  fi

  local temp_file
  temp_file="$(mktemp)"
  while IFS= read -r relative_path; do
    if [ -f "$PROJECT_ROOT/$relative_path" ]; then
      printf "%s  %s\n" "$(sha256_file "$PROJECT_ROOT/$relative_path")" "$relative_path" >> "$temp_file"
    fi
  done <<< "$files"

  if [ ! -s "$temp_file" ]; then
    rm -f "$temp_file"
    return 1
  fi

  local context_hash
  context_hash="$(sha256_file "$temp_file")"
  rm -f "$temp_file"
  printf "%s" "$context_hash"
}

state_file_path() {
  printf "%s/%s/%s" "$PROJECT_ROOT" "$STATE_DIR_NAME" "$STATE_FILE_NAME"
}

read_saved_context_hash() {
  local file_path
  file_path="$(state_file_path)"
  if [ -f "$file_path" ]; then
    tr -d " \n\r\t" < "$file_path"
  fi
}

write_saved_context_hash() {
  local hash_value="$1"
  local file_path
  file_path="$(state_file_path)"
  mkdir -p "$(dirname "$file_path")"
  printf "%s\n" "$hash_value" > "$file_path"
}

image_exists() {
  local image_name
  while IFS= read -r image_name; do
    if [ -n "$image_name" ] && docker image inspect "$image_name" >/dev/null 2>&1; then
      return 0
    fi
  done < <(docker compose config --images 2>/dev/null || true)
  return 1
}

prompt_yes_no() {
  local prompt_text="$1"
  local default_choice="${2:-N}"
  local answer

  if [ -t 0 ]; then
    if ! read -r -p "$prompt_text" answer; then
      answer="$default_choice"
    fi
  else
    answer="$default_choice"
    printf "%s%s (auto-selected: non-interactive shell)\n" "$prompt_text" "$answer"
  fi

  if [ -z "$answer" ]; then
    answer="$default_choice"
  fi
  case "$answer" in
    y|Y|yes|YES) return 0 ;;
    *) return 1 ;;
  esac
}

wait_for_app_health() {
  local url="${1:-http://127.0.0.1:8000/health}"
  local max_attempts="${2:-30}"
  local attempt=1

  while [ "$attempt" -le "$max_attempts" ]; do
    if curl -fsS "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
    attempt=$((attempt + 1))
  done

  return 1
}
