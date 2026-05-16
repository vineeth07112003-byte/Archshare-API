from __future__ import annotations

from app.clients.supabase_client import get_supabase
from app.schemas.notifications import ListNotificationsResponse, MarkReadResponse, Notification


def _hydrate(rows: list[dict], sb) -> list[Notification]:
    """Bulk-fetch actor and post info to flatten into each notification row."""
    if not rows:
        return []

    actor_ids = {r["actor_id"] for r in rows if r.get("actor_id")}
    post_ids = {r["post_id"] for r in rows if r.get("post_id")}

    actors: dict[int, dict] = {}
    if actor_ids:
        actor_rows = sb.table("users").select("id, username, profile_image_url").in_("id", list(actor_ids)).execute().data
        actors = {a["id"]: a for a in actor_rows}

    posts: dict[int, dict] = {}
    if post_ids:
        post_rows = sb.table("posts").select("id, slug, title").in_("id", list(post_ids)).execute().data
        posts = {p["id"]: p for p in post_rows}

    items: list[Notification] = []
    for r in rows:
        actor = actors.get(r.get("actor_id")) if r.get("actor_id") else None
        post = posts.get(r.get("post_id")) if r.get("post_id") else None
        items.append(Notification(
            id=r["id"],
            user_id=r["user_id"],
            actor_id=r.get("actor_id"),
            type=r["type"],
            post_id=r.get("post_id"),
            is_read=r.get("is_read", False),
            created_at=r["created_at"],
            actor_username=actor["username"] if actor else None,
            actor_profile_image_url=actor.get("profile_image_url") if actor else None,
            post_slug=post["slug"] if post else None,
            post_title=post["title"] if post else None,
        ))
    return items


class NotificationService:
    @staticmethod
    def list_for_user(user_id: int, page: int = 1, page_size: int = 20) -> ListNotificationsResponse:
        sb = get_supabase()
        offset = (page - 1) * page_size
        result = (
            sb.table("notifications")
            .select("*", count="exact")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
            .execute()
        )
        rows = result.data
        total = result.count or 0
        return ListNotificationsResponse(
            items=_hydrate(rows, sb),
            total=total,
            page=page,
            page_size=page_size,
            has_next=(offset + len(rows)) < total,
        )

    @staticmethod
    def mark_read(notification_id: int, user_id: int) -> MarkReadResponse:
        sb = get_supabase()
        sb.table("notifications").update({"is_read": True}).eq("id", notification_id).eq("user_id", user_id).execute()
        return MarkReadResponse()

    @staticmethod
    def mark_all_read(user_id: int) -> MarkReadResponse:
        sb = get_supabase()
        sb.table("notifications").update({"is_read": True}).eq("user_id", user_id).eq("is_read", False).execute()
        return MarkReadResponse(message="All notifications marked as read")
