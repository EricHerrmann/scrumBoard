# Database Modeling (Phase 5)

## Approved persistence direction

- Use SQLite with one JSON board payload per `(user_id, board_id)` row.
- This follows the approved MVP recommendation for speed and simplicity.

## Database file location

- Default path: `data/pm.sqlite3` (relative to project root).
- Override path via environment variable: `PM_DB_PATH`.
- Behavior: if the DB file or parent directory does not exist, it is created automatically.

## Schema

Table: `user_boards`

- `user_id` `TEXT NOT NULL`
- `board_id` `TEXT NOT NULL DEFAULT 'default'`
- `board_json` `TEXT NOT NULL`
- `created_at` `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP`
- `updated_at` `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP`
- `PRIMARY KEY (user_id, board_id)`

## Rationale

- Keeps MVP storage simple and maps directly to frontend board state.
- Avoids early over-modeling before backend CRUD behavior is finalized.
- Preserves straightforward migration options to normalized tables later.

## Multi-board extensibility

- MVP uses one board per user (`board_id = 'default'`).
- Schema already supports additional boards per user by varying `board_id`.
- No schema change needed to enable multi-board support in a future phase.

## Validation completed in Phase 5

- DB initialization test verifies file + schema creation.
- JSON save/load round-trip test verifies persistence behavior.
- Missing-board lookup test verifies safe empty result.
- Multi-board-per-user test verifies future-compatible board keying.

## Pending sign-off

- User review and manual approval of this Phase 5 modeling approach is required before Phase 6.
