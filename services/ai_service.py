from typing import Any

import httpx
from fastapi import HTTPException, status

from config import get_settings
from services.crud import insert_row, select_many, select_optional


SYSTEM_PROMPT = (
    "You are FitLife AI, a practical fitness and nutrition coach. "
    "Use the user's stored profile, goals, preferences, weight, water, meals, "
    "and workouts when they are provided. Give specific, safe advice. "
    "Do not invent medical diagnoses. If data is missing, say so and ask a short follow-up."
)


def _context_blob(user_id: str) -> str:
    pieces: list[str] = []
    for label, table, kwargs in (
        ("profile", "profiles", {}),
        ("goals", "user_goals", {}),
        ("preferences", "user_preferences", {}),
        ("latest_weight", "weight_logs", {"order": "created_at", "limit": 5}),
        ("recent_water", "water_logs", {"order": "created_at", "limit": 10}),
        ("recent_meals", "nutrition_logs", {"order": "created_at", "limit": 10}),
        ("recent_workouts", "workouts", {"order": "created_at", "limit": 10}),
    ):
        try:
            if table in {"profiles", "user_goals", "user_preferences"}:
                row = select_optional(table, user_id)
                pieces.append(f"{label}: {row}")
            else:
                order = kwargs.get("order")
                if order:
                    from database import table_columns

                    columns = table_columns(table)
                    if order not in columns:
                        for fallback in ("logged_at", "performed_at", "date", "created_at"):
                            if fallback in columns:
                                order = fallback
                                break
                rows = select_many(
                    table,
                    user_id,
                    order=order,
                    limit=kwargs.get("limit"),
                )
                pieces.append(f"{label}: {rows}")
        except HTTPException:
            pieces.append(f"{label}: unavailable")
    return "\n".join(pieces)


def _complete(messages: list[dict[str, str]]) -> str:
    settings = get_settings()
    if settings.groq_api_key:
        url = "https://api.groq.com/openai/v1/chat/completions"
        api_key = settings.groq_api_key
        model = settings.groq_model
    elif settings.openai_api_key:
        url = "https://api.openai.com/v1/chat/completions"
        api_key = settings.openai_api_key
        model = settings.openai_model
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Set GROQ_API_KEY or OPENAI_API_KEY to use the AI coach.",
        )

    try:
        response = httpx.post(
            url,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": messages, "temperature": 0.4},
            timeout=45.0,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI provider request failed: {exc}",
        ) from exc


def coach_reply(user_id: str, message: str) -> dict[str, Any]:
    context = _context_blob(user_id)
    history: list[dict[str, Any]] = []
    try:
        history = list(
            reversed(
                select_many("coach_messages", user_id, order="created_at", descending=True, limit=12)
            )
        )
    except HTTPException:
        history = []

    messages = [{"role": "system", "content": SYSTEM_PROMPT + "\n\nUser data:\n" + context}]
    for item in history:
        role = item.get("role") or "user"
        content = item.get("content") or item.get("message")
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": str(content)})
    messages.append({"role": "user", "content": message})

    reply = _complete(messages)

    stored_user = None
    stored_assistant = None
    try:
        stored_user = insert_row("coach_messages", user_id, {"role": "user", "content": message, "message": message})
        stored_assistant = insert_row(
            "coach_messages",
            user_id,
            {"role": "assistant", "content": reply, "message": reply},
        )
    except HTTPException:
        pass

    return {
        "reply": reply,
        "user_message": stored_user,
        "assistant_message": stored_assistant,
    }
