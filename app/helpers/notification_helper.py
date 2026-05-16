from __future__ import annotations


def create_notification(sb, recipient_id: int, actor_id: int, type_: str, post_id: int | None = None) -> None:
    """Insert a notification row. No-op if recipient == actor (don't notify yourself)."""
    if recipient_id == actor_id:
        return
    try:
        sb.table("notifications").insert({
            "user_id": recipient_id,
            "actor_id": actor_id,
            "type": type_,
            "post_id": post_id,
            "is_read": False,
        }).execute()
    except Exception:
        # Notifications are best-effort — never break the parent action if insert fails.
        pass
