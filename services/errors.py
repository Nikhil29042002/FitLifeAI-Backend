from fastapi import HTTPException, status
from postgrest.exceptions import APIError


def raise_from_supabase(exc: Exception, *, fallback: str) -> None:
    if isinstance(exc, APIError):
        message = exc.message or fallback
        code = status.HTTP_400_BAD_REQUEST

        if getattr(exc, "code", None) == "PGRST116":
            code = status.HTTP_404_NOT_FOUND

        raise HTTPException(status_code=code, detail=message) from exc

    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail=f"{fallback}: {type(exc).__name__}: {str(exc)}"
    ) from exc


def require_row(row: dict | None, entity: str) -> dict:
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{entity} not found"
        )
    return row