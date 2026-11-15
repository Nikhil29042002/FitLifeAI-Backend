from typing import Any

from fastapi import APIRouter, Depends, Query

from deps import CurrentUser, get_current_user
from schemas.common import DeleteResponse
from schemas.logs import WeightCreate
from services.crud import delete_row, insert_row, select_many

router = APIRouter(prefix="/weight", tags=["Weight"])


@router.get("", summary="List weight logs")
def list_weight(
    user: CurrentUser = Depends(get_current_user),
    limit: int = Query(default=90, ge=1, le=365),
) -> list[dict[str, Any]]:
    return select_many("weight_logs", user.id, order="created_at", limit=limit)


@router.post("", summary="Add a weight log", status_code=201)
def create_weight(body: WeightCreate, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return insert_row("weight_logs", user.id, body.model_dump(exclude_unset=True))


@router.delete("/{log_id}", response_model=DeleteResponse, summary="Delete a weight log")
def remove_weight(log_id: str, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return delete_row("weight_logs", user.id, log_id)
