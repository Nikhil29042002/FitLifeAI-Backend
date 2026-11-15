from typing import Any

from fastapi import APIRouter, Depends

from deps import CurrentUser, get_current_user
from schemas.goals import GoalUpsert
from services.crud import select_many, select_optional, upsert_owned

router = APIRouter(prefix="/goals", tags=["Goals"])


@router.get("", summary="Get fitness goals")
def get_goals(user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    rows = select_many("user_goals", user.id)
    return {"goals": rows, "current": rows[0] if rows else select_optional("user_goals", user.id)}


@router.put("", summary="Create or update fitness goals")
@router.patch("", summary="Patch fitness goals")
def upsert_goals(body: GoalUpsert, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return upsert_owned("user_goals", user.id, body.model_dump(exclude_unset=True))
