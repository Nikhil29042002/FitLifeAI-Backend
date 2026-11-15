from typing import Any

from fastapi import APIRouter, Depends

from deps import CurrentUser, get_current_user
from schemas.preferences import PreferencesUpsert
from services.crud import select_optional, upsert_owned

router = APIRouter(prefix="/preferences", tags=["Preferences"])


@router.get("", summary="Get user preferences")
def get_preferences(user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return select_optional("user_preferences", user.id) or {}


@router.put("", summary="Create or update user preferences")
@router.patch("", summary="Patch user preferences")
def upsert_preferences(
    body: PreferencesUpsert,
    user: CurrentUser = Depends(get_current_user),
) -> dict[str, Any]:
    return upsert_owned("user_preferences", user.id, body.model_dump(exclude_unset=True))
