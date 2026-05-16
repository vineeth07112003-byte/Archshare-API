from __future__ import annotations

from app.clients.supabase_client import get_supabase
from app.schemas.admin import (
    AdminDeletePostResponse,
    AdminPostsResponse,
    AdminReportsResponse,
    AdminStatsResponse,
    AdminUsersResponse,
    Category,
    CreateCategoryRequest,
    DeleteCategoryResponse,
    Report,
    SuspendUserResponse,
)
from app.schemas.posts import PostListItem
from app.schemas.users import UserPublic


class AdminService:
    @staticmethod
    def stats() -> AdminStatsResponse:
        from datetime import datetime, timedelta, timezone
        sb = get_supabase()
        total_views_rows = sb.table("posts").select("views_count").execute().data
        total_views = sum(r.get("views_count") or 0 for r in total_views_rows)
        cutoff = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
        return AdminStatsResponse(
            total_users=sb.table("users").select("id", count="exact").execute().count or 0,
            total_posts=sb.table("posts").select("id", count="exact").execute().count or 0,
            total_comments=sb.table("comments").select("id", count="exact").execute().count or 0,
            total_views=total_views,
            total_likes=sb.table("likes").select("id", count="exact").execute().count or 0,
            total_shares=sb.table("shares").select("id", count="exact").execute().count or 0,
            pending_reports=sb.table("reports").select("id", count="exact").eq("status", "pending").execute().count or 0,
            new_users_30d=sb.table("users").select("id", count="exact").gte("created_at", cutoff).execute().count or 0,
        )

    @staticmethod
    def users() -> AdminUsersResponse:
        sb = get_supabase()
        rows = sb.table("users").select(
            "id, username, full_name, bio, profile_image_url, role, status, created_at"
        ).execute().data
        return AdminUsersResponse(users=[UserPublic(**r) for r in rows])

    @staticmethod
    def suspend_user(user_id: int) -> SuspendUserResponse:
        sb = get_supabase()
        sb.table("users").update({"status": "suspended"}).eq("id", user_id).execute()
        return SuspendUserResponse()

    @staticmethod
    def posts() -> AdminPostsResponse:
        sb = get_supabase()
        rows = sb.table("posts").select(
            "id, user_id, title, slug, caption, category_id, location, year, cover_image_url, created_at"
        ).order("created_at", desc=True).execute().data
        return AdminPostsResponse(posts=[PostListItem(**r) for r in rows])

    @staticmethod
    def delete_post(post_id: int) -> AdminDeletePostResponse:
        sb = get_supabase()
        sb.table("post_images").delete().eq("post_id", post_id).execute()
        sb.table("posts").delete().eq("id", post_id).execute()
        return AdminDeletePostResponse()

    @staticmethod
    def reports() -> AdminReportsResponse:
        sb = get_supabase()
        rows = sb.table("reports").select("*").order("created_at", desc=True).execute().data
        return AdminReportsResponse(reports=[Report(**r) for r in rows])

    @staticmethod
    def categories() -> list[Category]:
        sb = get_supabase()
        rows = sb.table("categories").select("*").order("name").execute().data
        return [Category(**r) for r in rows]

    @staticmethod
    def create_category(data: CreateCategoryRequest) -> Category:
        sb = get_supabase()
        result = sb.table("categories").insert({
            "name": data.name,
            "slug": data.slug,
            "description": data.description,
        }).execute()
        return Category(**result.data[0])

    @staticmethod
    def delete_category(category_id: int) -> DeleteCategoryResponse:
        sb = get_supabase()
        sb.table("categories").delete().eq("id", category_id).execute()
        return DeleteCategoryResponse()
