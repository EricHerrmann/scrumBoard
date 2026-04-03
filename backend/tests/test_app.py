from pathlib import Path
import sys

from fastapi.testclient import TestClient
import pytest

# Ensure backend root is importable in both local and container test runs.
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_session_cookie() -> None:
    client.cookies.clear()


@pytest.fixture(autouse=True)
def isolate_db_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("PM_DB_PATH", str(tmp_path / "pm-test.sqlite3"))


def test_root_serves_static_html() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "<html" in response.text.lower()


def test_login_rejects_invalid_credentials() -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "wrong-password"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_login_sets_cookie_and_allows_protected_api() -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert response.status_code == 200
    assert response.json() == {"authenticated": True, "username": "user"}
    assert "pm_session" in response.cookies

    hello_response = client.get("/api/hello")
    assert hello_response.status_code == 200
    assert hello_response.json() == {"message": "Hello from FastAPI API"}


def test_logout_invalidates_session() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert login_response.status_code == 200

    before_logout = client.get("/api/hello")
    assert before_logout.status_code == 200

    logout_response = client.post("/api/auth/logout")
    assert logout_response.status_code == 200
    assert logout_response.json() == {"authenticated": False}

    session_response = client.get("/api/auth/session")
    assert session_response.status_code == 200
    assert session_response.json() == {"authenticated": False}

    after_logout = client.get("/api/hello")
    assert after_logout.status_code == 401
    assert after_logout.json()["detail"] == "Authentication required"


def test_health_api() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_board_routes_require_authentication() -> None:
    get_response = client.get("/api/board")
    assert get_response.status_code == 401

    put_response = client.put("/api/board", json={"columns": [], "cards": {}})
    assert put_response.status_code == 401


def test_get_board_returns_default_for_new_user() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert login_response.status_code == 200

    board_response = client.get("/api/board")
    assert board_response.status_code == 200
    board = board_response.json()

    assert "columns" in board
    assert "cards" in board
    assert len(board["columns"]) == 5
    assert len(board["cards"]) >= 1


def test_put_board_persists_updates() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert login_response.status_code == 200

    updated_board = {
        "columns": [{"id": "col-a", "title": "A", "cardIds": ["card-a"]}],
        "cards": {"card-a": {"id": "card-a", "title": "Card A", "details": "Details A"}},
    }

    put_response = client.put("/api/board", json=updated_board)
    assert put_response.status_code == 200
    assert put_response.json() == updated_board

    get_response = client.get("/api/board")
    assert get_response.status_code == 200
    assert get_response.json() == updated_board


def test_put_board_rejects_invalid_card_reference() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert login_response.status_code == 200

    invalid_board = {
        "columns": [{"id": "col-a", "title": "A", "cardIds": ["missing-card"]}],
        "cards": {},
    }

    response = client.put("/api/board", json=invalid_board)
    assert response.status_code == 422
    assert "references unknown cards" in response.json()["detail"]


def test_put_board_rejects_mismatched_card_id_key() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert login_response.status_code == 200

    invalid_board = {
        "columns": [{"id": "col-a", "title": "A", "cardIds": ["card-a"]}],
        "cards": {
            "card-a": {"id": "different-id", "title": "Card A", "details": "Details A"}
        },
    }

    response = client.put("/api/board", json=invalid_board)
    assert response.status_code == 422
    assert "must match card id" in response.json()["detail"]


def test_put_board_rejects_invalid_payload_shape() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert login_response.status_code == 200

    invalid_payload = {"columns": [{"id": "col-a", "title": "A", "cardIds": []}]}
    response = client.put("/api/board", json=invalid_payload)
    assert response.status_code == 422
