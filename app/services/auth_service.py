from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.helpers.auth_helpers import create_access_token, hash_password, verify_password
from app.schemas.auth import (
    AuthResponse,
    AuthUser,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LogoutResponse,
    RegisterRequest,
)

_USER_FIELDS = "id, username, full_name, email, bio, profile_image_url, role, status, created_at"


class AuthService:
    @staticmethod
    def register(payload: RegisterRequest) -> AuthResponse:
        sb = get_supabase()
        email = payload.email.lower().strip()
        username = payload.username.strip()

        # Check duplicates with separate, parameter-safe queries (avoids PostgREST or_() interpolation bugs)
        if sb.table("users").select("id").eq("email", email).execute().data:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
        if sb.table("users").select("id").eq("username", username).execute().data:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

        result = sb.table("users").insert({
            "username": username,
            "full_name": payload.full_name,
            "email": email,
            "password_hash": hash_password(payload.password),
            "role": "user",
            "status": "active",
        }).execute()
        row = result.data[0]
        token = create_access_token({"user_id": row["id"], "role": row["role"]})
        return AuthResponse(access_token=token, token_type="bearer", user=AuthUser(**row))

    @staticmethod
    def login(email: str, password: str) -> AuthResponse:
        sb = get_supabase()
        normalized = email.lower().strip()
        result = sb.table("users").select(f"password_hash, {_USER_FIELDS}").eq("email", normalized).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        row = result.data[0]
        if not verify_password(password, row["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        token = create_access_token({"user_id": row["id"], "role": row["role"]})
        user_data = {k: v for k, v in row.items() if k != "password_hash"}
        return AuthResponse(access_token=token, token_type="bearer", user=AuthUser(**user_data))

    @staticmethod
    def logout() -> LogoutResponse:
        return LogoutResponse()

    @staticmethod
    def forgot_password(_payload: ForgotPasswordRequest) -> ForgotPasswordResponse:
        return ForgotPasswordResponse()
