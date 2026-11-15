from typing import Any

from fastapi import APIRouter, Depends, Query

from database import table_columns
from deps import CurrentUser, get_current_user
from schemas.common import DeleteResponse
from schemas.logs import WorkoutCreate, WorkoutUpdate
from services.crud import delete_row, insert_row, select_many, select_one, update_row

router = APIRouter(prefix="/workouts", tags=["Workouts"])


def _with_exercises(user_id: str, workout: dict[str, Any]) -> dict[str, Any]:
    try:
        columns = table_columns("workout_exercises")
    except Exception:
        return workout
    if "workout_id" not in columns:
        return workout
    exercises = select_many(
        "workout_exercises",
        user_id,
        filters={"workout_id": workout.get("id")},
        order="created_at" if "created_at" in columns else None,
        descending=False,
    )
    return {**workout, "exercises": exercises}


@router.get("", summary="List workouts")
def list_workouts(
    user: CurrentUser = Depends(get_current_user),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[dict[str, Any]]:
    workouts = select_many("workouts", user.id, order="created_at", limit=limit)
    return [_with_exercises(user.id, workout) for workout in workouts]


@router.get("/{workout_id}", summary="Get one workout")
def get_workout(workout_id: str, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    return _with_exercises(user.id, select_one("workouts", user.id, workout_id))


@router.post("", summary="Create a workout", status_code=201)
def create_workout(body: WorkoutCreate, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    payload = body.model_dump(exclude_unset=True)
    exercises = payload.pop("exercises", None) or []
    workout = insert_row("workouts", user.id, payload)
    stored = []
    for exercise in exercises:
        data = exercise if isinstance(exercise, dict) else exercise
        data = {**data, "workout_id": workout["id"]}
        stored.append(insert_row("workout_exercises", user.id, data))
    return {**workout, "exercises": stored}


@router.patch("/{workout_id}", summary="Update a workout")
def patch_workout(
    workout_id: str,
    body: WorkoutUpdate,
    user: CurrentUser = Depends(get_current_user),
) -> dict[str, Any]:
    return _with_exercises(
        user.id, update_row("workouts", user.id, workout_id, body.model_dump(exclude_unset=True))
    )


@router.delete("/{workout_id}", response_model=DeleteResponse, summary="Delete a workout")
def remove_workout(workout_id: str, user: CurrentUser = Depends(get_current_user)) -> dict[str, Any]:
    try:
        if "workout_id" in table_columns("workout_exercises"):
            rows = select_many("workout_exercises", user.id, filters={"workout_id": workout_id})
            for row in rows:
                delete_row("workout_exercises", user.id, row["id"])
    except Exception:
        pass
    return delete_row("workouts", user.id, workout_id)
