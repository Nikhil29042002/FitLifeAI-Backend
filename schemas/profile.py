from schemas.common import FlexibleModel


class ProfileUpdate(FlexibleModel):
    full_name: str | None = None
    name: str | None = None
    date_of_birth: str | None = None
    gender: str | None = None
    height: float | None = None
    height_cm: float | None = None
    weight: float | None = None
    current_weight_kg: float | None = None
    fitness_level: str | None = None
    fitness_goal: str | None = None
    activity_level: str | None = None
    target_weight: float | None = None
    target_weight_kg: float | None = None
