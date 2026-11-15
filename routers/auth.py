from fastapi import APIRouter, Depends

from deps import CurrentUser, get_current_user
from schemas.auth import AuthResponse, LoginRequest, MeResponse, RefreshRequest, SignUpRequest
from schemas.common import MessageResponse
from services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=AuthResponse, summary="Create a Supabase user")
def signup(body: SignUpRequest):
    return auth_service.signup(body.email, body.password, body.full_name)


@router.post("/login", response_model=AuthResponse, summary="Sign in with email and password")
def login(body: LoginRequest):
    return auth_service.login(body.email, body.password)


@router.post("/refresh", response_model=AuthResponse, summary="Refresh a Supabase session")
def refresh(body: RefreshRequest):
    return auth_service.refresh(body.refresh_token)


@router.post("/logout", response_model=MessageResponse, summary="Sign out current session")
def logout(user: CurrentUser = Depends(get_current_user)):
    auth_service.logout(user["token"])
    return {"detail": "signed_out"}


@router.get("/me", response_model=MeResponse, summary="Current verified user")
def me(user: CurrentUser = Depends(get_current_user)):
    return auth_service.me(user.id, user["claims"])
