from schemas.common import FlexibleModel


class PreferencesUpsert(FlexibleModel):
    workout_location: str | None = None
    workout_days: list[str] | str | None = None
    session_duration: int | None = None
    available_equipment: list[str] | str | None = None
    dietary_preference: str | None = None
    food_allergies: list[str] | str | None = None
    preferred_cuisines: list[str] | str | None = None
    meals_per_day: int | None = None
