from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: Optional[str] = None
    bio: Optional[str] = None
    profile_image_url: Optional[HttpUrl] = None
    role: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[datetime] = None


class UserMe(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: Optional[str] = None
    email: EmailStr
    bio: Optional[str] = None
    profile_image_url: Optional[HttpUrl] = None
    role: str
    status: str
    created_at: datetime


class UpdateMeRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, max_length=120)
    bio: Optional[str] = Field(default=None, max_length=500)
    profile_image_url: Optional[HttpUrl] = None
    social_links: Optional[dict[str, str]] = None


class UpdateMeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user: UserMe


class UserProfileResponse(BaseModel):
    user: UserPublic
    followers_count: int = 0
    following_count: int = 0
    posts_count: int = 0
    is_following: Optional[bool] = None


class FollowResponse(BaseModel):
    message: str = Field(examples=["Following"])


class UnfollowResponse(BaseModel):
    message: str = Field(examples=["Unfollowed"])

