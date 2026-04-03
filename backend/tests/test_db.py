from pathlib import Path
import sqlite3
import sys

# Ensure backend root is importable in both local and container test runs.
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.db import DEFAULT_BOARD_ID, initialize_database, load_board_json, save_board_json


def test_initialize_database_creates_file_and_schema(tmp_path: Path) -> None:
    db_path = tmp_path / "nested" / "pm.sqlite3"
    resolved_path = initialize_database(db_path)

    assert resolved_path == db_path
    assert db_path.exists()

    with sqlite3.connect(db_path) as connection:
        table = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'user_boards'"
        ).fetchone()
        assert table is not None


def test_save_and_load_board_json_round_trip(tmp_path: Path) -> None:
    db_path = tmp_path / "pm.sqlite3"
    board = {"columns": [{"id": "col-backlog", "title": "Backlog", "cardIds": []}]}

    save_board_json("user", board, db_path=db_path)
    loaded = load_board_json("user", db_path=db_path)

    assert loaded == board


def test_load_missing_board_returns_none(tmp_path: Path) -> None:
    db_path = tmp_path / "pm.sqlite3"

    missing = load_board_json("missing-user", db_path=db_path)

    assert missing is None


def test_save_supports_multiple_board_ids_per_user(tmp_path: Path) -> None:
    db_path = tmp_path / "pm.sqlite3"
    default_board = {"name": "Default board"}
    planning_board = {"name": "Planning board"}

    save_board_json("user", default_board, board_id=DEFAULT_BOARD_ID, db_path=db_path)
    save_board_json("user", planning_board, board_id="planning", db_path=db_path)

    assert load_board_json("user", board_id=DEFAULT_BOARD_ID, db_path=db_path) == default_board
    assert load_board_json("user", board_id="planning", db_path=db_path) == planning_board
