from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Notification(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    actor_id: Optional[int] = None
    type: str
    post_id: Optional[int] = None
    is_read: bool = False
    created_at: datetime

    # Flat denormalized fields the UI uses
    actor_username: Optional[str] = None
    actor_profile_image_url: Optional[str] = None
    post_slug: Optional[str] = None
    post_title: Optional[str] = None


class ListNotificationsResponse(BaseModel):
    items: list[Notification]
    total: int = Field(ge=0, default=0)
    page: int = Field(ge=1, default=1)
    page_size: int = Field(ge=1, default=20)
    has_next: bool = False


class MarkReadResponse(BaseModel):
    message: str = Field(default="Marked as read")
