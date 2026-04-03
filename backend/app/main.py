from contextlib import asynccontextmanager
import os
from pathlib import Path
from typing import Any, Literal

from fastapi import Depends, FastAPI, HTTPException, Request, status
from pydantic import BaseModel, Field, ValidationError
from starlette.middleware.sessions import SessionMiddleware
from fastapi.staticfiles import StaticFiles
from app.ai import run_board_assistant, run_openai_connectivity_check
from app.db import default_board_data, initialize_database, load_board_json, save_board_json


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="PM MVP Backend", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("PM_SESSION_SECRET", "pm-dev-session-secret"),
    session_cookie="pm_session",
    same_site="lax",
    https_only=False,
)

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parents[1]
FRONTEND_EXPORT_DIR = PROJECT_ROOT / "frontend" / "out"
BACKEND_STATIC_DIR = APP_DIR / "static"
STATIC_DIR = FRONTEND_EXPORT_DIR if FRONTEND_EXPORT_DIR.exists() else BACKEND_STATIC_DIR

AUTH_USERNAME = "user"
AUTH_PASSWORD = "password"


class LoginPayload(BaseModel):
    username: str
    password: str


class CardPayload(BaseModel):
    id: str
    title: str
    details: str


class ColumnPayload(BaseModel):
    id: str
    title: str
    cardIds: list[str]


class BoardPayload(BaseModel):
    columns: list[ColumnPayload]
    cards: dict[str, CardPayload]


class ConversationMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class BoardAssistantRequest(BaseModel):
    question: str = Field(min_length=1)
    conversation_history: list[ConversationMessage] = Field(default_factory=list)


def get_authenticated_user(request: Request) -> str:
    username = request.session.get("username")
    if username != AUTH_USERNAME:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return username


def validate_board_payload(board: BoardPayload) -> None:
    card_keys = set(board.cards.keys())

    for key, card in board.cards.items():
        if key != card.id:
            raise ValueError(f"Card map key '{key}' must match card id '{card.id}'")

    for column in board.columns:
        missing_ids = [card_id for card_id in column.cardIds if card_id not in card_keys]
        if missing_ids:
            raise ValueError(f"Column '{column.id}' references unknown cards: {missing_ids}")


@app.get("/api/auth/session")
def read_session(request: Request) -> dict[str, str | bool]:
    username = request.session.get("username")
    if username == AUTH_USERNAME:
        return {"authenticated": True, "username": AUTH_USERNAME}
    return {"authenticated": False}


@app.post("/api/auth/login")
def login(payload: LoginPayload, request: Request) -> dict[str, str | bool]:
    if payload.username != AUTH_USERNAME or payload.password != AUTH_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    request.session["username"] = AUTH_USERNAME
    return {"authenticated": True, "username": AUTH_USERNAME}


@app.post("/api/auth/logout")
def logout(request: Request) -> dict[str, bool]:
    request.session.clear()
    return {"authenticated": False}


@app.get("/api/hello")
def read_hello(_: str = Depends(get_authenticated_user)) -> dict[str, str]:
    return {"message": "Hello from FastAPI API"}


@app.get("/api/board")
def read_board(user_id: str = Depends(get_authenticated_user)) -> dict[str, Any]:
    board = load_board_json(user_id=user_id)
    if board is None:
        board = default_board_data()
        save_board_json(user_id=user_id, board_data=board)
    return board


@app.put("/api/board")
def update_board(
    payload: BoardPayload, user_id: str = Depends(get_authenticated_user)
) -> dict[str, Any]:
    try:
        validate_board_payload(payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc
    board_data = payload.model_dump()
    save_board_json(user_id=user_id, board_data=board_data)
    return board_data


@app.post("/api/ai/connectivity-check")
def connectivity_check(_: str = Depends(get_authenticated_user)) -> dict[str, Any]:
    try:
        result = run_openai_connectivity_check()
        return {"ok": True, **result}
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except Exception as exc:  # pragma: no cover - external provider failures are non-deterministic
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"OpenAI connectivity failed: {exc}",
        ) from exc


@app.post("/api/ai/board-assistant")
def board_assistant(
    payload: BoardAssistantRequest, user_id: str = Depends(get_authenticated_user)
) -> dict[str, Any]:
    board = load_board_json(user_id=user_id)
    if board is None:
        board = default_board_data()
        save_board_json(user_id=user_id, board_data=board)

    history = [message.model_dump() for message in payload.conversation_history]

    try:
        ai_result = run_board_assistant(
            board_data=board,
            question=payload.question,
            conversation_history=history,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI structured output invalid: {exc}",
        ) from exc
    except Exception as exc:  # pragma: no cover - external provider failures are non-deterministic
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI board assistant request failed: {exc}",
        ) from exc

    board_update = ai_result.get("board_update")
    board_update_applied = False
    if board_update is not None:
        try:
            board_payload = BoardPayload.model_validate(board_update)
            validate_board_payload(board_payload)
        except ValidationError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"AI board update did not match required schema: {exc.errors()}",
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"AI board update failed validation: {exc}",
            ) from exc

        updated_board = board_payload.model_dump()
        save_board_json(user_id=user_id, board_data=updated_board)
        board_update = updated_board
        board_update_applied = True

    return {
        "response": ai_result["response"],
        "board_update": board_update,
        "board_update_applied": board_update_applied,
    }


@app.get("/health")
def read_health() -> dict[str, str]:
    return {"status": "ok"}


# Mount frontend static export at root after API routes so /api/* stays reachable.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="frontend")
