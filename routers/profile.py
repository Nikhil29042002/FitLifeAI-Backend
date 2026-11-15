from typing import Any

from fastapi import APIRouter, Depends

from deps import CurrentUser, get_current_user
from schemas.profile import ProfileUpdate
from services.crud import select_one, upsert_owned

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", summary="Get the authenticated user's profile")
def get_profile(user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return select_one("profiles", user.id)


@router.put("", summary="Create or replace profile fields that exist in Supabase")
@router.patch("", summary="Update profile fields that exist in Supabase")
def update_profile(body: ProfileUpdate, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return upsert_owned("profiles", user.id, body.model_dump(exclude_unset=True))
