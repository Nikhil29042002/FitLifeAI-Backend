from typing import Any

from pydantic import BaseModel, EmailStr, Field

from schemas.common import FlexibleModel


class SignUpRequest(FlexibleModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str | None = None


class LoginRequest(FlexibleModel):
    email: EmailStr
    password: str


class RefreshRequest(FlexibleModel):
    refresh_token: str


class UserOut(BaseModel):
    id: str
    email: str | None = None
    created_at: str | None = None


class SessionOut(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str | None = None
    expires_in: int | None = None
    expires_at: int | None = None


class AuthResponse(BaseModel):
    user: UserOut
    session: SessionOut | None = None


class MeResponse(BaseModel):
    id: str
    email: str | None = None
    role: str | None = None
    profile: dict[str, Any] | None = None
