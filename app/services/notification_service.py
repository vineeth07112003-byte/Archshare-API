from __future__ import annotations

from app.clients.supabase_client import get_supabase
from app.schemas.notifications import ListNotificationsResponse, MarkReadResponse, Notification


class NotificationService:
    @staticmethod
    def list_for_user(user_id: int) -> ListNotificationsResponse:
        sb = get_supabase()
        result = sb.table("notifications").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        rows = result.data
        unread = sum(1 for r in rows if not r.get("is_read"))
        return ListNotificationsResponse(
            notifications=[Notification(**r) for r in rows],
            unread_count=unread,
        )

    @staticmethod
    def mark_read(notification_id: int, user_id: int) -> MarkReadResponse:
        sb = get_supabase()
        sb.table("notifications").update({"is_read": True}).eq("id", notification_id).eq("user_id", user_id).execute()
        return MarkReadResponse()
