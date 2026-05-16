from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthUser(BaseModel):
    id: int
    username: str
    full_name: str
    email: EmailStr
    bio: str | None = None
    profile_image_url: str | None = None
    role: str
    status: str
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = Field(default="bearer")
    user: AuthUser


RegisterResponse = AuthResponse


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


LoginResponse = AuthResponse


class LogoutResponse(BaseModel):
    message: str = Field(default="Logged out successfully")


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str = Field(default="Reset link sent")

