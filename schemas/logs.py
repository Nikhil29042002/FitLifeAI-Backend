from schemas.common import FlexibleModel


class WeightCreate(FlexibleModel):
    weight: float | None = None
    weight_kg: float | None = None
    notes: str | None = None
    date: str | None = None
    logged_at: str | None = None


class WaterCreate(FlexibleModel):
    amount: float | None = None
    amount_ml: float | None = None
    date: str | None = None
    logged_at: str | None = None


class NutritionCreate(FlexibleModel):
    meal_type: str | None = None
    food_name: str | None = None
    calories: float | None = None
    protein_g: float | None = None
    carbs_g: float | None = None
    fat_g: float | None = None
    quantity: float | None = None
    unit: str | None = None
    logged_at: str | None = None
    date: str | None = None


class WorkoutExerciseIn(FlexibleModel):
    exercise_name: str | None = None
    sets: int | None = None
    reps: int | None = None
    weight: float | None = None
    duration_seconds: int | None = None
    notes: str | None = None


class WorkoutCreate(FlexibleModel):
    name: str | None = None
    workout_type: str | None = None
    duration_minutes: int | None = None
    calories_burned: float | None = None
    notes: str | None = None
    performed_at: str | None = None
    date: str | None = None
    exercises: list[WorkoutExerciseIn] | None = None


class WorkoutUpdate(FlexibleModel):
    name: str | None = None
    workout_type: str | None = None
    duration_minutes: int | None = None
    calories_burned: float | None = None
    notes: str | None = None
    performed_at: str | None = None
    date: str | None = None


class CoachRequest(FlexibleModel):
    message: str
