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
    monkeypatch.setenv("PM_DB_PATH", str(tmp_path / "pm-ai-board.sqlite3"))


def login() -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert response.status_code == 200


def test_board_assistant_requires_authentication() -> None:
    response = client.post(
        "/api/ai/board-assistant",
        json={"question": "what should we do next?", "conversation_history": []},
    )
    assert response.status_code == 401


def test_board_assistant_no_update_response(monkeypatch: pytest.MonkeyPatch) -> None:
    login()
    captured: dict[str, object] = {}

    def fake_run(
        board_data: dict[str, object],
        question: str,
        conversation_history: list[dict[str, str]],
    ) -> dict[str, object]:
        captured["board_data"] = board_data
        captured["question"] = question
        captured["history"] = conversation_history
        return {
            "model": "test-model",
            "response": "No changes needed.",
            "board_update": None,
        }

    monkeypatch.setattr("app.main.run_board_assistant", fake_run)

    payload = {
        "question": "Any update?",
        "conversation_history": [{"role": "assistant", "content": "Previous summary"}],
    }
    response = client.post("/api/ai/board-assistant", json=payload)
    assert response.status_code == 200
    assert response.json() == {
        "response": "No changes needed.",
        "board_update": None,
        "board_update_applied": False,
    }

    assert captured["question"] == payload["question"]
    assert captured["history"] == payload["conversation_history"]
    board_data = captured["board_data"]
    assert isinstance(board_data, dict)
    assert "columns" in board_data
    assert "cards" in board_data


def test_board_assistant_applies_valid_board_update(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    login()

    updated_board = {
        "columns": [{"id": "col-a", "title": "A", "cardIds": ["card-a"]}],
        "cards": {
            "card-a": {"id": "card-a", "title": "Card A", "details": "From AI assistant"}
        },
    }

    def fake_run(
        board_data: dict[str, object],
        question: str,
        conversation_history: list[dict[str, str]],
    ) -> dict[str, object]:
        return {
            "model": "test-model",
            "response": "I updated the board.",
            "board_update": updated_board,
        }

    monkeypatch.setattr("app.main.run_board_assistant", fake_run)

    response = client.post(
        "/api/ai/board-assistant",
        json={"question": "Update the board", "conversation_history": []},
    )
    assert response.status_code == 200
    assert response.json() == {
        "response": "I updated the board.",
        "board_update": updated_board,
        "board_update_applied": True,
    }

    board_response = client.get("/api/board")
    assert board_response.status_code == 200
    assert board_response.json() == updated_board


def test_board_assistant_rejects_malformed_model_board_update(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    login()

    def fake_run(
        board_data: dict[str, object],
        question: str,
        conversation_history: list[dict[str, str]],
    ) -> dict[str, object]:
        return {
            "model": "test-model",
            "response": "Malformed update.",
            "board_update": {"columns": [{"id": "col-a", "title": "A", "cardIds": []}]},
        }

    monkeypatch.setattr("app.main.run_board_assistant", fake_run)

    response = client.post(
        "/api/ai/board-assistant",
        json={"question": "Break schema", "conversation_history": []},
    )
    assert response.status_code == 502
    assert "did not match required schema" in response.json()["detail"]


def test_board_assistant_rejects_invalid_card_reference(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    login()

    def fake_run(
        board_data: dict[str, object],
        question: str,
        conversation_history: list[dict[str, str]],
    ) -> dict[str, object]:
        return {
            "model": "test-model",
            "response": "Invalid reference update.",
            "board_update": {
                "columns": [{"id": "col-a", "title": "A", "cardIds": ["missing-card"]}],
                "cards": {},
            },
        }

    monkeypatch.setattr("app.main.run_board_assistant", fake_run)

    response = client.post(
        "/api/ai/board-assistant",
        json={"question": "Use missing card", "conversation_history": []},
    )
    assert response.status_code == 502
    assert "failed validation" in response.json()["detail"]


def test_board_assistant_handles_invalid_model_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    login()

    def fake_run(
        board_data: dict[str, object],
        question: str,
        conversation_history: list[dict[str, str]],
    ) -> dict[str, object]:
        raise ValueError("AI structured output was not valid JSON")

    monkeypatch.setattr("app.main.run_board_assistant", fake_run)

    response = client.post(
        "/api/ai/board-assistant",
        json={"question": "Return invalid output", "conversation_history": []},
    )
    assert response.status_code == 502
    assert "AI structured output invalid" in response.json()["detail"]
