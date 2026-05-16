from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.helpers.auth_helpers import create_access_token, hash_password, verify_password
from app.schemas.auth import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    RegisterRequest,
    RegisterResponse,
)


class AuthService:
    @staticmethod
    def register(payload: RegisterRequest) -> RegisterResponse:
        sb = get_supabase()
        existing = sb.table("users").select("id").or_(
            f"email.eq.{payload.email},username.eq.{payload.username}"
        ).execute()
        if existing.data:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")

        result = sb.table("users").insert({
            "username": payload.username,
            "full_name": payload.full_name,
            "email": payload.email,
            "password_hash": hash_password(payload.password),
            "role": "user",
            "status": "active",
        }).execute()
        row = result.data[0]
        return RegisterResponse(
            user_id=row["id"],
            username=row["username"],
            email=row["email"],
            created_at=row["created_at"],
        )

    @staticmethod
    def login(payload: LoginRequest) -> LoginResponse:
        sb = get_supabase()
        result = sb.table("users").select("id, password_hash, role").eq("email", payload.email).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user = result.data[0]
        if not verify_password(payload.password, user["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        access_token = create_access_token({"user_id": user["id"], "role": user["role"]})
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=user["id"],
            role=user["role"],
        )

    @staticmethod
    def logout() -> LogoutResponse:
        return LogoutResponse()

    @staticmethod
    def forgot_password(_payload: ForgotPasswordRequest) -> ForgotPasswordResponse:
        return ForgotPasswordResponse()
