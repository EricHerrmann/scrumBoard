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


def login() -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": "user", "password": "password"},
    )
    assert response.status_code == 200


def test_connectivity_route_requires_auth() -> None:
    response = client.post("/api/ai/connectivity-check")
    assert response.status_code == 401


def test_connectivity_missing_key_returns_clear_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    login()
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    response = client.post("/api/ai/connectivity-check")
    assert response.status_code == 500
    assert response.json()["detail"] == "OPENAI_API_KEY is not set"


def test_connectivity_success_with_mocked_openai(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    login()
    monkeypatch.setenv("OPENAI_API_KEY", "dummy-key")

    def fake_connectivity() -> dict[str, str]:
        return {"model": "test-model", "prompt": "2+2", "answer": "4"}

    monkeypatch.setattr("app.main.run_openai_connectivity_check", fake_connectivity)

    response = client.post("/api/ai/connectivity-check")
    assert response.status_code == 200
    assert response.json() == {
        "ok": True,
        "model": "test-model",
        "prompt": "2+2",
        "answer": "4",
    }


def test_connectivity_external_error_returns_502(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    login()
    monkeypatch.setenv("OPENAI_API_KEY", "dummy-key")

    def failing_connectivity() -> dict[str, str]:
        raise RuntimeError("provider timeout")

    monkeypatch.setattr(
        "app.main.run_openai_connectivity_check",
        failing_connectivity,
    )

    response = client.post("/api/ai/connectivity-check")
    assert response.status_code == 502
    assert "OpenAI connectivity failed: provider timeout" in response.json()["detail"]
