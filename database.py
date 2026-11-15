from functools import lru_cache
from typing import Any

import httpx
from fastapi import HTTPException, status
from supabase import Client, create_client

from config import get_settings

EXISTING_TABLES = (
    "profiles",
    "user_goals",
    "user_preferences",
    "water_logs",
    "weight_logs",
)

OPTIONAL_TABLES = (
    "nutrition_logs",
    "workouts",
    "workout_exercises",
    "coach_messages",
)


@lru_cache
def get_service_client() -> Client:
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_service_role_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in .env",
        )
    return create_client(settings.supabase_url, settings.supabase_service_role_key)


@lru_cache
def get_anon_client() -> Client:
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_anon_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="SUPABASE_URL and SUPABASE_ANON_KEY must be set in .env",
        )
    return create_client(settings.supabase_url, settings.supabase_anon_key)


def _openapi_headers() -> dict[str, str]:
    settings = get_settings()
    return {
        "apikey": settings.supabase_service_role_key,
        "Authorization": f"Bearer {settings.supabase_service_role_key}",
        "Accept": "application/openapi+json",
    }


@lru_cache
def inspect_schema() -> dict[str, dict[str, Any]]:
    """Load live PostgREST column definitions. Does not create or alter tables."""
    settings = get_settings()
    url = f"{settings.supabase_url.rstrip('/')}/rest/v1/"
    try:
        response = httpx.get(url, headers=_openapi_headers(), timeout=20.0)
        response.raise_for_status()
        spec = response.json()
    except Exception as exc:
        raise RuntimeError(f"Could not inspect Supabase schema: {exc}") from exc

    definitions = {}
    definitions.update(spec.get("definitions") or {})
    definitions.update((spec.get("components") or {}).get("schemas") or {})
    tables: dict[str, dict[str, Any]] = {}
    for name, definition in definitions.items():
        if not isinstance(definition, dict):
            continue
        properties = definition.get("properties") or {}
        if not properties:
            continue
        tables[name] = {
            "columns": sorted(properties.keys()),
            "required": definition.get("required") or [],
            "properties": properties,
        }
    return tables


def get_table_schema(table: str) -> dict[str, Any]:
    schema = inspect_schema()
    if table not in schema:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=(
                f"Table '{table}' is not present in this Supabase project. "
                "Existing tables were not modified. Run sql/new_tables.sql in the "
                "Supabase SQL editor only for nutrition, workouts, and coach messages."
            ),
        )
    return schema[table]


def table_columns(table: str) -> set[str]:
    return set(get_table_schema(table).get("columns") or [])


def owner_column(table: str) -> str:
    columns = table_columns(table)
    if table == "profiles" and "user_id" not in columns and "id" in columns:
        return "id"
    if "user_id" in columns:
        return "user_id"
    if "id" in columns:
        return "id"
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"Table '{table}' has no user ownership column (user_id or id).",
    )


COLUMN_ALIASES = {
    "weight_logs": (("weight", "weight_kg"),),
    # Existing FitLife schema stores water as quantity_ml.
    "water_logs": (("amount", "quantity_ml"), ("amount_ml", "quantity_ml")),
    "profiles": (
        ("height", "height_cm"),
        ("weight", "current_weight_kg"),
        ("target_weight", "target_weight_kg"),
        ("name", "full_name"),
    ),
    "user_goals": (
        ("primary_goal", "goal_type"),
        ("target_weight", "target_value"),
        ("target_weight_kg", "target_value"),
    ),
}


def filter_to_columns(table: str, payload: dict[str, Any], *, exclude: set[str] | None = None) -> dict[str, Any]:
    columns = table_columns(table)
    blocked = exclude or set()
    data = dict(payload)
    for source, dest in COLUMN_ALIASES.get(table, ()):
        if dest in columns and dest not in data and source in data:
            data[dest] = data[source]
    return {
        key: value
        for key, value in data.items()
        if key in columns and key not in blocked and value is not None
    }


def schema_overview() -> dict[str, Any]:
    schema = inspect_schema()
    return {
        "existing_tables": {
            name: schema[name]["columns"]
            for name in EXISTING_TABLES
            if name in schema
        },
        "missing_existing_tables": [name for name in EXISTING_TABLES if name not in schema],
        "optional_feature_tables": {
            name: schema[name]["columns"]
            for name in OPTIONAL_TABLES
            if name in schema
        },
        "missing_optional_tables": [name for name in OPTIONAL_TABLES if name not in schema],
    }
