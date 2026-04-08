from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.users import UserPublic


class CreateCommentRequest(BaseModel):
    content: str = Field(min_length=1, max_length=2000)


class Comment(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    user_id: int
    parent_id: Optional[int] = None
    content: str
    created_at: datetime
    author: Optional[UserPublic] = None
    replies: list["Comment"] = Field(default_factory=list)


class CreateCommentResponse(BaseModel):
    comment: Comment


class ReplyRequest(BaseModel):
    content: str = Field(min_length=1, max_length=2000)


class ReplyResponse(BaseModel):
    reply: Comment


class ListCommentsResponse(BaseModel):
    items: list[Comment]

