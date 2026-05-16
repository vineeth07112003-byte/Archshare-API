from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CreateCommentRequest(BaseModel):
    post_id: int
    content: str = Field(min_length=1, max_length=2000)
    parent_id: Optional[int] = None


class Comment(BaseModel):
    id: int
    post_id: int
    user_id: int
    parent_id: Optional[int] = None
    content: str
    created_at: datetime
    username: str = ""
    profile_image_url: Optional[str] = None
    replies: list["Comment"] = Field(default_factory=list)
