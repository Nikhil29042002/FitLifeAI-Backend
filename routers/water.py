

from typing import Any

from fastapi import APIRouter, Depends, Query

from deps import CurrentUser, get_current_user
from schemas.common import DeleteResponse
from schemas.logs import WaterCreate
from services.crud import delete_row, insert_row, select_many

router = APIRouter(prefix="/water", tags=["Water"])


@router.get("", summary="List water intake logs")
def list_water(
    user: CurrentUser = Depends(get_current_user),
    limit: int = Query(default=90, ge=1, le=365),
) -> list[dict[str, Any]]:
    return select_many(
        "water_logs",
        user.id,
        order="created_at",
        limit=limit,
    )


@router.post("", summary="Add a water intake log", status_code=201)
def create_water(
    body: WaterCreate,
    user: CurrentUser = Depends(get_current_user),
) -> dict[str, Any]:
    payload = body.model_dump(exclude_unset=True)

    if "amount_ml" in payload:
        payload["amount_ml"] = int(float(payload["amount_ml"]))

    return insert_row("water_logs", user.id, payload)


@router.delete(
    "/{log_id}",
    response_model=DeleteResponse,
    summary="Delete a water intake log",
)
def remove_water(
    log_id: str,
    user: CurrentUser = Depends(get_current_user),
) -> dict[str, Any]:
    return delete_row("water_logs", user.id, log_id)