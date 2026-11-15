from fastapi import APIRouter

from database import schema_overview

router = APIRouter(tags=["Health"])


@router.get("/health", summary="API health check")
def health():
    return {"status": "ok", "service": "FitLife AI"}


@router.get("/health/schema", summary="Inspect live Supabase tables and columns")
def live_schema():
    return schema_overview()
