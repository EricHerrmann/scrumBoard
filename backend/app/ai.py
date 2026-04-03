from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI

DEFAULT_OPENAI_MODEL = "gpt-4.1-mini"
CONNECTIVITY_PROMPT = "What is 2+2? Reply with only the number."
BOARD_ASSISTANT_PROMPT = """
You are a Kanban assistant.
You are given:
- The current board JSON
- The user question
- Conversation history

Return only valid JSON with this exact schema:
{
  "response": "string",
  "board_update": null | {
    "columns": [
      {"id": "string", "title": "string", "cardIds": ["string"]}
    ],
    "cards": {
      "card-id": {"id": "string", "title": "string", "details": "string"}
    }
  }
}

Rules:
- If no board change is needed, set "board_update" to null.
- If board changes are needed, return the full board object in "board_update".
- Ensure all cardIds in each column exist in cards keys.
- Output JSON only. No markdown, no extra commentary.
""".strip()


def resolve_openai_model() -> str:
    return os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL)


def run_openai_connectivity_check() -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set")

    model = resolve_openai_model()
    client = OpenAI(api_key=api_key)
    response = client.responses.create(model=model, input=CONNECTIVITY_PROMPT)
    answer = (response.output_text or "").strip()

    return {
        "model": model,
        "prompt": "2+2",
        "answer": answer,
    }


def run_board_assistant(
    board_data: dict[str, Any],
    question: str,
    conversation_history: list[dict[str, str]],
) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set")

    model = resolve_openai_model()
    client = OpenAI(api_key=api_key)

    user_payload = {
        "question": question,
        "conversation_history": conversation_history,
        "board": board_data,
    }
    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": BOARD_ASSISTANT_PROMPT},
            {"role": "user", "content": json.dumps(user_payload, separators=(",", ":"))},
        ],
    )

    output_text = (response.output_text or "").strip()
    if not output_text:
        raise ValueError("AI structured output was empty")

    try:
        parsed = json.loads(output_text)
    except json.JSONDecodeError as exc:
        raise ValueError("AI structured output was not valid JSON") from exc

    if not isinstance(parsed, dict):
        raise ValueError("AI structured output must be a JSON object")

    response_text = parsed.get("response")
    if not isinstance(response_text, str) or not response_text.strip():
        raise ValueError("AI structured output missing non-empty 'response' string")

    board_update = parsed.get("board_update")
    if board_update is not None and not isinstance(board_update, dict):
        raise ValueError("AI structured output 'board_update' must be an object or null")

    return {
        "model": model,
        "response": response_text.strip(),
        "board_update": board_update,
    }
