from functools import lru_cache
from typing import Any

import httpx
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientError

from config import get_settings

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(dict):
    @property
    def id(self) -> str:
        return str(self["id"])


@lru_cache
def _jwks_client() -> PyJWKClient:
    return PyJWKClient(get_settings().jwks_url)


def _decode_token(token: str, key: Any, algorithms: list[str]) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            key,
            algorithms=algorithms,
            audience="authenticated",
            options={"require": ["sub", "exp"]},
        )
    except InvalidTokenError:
        return jwt.decode(
            token,
            key,
            algorithms=algorithms,
            options={"require": ["sub", "exp"], "verify_aud": False},
        )


def _decode_with_secret(token: str) -> dict[str, Any]:
    settings = get_settings()
    if not settings.supabase_jwt_secret:
        raise InvalidTokenError("JWT secret is not configured")
    return _decode_token(token, settings.supabase_jwt_secret, ["HS256"])


def _decode_with_jwks(token: str) -> dict[str, Any]:
    signing_key = _jwks_client().get_signing_key_from_jwt(token)
    return _decode_token(token, signing_key.key, ["ES256", "RS256", "HS256"])


def decode_access_token(token: str) -> dict[str, Any]:
    errors: list[str] = []
    try:
        return _decode_with_secret(token)
    except Exception as exc:
        errors.append(f"secret: {exc}")
    try:
        return _decode_with_jwks(token)
    except (InvalidTokenError, PyJWKClientError, httpx.HTTPError, Exception) as exc:
        errors.append(f"jwks: {exc}")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> CurrentUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization Bearer token is required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is missing subject",
        )
    return CurrentUser(
        {
            "id": user_id,
            "email": payload.get("email"),
            "role": payload.get("role"),
            "token": credentials.credentials,
            "claims": payload,
        }
    )
