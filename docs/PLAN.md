# Project Plan (Approval Required Before Implementation)

This document defines the execution plan for the Project Management MVP. No implementation work starts until this plan is approved by the user.

## Ground Rules

- Use `OPENAI_API_KEY` from project `.env`.
- Make AI model configurable with a sensible default.
- Build the AI chat sidebar UI in a Cursor-style interaction pattern.
- Keep implementation simple and MVP-focused; avoid over-engineering.
- Include tests at each phase with clear success criteria.

## Key Decision Notes (For Review)

### 1) SQLite persistence shape options

#### Option A: JSON blob per board (recommended for MVP)
- **Shape:** one row per board with `board_json` text column.
- **Pros:** fastest to ship, maps directly to frontend structure, fewer joins, easy to version board payload.
- **Cons:** weaker queryability (harder analytics/filtering), partial updates require rewriting full JSON, data constraints enforced mostly in app logic.

#### Option B: normalized tables (`boards`, `columns`, `cards`)
- **Pros:** stronger data integrity, easier targeted updates, better query/report support, better long-term scaling.
- **Cons:** more backend complexity now, more migration/sync logic, slower MVP velocity.

#### Option C: hybrid (normalized metadata + JSON board state)
- **Pros:** balanced transition path and some queryability.
- **Cons:** duplication risk and sync bugs between canonical/derived data.

#### Recommended direction for this MVP
- Start with **Option A** (JSON blob per user board).
- Design schema so migration to Option B remains possible later.

#### Approval status
- **Approved option:** Option A (JSON blob per board).
- **Approval note:** User manually approved this recommendation during plan review.

### 2) Fake login state management options

#### Cookie-based session (recommended)
- **Pros:** server-authoritative auth state, easier backend route protection, closer to production patterns, cleaner logout invalidation.
- **Cons:** requires session middleware + cookie handling complexity.

#### Client-side only state (localStorage/in-memory)
- **Pros:** fastest to implement, minimal backend setup.
- **Cons:** weak security semantics, easy tampering, no real server guardrails, less representative of real auth flows.

#### Recommended direction for this MVP
- Use **cookie-based session** with hardcoded credentials (`user` / `password`).

#### Approval status
- **Approved option:** Cookie-based session.
- **Approval note:** User manually approved this recommendation during plan review.

### 3) Testing stack options

#### Backend test options
- **`pytest` + FastAPI `TestClient` (recommended):**
  - **Pros:** standard, fast, straightforward fixtures, excellent FastAPI compatibility.
  - **Cons:** request/response tests can miss true async race behavior unless explicitly covered.
- **`unittest`:**
  - **Pros:** built-in library, no dependency.
  - **Cons:** less ergonomic fixtures/parametrization than pytest.
- **API-only integration via external scripts:**
  - **Pros:** close to real deployment behavior.
  - **Cons:** slower and harder to debug than in-process tests.

#### Frontend test options
- **Vitest + Testing Library (recommended):**
  - **Pros:** fast component tests, strong React ergonomics.
  - **Cons:** does not fully replace browser E2E behavior.
- **Playwright E2E (recommended for critical paths only):**
  - **Pros:** realistic UI flows and regression confidence.
  - **Cons:** slower and heavier to maintain than unit tests.
- **Jest legacy stack:**
  - **Pros:** mature ecosystem.
  - **Cons:** slower defaults and less aligned with modern Vite-first tooling.

#### Recommended direction for this MVP
- Backend: **pytest + FastAPI TestClient**.
- Frontend: **Vitest + Testing Library** + a small **Playwright** smoke suite for key end-to-end flows.

#### Approval status
- **Approved option:** Backend `pytest` + FastAPI `TestClient`; frontend Vitest + Testing Library with Playwright smoke coverage.
- **Approval note:** User manually approved this recommendation during plan review.

## Phased Execution Plan

Each phase includes checklist items, tests, and success criteria.

### Phase 1: Planning and documentation (this phase)

#### Checklist
- [x] Expand `docs/PLAN.md` with detailed implementation phases, tests, and acceptance criteria.
- [x] Add decision notes for persistence, auth-state approach, and testing options (pros/cons).
- [x] Define explicit approval gate before coding.
- [x] Create `frontend/AGENTS.md` documenting current frontend baseline and constraints.

#### Tests
- [ ] Manual review: user confirms plan completeness and sequencing.
- [x] Manual review: user confirms architecture decisions or requested adjustments.

