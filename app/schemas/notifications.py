from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.users import UserPublic


class Notification(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    actor_id: Optional[int] = None
    type: str
    post_id: Optional[int] = None
    is_read: bool = False
    created_at: datetime

    actor: Optional[UserPublic] = None


class ListNotificationsResponse(BaseModel):
    notifications: list[Notification]
    unread_count: int = Field(ge=0, default=0)


class MarkReadResponse(BaseModel):
    message: str = Field(default="Marked as read")

