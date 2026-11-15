from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from postgrest.exceptions import APIError

from config import get_settings
from routers import api_router

settings = get_settings()

app = FastAPI(
    title="FitLife AI API",
    description=(
        "Backend for the FitLife AI Lovable app. Authentication uses Supabase Auth JWTs. "
        "Existing tables are never recreated. Live column names are loaded from PostgREST "
        "OpenAPI so writes only use columns that already exist. "
        "Open this spec at `/docs`."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=r"https://.*\.(lovable\.app|lovableproject\.com)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.exception_handler(APIError)
async def supabase_error_handler(_request: Request, exc: APIError):
    return JSONResponse(
        status_code=400,
        content={"detail": exc.message or "Supabase request failed"},
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(_request: Request, exc: Exception):
    if isinstance(exc, HTTPException):
        raise exc
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
