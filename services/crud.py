from typing import Any

from database import filter_to_columns, get_service_client, owner_column, table_columns
from services.errors import raise_from_supabase, require_row


def _query(table: str):
    return get_service_client().table(table)


def _owned_read(table: str, user_id: str):
    """Build a SELECT query scoped to the authenticated user."""
    return _query(table).select("*").eq(owner_column(table), user_id)


def _order_column(table: str, requested: str | None) -> str | None:
    columns = table_columns(table)
    if requested and requested in columns:
        return requested
    for name in ("created_at", "logged_at", "performed_at", "updated_at", "date", "id"):
        if name in columns:
            return name
    return None


def select_many(
    table: str,
    user_id: str,
    *,
    order: str | None = None,
    descending: bool = True,
    filters: dict[str, Any] | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    query = _owned_read(table, user_id)
    columns = table_columns(table)
    for key, value in (filters or {}).items():
        if value is None or key not in columns:
            continue
        query = query.eq(key, value)
    resolved_order = _order_column(table, order)
    if resolved_order:
        query = query.order(resolved_order, desc=descending)
    if limit:
        query = query.limit(limit)
    try:
        return query.execute().data or []
    except Exception as exc:
        raise_from_supabase(exc, fallback=f"Failed to load {table}")
        return []


def select_one(table: str, user_id: str, row_id: str | None = None) -> dict[str, Any]:
    query = _owned_read(table, user_id)
    if row_id:
        query = query.eq("id", row_id)
    try:
        data = query.limit(1).execute().data or []
    except Exception as exc:
        raise_from_supabase(exc, fallback=f"Failed to load {table}")
        data = []
    return require_row(data[0] if data else None, table)


def select_optional(table: str, user_id: str) -> dict[str, Any] | None:
    try:
        data = _owned_read(table, user_id).limit(1).execute().data or []
    except Exception as exc:
        raise_from_supabase(exc, fallback=f"Failed to load {table}")
        data = []
    return data[0] if data else None


def insert_row(table: str, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    body = filter_to_columns(table, payload, exclude={"id"})
    owner = owner_column(table)
    body[owner] = user_id
    if "user_id" in table_columns(table):
        body["user_id"] = user_id
    try:
        data = _query(table).insert(body).select("*").execute().data or []
    except Exception as exc:
        raise_from_supabase(exc, fallback=f"Failed to create {table} row")
        data = []
    return require_row(data[0] if data else None, table)


def upsert_owned(table: str, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    existing = select_optional(table, user_id)
    body = filter_to_columns(table, payload, exclude={"id", "user_id"})
    owner = owner_column(table)

    if existing:
        query = _query(table).update(body).eq(owner, user_id)
        if "id" in existing:
            query = query.eq("id", existing["id"])
        try:
            data = query.select("*").execute().data or []
        except Exception as exc:
            raise_from_supabase(exc, fallback=f"Failed to update {table}")
            data = []
        return data[0] if data else {**existing, **body}

    body[owner] = user_id
    if "user_id" in table_columns(table):
        body["user_id"] = user_id
    try:
        data = _query(table).insert(body).select("*").execute().data or []
    except Exception as exc:
        raise_from_supabase(exc, fallback=f"Failed to create {table} row")
        data = []
    return require_row(data[0] if data else None, table)


def update_row(table: str, user_id: str, row_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    body = filter_to_columns(table, payload, exclude={"id", "user_id"})
    if not body:
        return select_one(table, user_id, row_id)
    try:
        data = (
            _query(table)
            .update(body)
            .eq(owner_column(table), user_id)
            .eq("id", row_id)
            .select("*")
            .execute()
            .data
            or []
        )
    except Exception as exc:
        raise_from_supabase(exc, fallback=f"Failed to update {table}")
        data = []
    return require_row(data[0] if data else None, table)


def delete_row(table: str, user_id: str, row_id: str) -> dict[str, str]:
    try:
        data = (
            _query(table)
            .delete()
            .eq(owner_column(table), user_id)
            .eq("id", row_id)
            .select("*")
            .execute()
            .data
            or []
        )
    except Exception as exc:
        raise_from_supabase(exc, fallback=f"Failed to delete {table} row")
        data = []
    if not data:
        require_row(None, table)
    return {"id": row_id, "deleted": True}
