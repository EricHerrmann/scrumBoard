# Frontend Agent Notes

## Purpose

This directory contains the Next.js frontend MVP for a single-board Kanban UI with a cookie-session login gate.

## Current stack

- Next.js 16 (App Router)
- React 19 + TypeScript
- Tailwind CSS v4
- `@dnd-kit` for drag and drop
- Vitest + Testing Library for unit tests
- Playwright for e2e smoke tests

## Key files and responsibilities

- `src/app/page.tsx`: renders the root auth gate.
- `src/components/AuthGate.tsx`: login/logout flow and session check against backend auth APIs.
- `src/components/KanbanBoard.tsx`: owns board state and core board interactions.
- `src/components/AIChatSidebar.tsx`: sidebar chat UI, assistant request handling, and AI board update application hook.
- `src/components/KanbanColumn.tsx`: column shell, rename input, list rendering, add-card entry point.
- `src/components/KanbanCard.tsx`: sortable draggable card with delete action.
- `src/components/NewCardForm.tsx`: inline add-card form state and submit logic.
- `src/lib/kanban.ts`: board types, seed data, move logic, ID generation.
- `src/app/globals.css`: color tokens and global styles aligned with project palette.

## Current behavior baseline

- Board data loads from backend `/api/board` after auth succeeds.
- Columns are editable (rename in place).
- Cards can be added, deleted, and moved across columns via drag and drop.
- Board edits persist via backend `PUT /api/board`.
- Board state is preserved across page reloads.
- UI displays load/save failure messages and allows retry for load failures.
- AI sidebar supports conversation history, pending/loading states, and assistant responses.
- AI sidebar calls `/api/ai/board-assistant` and applies returned board updates immediately when present.
- On first load, the UI checks `/api/auth/session` and shows login when unauthenticated.
- Login uses hardcoded credentials (`user` / `password`) via backend `/api/auth/login`.
- Logout calls `/api/auth/logout` and returns the user to the login form.
- No AI sidebar exists yet.

## Test baseline

- Unit tests:
  - `src/components/AIChatSidebar.test.tsx` covers chat rendering and board-update callback behavior.
  - `src/components/AuthGate.test.tsx` covers unauthenticated login screen display.
  - `src/lib/kanban.test.ts` covers move-card behavior.
  - `src/components/KanbanBoard.test.tsx` covers render, API load/persist flow, rename, and add/remove card.
- E2E tests:
  - `tests/kanban.spec.ts` covers login, board load, add card, drag card between columns, logout, persistence after refresh, AI chat response, AI board updates, and regression checks with sidebar open.

## Commands

- Install deps: `npm install`
- Run dev server (frontend only): `npm run dev`
- Build: `npm run build`
- Unit tests: `npm run test:unit`
- E2E tests (against Dockerized full app): `npm run test:e2e`
- Full test pass: `npm run test:all`

## Editing guidance for future phases

- Keep UI behavior simple and MVP-oriented.
- Reuse existing board types from `src/lib/kanban.ts` unless migration requires a documented change.
- Preserve `data-testid` selectors unless tests are updated in the same change.
- Keep color usage aligned with tokens in `src/app/globals.css`.
- Keep auth-gating logic isolated in `AuthGate` and keep Kanban interaction logic in `KanbanBoard`.