#### Success criteria
- [ ] User explicitly approves plan.
- [x] Open questions resolved.

---

### Phase 2: Scaffolding and baseline runtime

#### Checklist
- [x] Create backend FastAPI scaffold in `backend/`.
- [x] Add Docker setup to build and run backend + static assets.
- [x] Add cross-platform start/stop scripts in `scripts/` (Linux/macOS/Windows).
- [x] Serve simple example HTML at `/` and expose a simple API endpoint.
- [x] Ensure Python dependency management via `uv`.

#### Tests
- [x] Backend unit test for health/example endpoint. (Test file added: `backend/tests/test_app.py`)
- [x] Local integration test: start stack and verify `/` + API route.
- [x] Script validation test (start then stop cleanly).

#### Success criteria
- [x] Single command starts local app in Docker.
- [x] `/` renders hello-world page.
- [x] API endpoint responds successfully.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (Docker build/run, endpoint checks, and start/stop script checks passed).
- **Approval note:** User manually approved Phase 2 after local verification.

---

### Phase 3: Integrate existing frontend static build

#### Checklist
- [x] Wire frontend build output into backend static serving.
- [x] Ensure `/` renders existing Kanban demo from `frontend/`.
- [x] Add/update frontend build pipeline in Docker image.

#### Tests
- [x] Frontend unit tests (baseline interaction and rendering).
- [x] Integration test: static build is served correctly by backend.

#### Success criteria
- [x] Kanban demo visible at `/`.
- [x] Build passes locally and in Docker.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (frontend unit tests pass; Dockerized backend serves static Kanban at `/` and API route remains reachable).
- **Approval note:** User manually approved Phase 3 during review.
- **Approval timestamp:** 2026-04-02T11:30:35-05:00.

---

### Phase 4: Fake login with cookie session

#### Checklist
- [x] Add login form gate before board access.
- [x] Implement hardcoded credential check (`user` / `password`).
- [x] Set and validate cookie-backed session.
- [x] Add logout flow that clears session.
- [x] Protect board and API routes by session.

#### Tests
- [x] Backend tests: login success/failure, cookie creation, logout invalidation.
- [x] Frontend tests: login screen shown when logged out.
- [x] E2E smoke: login -> board visible -> logout -> login screen.

#### Success criteria
- [x] Unauthenticated users cannot access board data.
- [x] Login/logout behavior is stable and repeatable.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (backend auth tests pass, frontend auth unit test passes, and Playwright login/logout flows pass against Dockerized app).
- **Final test results:** Backend `5/5` passing, frontend unit `7/7` passing, Playwright e2e `4/4` passing.
- **Approval note:** User manually approved Phase 4 during review.
- **Approval timestamp:** 2026-04-02T11:51:41-05:00.

---

### Phase 5: Database modeling and sign-off

#### Checklist
- [x] Define SQLite schema for MVP persistence (JSON board payload per user board).
- [x] Document schema and migration path rationale in `docs/`.
- [x] Confirm DB auto-creation behavior when file does not exist.
- [x] Confirm future extensibility for multi-board support.
- [x] Record user manual approval date and time for Phase 5.

#### Tests
- [x] Unit tests for DB initialization and schema creation.
- [x] Unit tests for save/load board JSON operations.

#### Success criteria
- [x] User approves documented schema approach before API implementation continues.
- [x] User manually approves Phase 5 implementation.
- [x] DB initialization works from clean state.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (schema documented, DB auto-create behavior implemented, and DB modeling tests pass).
- **Approval note:** User manually approved Phase 5 during review.
- **Approval timestamp:** 2026-04-02T12:12:40-05:00.

---

### Phase 6: Backend Kanban API

#### Checklist
- [x] Implement routes to fetch and persist Kanban state by authenticated user.
- [x] Validate payload shape and enforce simple server-side constraints.
- [x] Keep API contract stable for frontend integration.

#### Tests
- [x] Backend unit/integration tests for all endpoints.
- [x] Auth-guard tests for protected routes.
- [x] Invalid payload tests (schema violations).

#### Success criteria
- [x] Authenticated CRUD-style board operations succeed.
- [x] Unauthenticated calls are rejected.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (backend test suite passes and Docker runtime checks confirm authenticated read/update flows).
- **Final test results:** Backend `15/15` passing.
- **Approval note:** User manually approved Phase 6 during review.
- **Approval timestamp:** 2026-04-02T12:26:14-05:00.

