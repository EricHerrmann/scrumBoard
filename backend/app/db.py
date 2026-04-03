from __future__ import annotations

from copy import deepcopy
import json
import os
import sqlite3
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parents[1]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "pm.sqlite3"
DEFAULT_BOARD_ID = "default"
DEFAULT_BOARD_DATA: dict[str, Any] = {
    "columns": [
        {"id": "col-backlog", "title": "Backlog", "cardIds": ["card-1", "card-2"]},
        {"id": "col-discovery", "title": "Discovery", "cardIds": ["card-3"]},
        {"id": "col-progress", "title": "In Progress", "cardIds": ["card-4", "card-5"]},
        {"id": "col-review", "title": "Review", "cardIds": ["card-6"]},
        {"id": "col-done", "title": "Done", "cardIds": ["card-7", "card-8"]},
    ],
    "cards": {
        "card-1": {
            "id": "card-1",
            "title": "Align roadmap themes",
            "details": "Draft quarterly themes with impact statements and metrics.",
        },
        "card-2": {
            "id": "card-2",
            "title": "Gather customer signals",
            "details": "Review support tags, sales notes, and churn feedback.",
        },
        "card-3": {
            "id": "card-3",
            "title": "Prototype analytics view",
            "details": "Sketch initial dashboard layout and key drill-downs.",
        },
        "card-4": {
            "id": "card-4",
            "title": "Refine status language",
            "details": "Standardize column labels and tone across the board.",
        },
        "card-5": {
            "id": "card-5",
            "title": "Design card layout",
            "details": "Add hierarchy and spacing for scanning dense lists.",
        },
        "card-6": {
            "id": "card-6",
            "title": "QA micro-interactions",
            "details": "Verify hover, focus, and loading states.",
        },
        "card-7": {
            "id": "card-7",
            "title": "Ship marketing page",
            "details": "Final copy approved and asset pack delivered.",
        },
        "card-8": {
            "id": "card-8",
            "title": "Close onboarding sprint",
            "details": "Document release notes and share internally.",
        },
    },
}


def default_board_data() -> dict[str, Any]:
    return deepcopy(DEFAULT_BOARD_DATA)


def resolve_db_path(db_path: str | Path | None = None) -> Path:
    if db_path is not None:
        return Path(db_path)
    env_path = os.getenv("PM_DB_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


def initialize_database(db_path: str | Path | None = None) -> Path:
    resolved_path = resolve_db_path(db_path)
    resolved_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(resolved_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS user_boards (
                user_id TEXT NOT NULL,
                board_id TEXT NOT NULL DEFAULT 'default',
                board_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, board_id)
            )
            """
        )
        connection.commit()

    return resolved_path


def save_board_json(
    user_id: str,
    board_data: dict[str, Any],
    board_id: str = DEFAULT_BOARD_ID,
    db_path: str | Path | None = None,
) -> Path:
    resolved_path = initialize_database(db_path)
    serialized_board = json.dumps(board_data, separators=(",", ":"))

    with sqlite3.connect(resolved_path) as connection:
        connection.execute(
            """
            INSERT INTO user_boards (user_id, board_id, board_json)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, board_id) DO UPDATE SET
                board_json = excluded.board_json,
                updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, board_id, serialized_board),
        )
        connection.commit()

    return resolved_path


def load_board_json(
    user_id: str,
    board_id: str = DEFAULT_BOARD_ID,
    db_path: str | Path | None = None,
) -> dict[str, Any] | None:
    resolved_path = initialize_database(db_path)

    with sqlite3.connect(resolved_path) as connection:
        row = connection.execute(
            """
            SELECT board_json
            FROM user_boards
            WHERE user_id = ? AND board_id = ?
            """,
            (user_id, board_id),
        ).fetchone()

    if row is None:
        return None

    board_json = row[0]
    return json.loads(board_json)
