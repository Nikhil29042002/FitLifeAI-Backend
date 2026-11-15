from typing import Any

from fastapi import APIRouter, Depends, Query

from deps import CurrentUser, get_current_user
from schemas.logs import CoachRequest
from services.ai_service import coach_reply
from services.crud import select_many

router = APIRouter(prefix="/ai", tags=["AI Coach"])


@router.post("/coach", summary="Ask the AI fitness coach")
def ask_coach(body: CoachRequest, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return coach_reply(user.id, body.message)


@router.get("/coach/history", summary="List saved coach messages")
def coach_history(
    user: CurrentUser = Depends(get_current_user),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[dict[str, Any]]:
    return select_many("coach_messages", user.id, order="created_at", descending=False, limit=limit)
