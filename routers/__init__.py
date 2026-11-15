from fastapi import APIRouter

from routers.auth import router as auth_router
from routers.profile import router as profile_router
from routers.goals import router as goals_router
from routers.preferences import router as preferences_router
from routers.weight import router as weight_router
from routers.water import router as water_router
from routers.nutrition import router as nutrition_router
from routers.workouts import router as workouts_router
from routers.ai_coach import router as ai_coach_router
from routers.health import router as health_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(profile_router)
api_router.include_router(goals_router)
api_router.include_router(preferences_router)
api_router.include_router(weight_router)
api_router.include_router(water_router)
api_router.include_router(nutrition_router)
api_router.include_router(workouts_router)
api_router.include_router(ai_coach_router)
