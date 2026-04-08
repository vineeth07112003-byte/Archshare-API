from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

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
    def register(db: Session, payload: RegisterRequest) -> RegisterResponse:
        existing = db.execute(
            text("SELECT id FROM users WHERE email=:email OR username=:username"),
            {"email": payload.email, "username": payload.username},
        ).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")

        password_hash = hash_password(payload.password)
        row = db.execute(
            text(
                """
                INSERT INTO users (username, full_name, email, password_hash, role, status, created_at)
                OUTPUT INSERTED.id, INSERTED.username, INSERTED.email, INSERTED.created_at
                VALUES (:username, :full_name, :email, :password_hash, 'user', 'active', SYSUTCDATETIME())
                """
            ),
            {
                "username": payload.username,
                "full_name": payload.full_name,
                "email": payload.email,
                "password_hash": password_hash,
            },
        ).first()
        db.commit()
        return RegisterResponse(**dict(row._mapping))

    @staticmethod
    def login(db: Session, payload: LoginRequest) -> LoginResponse:
        row = db.execute(
            text("SELECT id, password_hash, role FROM users WHERE email=:email"),
            {"email": payload.email},
        ).first()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user = dict(row._mapping)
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
    def forgot_password(_db: Session, _payload: ForgotPasswordRequest) -> ForgotPasswordResponse:
        return ForgotPasswordResponse()