---

### Phase 7: Frontend-backend persistence integration

#### Checklist
- [x] Replace local-only board state with backend API reads/writes.
- [x] Ensure drag/drop, edit, and rename persist correctly.
- [x] Add UI handling for load/save failures.

#### Tests
- [x] Frontend unit tests for API data flow.
- [x] Integration tests for persisted board reload behavior.
- [x] E2E smoke: modify board -> refresh -> state persists.

#### Success criteria
- [x] Board operations persist across page reloads.
- [x] No regression in core Kanban interactions.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (frontend uses `/api/board` read/write with error handling and persistence verified after refresh).
- **Final test results:** Frontend unit `8/8` passing, Playwright e2e `5/5` passing, backend `15/15` passing.
- **Approval note:** User manually approved Phase 7 during review.
- **Approval timestamp:** 2026-04-02T12:46:19-05:00.

---

### Phase 8: Basic OpenAI connectivity

#### Checklist
- [x] Add backend OpenAI client wiring with `OPENAI_API_KEY`.
- [x] Add configurable model env var with sensible default.
- [x] Implement connectivity endpoint/test path using simple prompt (`2+2`).

#### Tests
- [x] Unit test for missing API key behavior.
- [x] Integration test for connectivity path (mocked + optional live toggle).

#### Success criteria
- [x] AI call succeeds with configured key/model.
- [x] Clear error surfaced if key is missing/invalid.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (backend tests cover missing-key and mocked connectivity; Docker runtime live check returned `4` for `2+2`).
- **Final test results:** Backend `19/19` passing; live connectivity endpoint returned `200` with answer `4`.
- **Approval note:** User manually approved Phase 8 during review.
- **Approval timestamp:** 2026-04-02T12:53:45-05:00.

---

### Phase 9: Structured-output AI board assistant

#### Checklist
- [x] Expand AI backend call to include board JSON + user message + conversation history.
- [x] Define strict structured output schema:
  - user-facing response text
  - optional board update payload
- [x] Validate AI response schema before applying updates.
- [x] Persist applied board updates through existing backend persistence path.

#### Tests
- [x] Unit tests for schema validation and failure handling.
- [x] Integration tests for no-op vs update response cases.
- [x] Tests for malformed model output behavior.

#### Success criteria
- [x] AI responses reliably parsed and handled.
- [x] Board updates apply only when schema-valid.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (structured response parsing enforced, update validation enforced, and live no-update assistant call succeeded).
- **Final test results:** Backend `25/25` passing; live `/api/ai/board-assistant` returned `200` with structured no-update response.
- **Approval note:** User manually approved Phase 9 during review.
- **Approval timestamp:** 2026-04-02T13:02:17-05:00.

---

### Phase 10: Cursor-style AI sidebar UX

#### Checklist
- [x] Implement sidebar chat UI styled in a Cursor-like interaction pattern.
- [x] Support conversational history display and pending/loading states.
- [x] Trigger backend AI calls from sidebar input.
- [x] Apply AI-proposed board updates and refresh UI state automatically.

#### Tests
- [x] Frontend unit tests for sidebar interactions and rendering states.
- [x] E2E smoke: ask AI -> response appears -> optional board update reflects.
- [x] Regression checks for drag/drop and edit behavior with sidebar open.

#### Success criteria
- [x] Sidebar feels cohesive with product UI and supports reliable chat flow.
- [x] Board updates from AI are visible immediately and persist.

#### Phase status
- **Execution status:** Implemented.
- **Validation status:** Fully validated (sidebar integrated with live backend assistant, renders chat history/loading, and applies AI updates to board state).
- **Final test results:** Frontend unit `10/10` passing, Playwright e2e `8/8` passing, backend `25/25` passing.
- **Approval note:** User manually approved final project delivery.
- **Approval timestamp:** 2026-04-02T13:40:03-05:00.

## Approval Gates

- Gate A (required): approve this plan before any implementation.
- Gate B (required): approve final DB modeling documentation in Phase 5 before Phase 6.

## Open Questions

- None at this time based on current direction.

## Final Project Sign-Off

- **Status:** Completed and approved.
- **Approved by user:** Yes.
- **Approval timestamp:** 2026-04-02T13:40:03-05:00.