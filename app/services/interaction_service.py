from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.helpers.notification_helper import create_notification
from app.schemas.interactions import LikeResponse, SaveResponse, ShareResponse, UnlikeResponse, UnsaveResponse


def _get_post_owner(sb, post_id: int) -> int | None:
    rows = sb.table("posts").select("user_id").eq("id", post_id).execute().data
    return rows[0]["user_id"] if rows else None


class InteractionService:
    @staticmethod
    def like(post_id: int, user_id: int) -> LikeResponse:
        sb = get_supabase()
        owner_id = _get_post_owner(sb, post_id)
        if owner_id is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        if owner_id == user_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot like your own post")

        # Only insert + notify if not already liked
        already = sb.table("likes").select("id").eq("post_id", post_id).eq("user_id", user_id).execute().data
        if not already:
            sb.table("likes").insert({"post_id": post_id, "user_id": user_id}).execute()
            create_notification(sb, recipient_id=owner_id, actor_id=user_id, type_="like", post_id=post_id)

        count = sb.table("likes").select("id", count="exact").eq("post_id", post_id).execute().count or 0
        return LikeResponse(likes_count=count)

    @staticmethod
    def unlike(post_id: int, user_id: int) -> UnlikeResponse:
        sb = get_supabase()
        sb.table("likes").delete().eq("post_id", post_id).eq("user_id", user_id).execute()
        count = sb.table("likes").select("id", count="exact").eq("post_id", post_id).execute().count or 0
        return UnlikeResponse(likes_count=count)

    @staticmethod
    def save(post_id: int, user_id: int) -> SaveResponse:
        sb = get_supabase()
        owner_id = _get_post_owner(sb, post_id)
        if owner_id is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        if owner_id == user_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot save your own post")
        sb.table("saves").upsert({"post_id": post_id, "user_id": user_id}, ignore_duplicates=True).execute()
        return SaveResponse()

    @staticmethod
    def unsave(post_id: int, user_id: int) -> UnsaveResponse:
        sb = get_supabase()
        sb.table("saves").delete().eq("post_id", post_id).eq("user_id", user_id).execute()
        return UnsaveResponse()

    @staticmethod
    def share(post_id: int, user_id: int, platform: str) -> ShareResponse:
        sb = get_supabase()
        sb.table("shares").insert({"post_id": post_id, "user_id": user_id, "platform": platform}).execute()
        post = sb.table("posts").select("shares_count").eq("id", post_id).execute().data
        current = (post[0]["shares_count"] or 0) if post else 0
        sb.table("posts").update({"shares_count": current + 1}).eq("id", post_id).execute()
        return ShareResponse(shares_count=current + 1)
