# Backend Agent Notes

## Purpose

This backend is a FastAPI service for the PM MVP. In Phase 10 it serves:

- The statically exported Next.js frontend at `/`
- Auth/session endpoints under `/api/auth/*`
- A protected sample API endpoint at `/api/hello`
- Protected board endpoints under `/api/board` for authenticated load/update
- OpenAI connectivity check endpoint at `/api/ai/connectivity-check`
- Structured AI board assistant endpoint at `/api/ai/board-assistant`
- A health endpoint at `/health`

## Structure

- `app/main.py`: FastAPI app setup, session middleware, auth routes, board routes, AI routes, and root static mount.
- `app/ai.py`: OpenAI connectivity helper and structured board-assistant helper.
- `app/db.py`: SQLite initialization and JSON board save/load helpers.
- `app/static/`: runtime static directory where Docker copies frontend export output.
- `tests/test_app.py`: backend tests for root page, auth flow, protected API, and health API.
- `tests/test_ai.py`: AI connectivity endpoint tests (auth, missing key, mocked success, provider failure).
- `tests/test_ai_board_assistant.py`: structured-output assistant tests (auth, no-op, update apply, malformed output handling).
- `tests/test_db.py`: database initialization and JSON persistence tests.
- `pyproject.toml`: Python project metadata and dependencies for `uv`.

## Current constraints

- Auth is cookie-session based with hardcoded credentials (`user` / `password`).
- Database modeling is implemented as SQLite JSON persistence per `(user_id, board_id)`.
- Board API behavior: unauthenticated requests are rejected; authenticated users can read and replace board JSON.
- Frontend integration is active: the Kanban UI reads/writes board state through `/api/board`.
- OpenAI endpoints use `OPENAI_API_KEY` and model from `OPENAI_MODEL` (default in code).
- Board-assistant responses must include structured JSON with `response` and optional `board_update`.
- The frontend sidebar now consumes `/api/ai/board-assistant` and applies returned board updates live.
- The Docker image is multi-stage and builds the frontend export before copying it into backend static assets.