from __future__ import annotations

from pydantic import BaseModel, Field


class LikeResponse(BaseModel):
    message: str = Field(default="Liked")
    likes_count: int = Field(ge=0, default=0)


class UnlikeResponse(BaseModel):
    message: str = Field(default="Unliked")
    likes_count: int = Field(ge=0, default=0)


class SaveResponse(BaseModel):
    message: str = Field(default="Saved")


class UnsaveResponse(BaseModel):
    message: str = Field(default="Unsaved")


class ShareRequest(BaseModel):
    platform: str = Field(min_length=1, max_length=30, examples=["twitter"])


class ShareResponse(BaseModel):
    share_url: str | None = None
    shares_count: int = Field(ge=0, default=0)

