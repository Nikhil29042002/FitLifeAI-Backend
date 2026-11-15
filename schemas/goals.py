from schemas.common import FlexibleModel


class GoalUpsert(FlexibleModel):
    goal_type: str | None = None
    target_value: float | None = None
    current_value: float | None = None
    start_date: str | None = None
    target_date: str | None = None
    status: str | None = None
    primary_goal: str | None = None
    target_weight: float | None = None
    target_weight_kg: float | None = None
    calories_target: float | None = None
    daily_calorie_target: float | None = None
    protein_target: float | None = None
    carbs_target: float | None = None
    fat_target: float | None = None
    water_target: float | None = None
    daily_water_target_ml: float | None = None
    weekly_workouts: int | None = None
    weekly_workout_target: int | None = None
