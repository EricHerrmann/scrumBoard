# PM MVP Runbook

## Overview

This project is a Dockerized Project Management MVP with:

- Next.js frontend (statically exported and served by FastAPI)
- FastAPI backend APIs (auth, board persistence, AI connectivity, AI board assistant)
- SQLite local persistence

## Prerequisites

- Docker and Docker Compose installed
- `.env` file in project root with at least:
  - `OPENAI_API_KEY`
  - optional `OPENAI_MODEL` (defaults in backend if missing)

## Start and stop

From project root:

- Linux:
  - start (reuse image): `./scripts/start-linux.sh`
  - rebuild + start: `./scripts/rebuild-linux.sh`
  - stop only (keep containers/networks/images): `./scripts/stop-linux.sh`
  - full teardown: `./scripts/stop-linux.sh --down`
  - teardown + remove images: `./scripts/stop-linux.sh --remove-images`
- macOS:
  - start (reuse image): `./scripts/start-mac.sh`
  - rebuild + start: `./scripts/rebuild-mac.sh`
  - stop only (keep containers/networks/images): `./scripts/stop-mac.sh`
  - full teardown: `./scripts/stop-mac.sh --down`
  - teardown + remove images: `./scripts/stop-mac.sh --remove-images`
- Windows:
  - start (reuse image): `scripts\start-windows.bat`
  - rebuild + start: `scripts\rebuild-windows.bat`
  - stop only (keep containers/networks/images): `scripts\stop-windows.bat`
  - full teardown: `scripts\stop-windows.bat --down`
  - teardown + remove images: `scripts\stop-windows.bat --remove-images`

Linux/macOS startup checks for source changes in the Docker build context and prompts whether to rebuild. Windows startup prompts for rebuild when `git status` shows changes in the same context.
Linux/macOS start/rebuild scripts wait for `GET /health` before printing the final "App is running" message.

App URL: `http://localhost:8000`

## Login credentials (MVP)

- Username: `user`
- Password: `password`

## Useful endpoints

- Health: `GET /health`
- Auth:
  - `GET /api/auth/session`
  - `POST /api/auth/login`
  - `POST /api/auth/logout`
- Board:
  - `GET /api/board`
  - `PUT /api/board`
- AI:
  - `POST /api/ai/connectivity-check`
  - `POST /api/ai/board-assistant`

## Test commands

### Frontend

- Unit: `cd frontend && npm run test:unit`
- E2E: `cd frontend && npm run test:e2e`

### Backend

- Full backend tests in Docker:
  - `docker compose build pm-app`
  - `docker compose run --rm pm-app sh -lc "uv sync --dev && uv run pytest tests/test_app.py tests/test_db.py tests/test_ai.py tests/test_ai_board_assistant.py"`

## Key docs

- Project execution plan: `docs/PLAN.md`
- Database modeling: `docs/DATABASE.md`
