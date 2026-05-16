from __future__ import annotations

from app.clients.supabase_client import get_supabase
from app.schemas.interactions import LikeResponse, SaveResponse, ShareResponse, UnlikeResponse, UnsaveResponse


class InteractionService:
    @staticmethod
    def like(post_id: int, user_id: int) -> LikeResponse:
        sb = get_supabase()
        sb.table("likes").upsert({"post_id": post_id, "user_id": user_id}, ignore_duplicates=True).execute()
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
