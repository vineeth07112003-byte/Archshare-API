from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.notifications import ListNotificationsResponse, MarkReadResponse, Notification


class NotificationService:
    @staticmethod
    def list_for_user(db: Session, user_id: int) -> ListNotificationsResponse:
        rows = db.execute(
            text(
                """
                SELECT id, user_id, actor_id, type, post_id, is_read, created_at
                FROM notifications
                WHERE user_id=:user_id
                ORDER BY created_at DESC
                """
            ),
            {"user_id": user_id},
        ).fetchall()
        unread = sum(1 for row in rows if not row._mapping["is_read"])
        return ListNotificationsResponse(
            notifications=[Notification(**dict(row._mapping)) for row in rows],
            unread_count=unread,
        )

    @staticmethod
    def mark_read(db: Session, notification_id: int, user_id: int) -> MarkReadResponse:
        db.execute(
            text("UPDATE notifications SET is_read=1 WHERE id=:id AND user_id=:user_id"),
            {"id": notification_id, "user_id": user_id},
        )
        db.commit()
        return MarkReadResponse()

