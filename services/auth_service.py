from typing import Any

import httpx

from fastapi import HTTPException, status
from supabase_auth.errors import AuthApiError

from config import get_settings
from database import get_anon_client
from services.crud import select_optional, upsert_owned
from services.errors import raise_from_supabase


def _auth_error(exc: AuthApiError) -> None:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=exc.message or "Authentication request failed",
    ) from exc


def signup(email: str, password: str, full_name: str | None = None) -> dict[str, Any]:
    client = get_anon_client()
    try:
        result = client.auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {"data": {"full_name": full_name} if full_name else {}},
            }
        )
    except AuthApiError as exc:
        _auth_error(exc)
    session = result.session
    user = result.user
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sign up did not return a user. Confirm email may be required.",
        )
    profile_payload = {"email": email}
    if full_name:
        profile_payload["full_name"] = full_name
        profile_payload["name"] = full_name
    try:
        upsert_owned("profiles", user.id, profile_payload)
    except HTTPException:
        pass
    return _session_payload(user, session)


def login(email: str, password: str) -> dict[str, Any]:
    client = get_anon_client()
    try:
        result = client.auth.sign_in_with_password({"email": email, "password": password})
    except AuthApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message or "Invalid email or password",
        ) from exc
    if result.user is None or result.session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Login failed")
    return _session_payload(result.user, result.session)


def refresh(refresh_token: str) -> dict[str, Any]:
    client = get_anon_client()
    try:
        result = client.auth.refresh_session(refresh_token)
    except AuthApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message or "Could not refresh session",
        ) from exc
    if result.user is None or result.session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh failed")
    return _session_payload(result.user, result.session)


def logout(access_token: str) -> dict[str, str]:
    settings = get_settings()
    try:
        response = httpx.post(
            f"{settings.supabase_url.rstrip('/')}/auth/v1/logout",
            headers={
                "apikey": settings.supabase_anon_key,
                "Authorization": f"Bearer {access_token}",
            },
            timeout=15.0,
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not sign out this session",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Supabase logout request failed",
        ) from exc
    return {"status": "signed_out"}


def me(user_id: str, claims: dict[str, Any]) -> dict[str, Any]:
    profile = None
    try:
        profile = select_optional("profiles", user_id)
    except Exception as exc:
        raise_from_supabase(exc, fallback="Failed to load profile")
    return {
        "id": user_id,
        "email": claims.get("email"),
        "role": claims.get("role"),
        "profile": profile,
    }


def _session_payload(user: Any, session: Any) -> dict[str, Any]:
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "created_at": str(user.created_at) if getattr(user, "created_at", None) else None,
        },
        "session": None
        if session is None
        else {
            "access_token": session.access_token,
            "refresh_token": session.refresh_token,
            "token_type": session.token_type,
            "expires_in": session.expires_in,
            "expires_at": session.expires_at,
        },
    }
