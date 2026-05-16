from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.helpers.notification_helper import create_notification
from app.helpers.pagination_helper import to_offset
from app.schemas.users import FollowResponse, UnfollowResponse, UpdateMeRequest, UserMe, UserPublic, UserProfileResponse

class UserService:
    @staticmethod
    def get_me(user_id: int) -> UserMe:
        sb = get_supabase()
        result = sb.table("users").select(
            "id, username, full_name, email, bio, profile_image_url, role, status, created_at"
        ).eq("id", user_id).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return UserMe(**result.data[0])

    @staticmethod
    def get_profile(username: str, viewer_id: int | None = None) -> UserProfileResponse:
        sb = get_supabase()
        result = sb.table("users").select(
            "id, username, full_name, bio, profile_image_url, role, status, created_at"
        ).eq("username", username).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        user = UserPublic(**result.data[0])
        uid = user.id
        followers = sb.table("follows").select("id", count="exact").eq("following_id", uid).execute().count or 0
        following = sb.table("follows").select("id", count="exact").eq("follower_id", uid).execute().count or 0
        posts = sb.table("posts").select("id", count="exact").eq("user_id", uid).execute().count or 0
        is_following = None
        if viewer_id and viewer_id != uid:
            is_following = bool(
                sb.table("follows").select("id").eq("follower_id", viewer_id).eq("following_id", uid).execute().data
            )
        return UserProfileResponse(
            user=user,
            followers_count=followers,
            following_count=following,
            posts_count=posts,
            is_following=is_following,
        )

    @staticmethod
    def update_me(current_user_id: int, payload: UpdateMeRequest) -> UserMe:
        sb = get_supabase()
        updates: dict = {}
        if payload.full_name is not None:
            updates["full_name"] = payload.full_name
        if payload.bio is not None:
            updates["bio"] = payload.bio
        if payload.profile_image_url is not None:
            updates["profile_image_url"] = str(payload.profile_image_url)
        if updates:
            sb.table("users").update(updates).eq("id", current_user_id).execute()
        result = sb.table("users").select(
            "id, username, full_name, email, bio, profile_image_url, role, status, created_at"
        ).eq("id", current_user_id).execute()
        return UserMe(**result.data[0])

    @staticmethod
    def _resolve_user_id(username: str) -> int:
        sb = get_supabase()
        result = sb.table("users").select("id").eq("username", username).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return result.data[0]["id"]

    @staticmethod
    def follow(follower_id: int, username: str) -> FollowResponse:
        following_id = UserService._resolve_user_id(username)
        if follower_id == following_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot follow yourself")
        sb = get_supabase()
        # Only notify on first follow (upsert with ignore_duplicates makes this hard to detect)
        existing = sb.table("follows").select("id").eq("follower_id", follower_id).eq("following_id", following_id).execute().data
        sb.table("follows").upsert(
            {"follower_id": follower_id, "following_id": following_id}, ignore_duplicates=True
        ).execute()
        if not existing:
            create_notification(sb, recipient_id=following_id, actor_id=follower_id, type_="follow", post_id=None)
        return FollowResponse(message="Following")

    @staticmethod
    def unfollow(follower_id: int, username: str) -> UnfollowResponse:
        following_id = UserService._resolve_user_id(username)
        sb = get_supabase()
        sb.table("follows").delete().eq("follower_id", follower_id).eq("following_id", following_id).execute()
        return UnfollowResponse(message="Unfollowed")

    @staticmethod
    def get_posts(username: str, page: int, page_size: int) -> dict:
        from app.services.post_service import PostService
        sb = get_supabase()
        user = sb.table("users").select("id").eq("username", username).execute()
        if not user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return PostService.get_by_user(user.data[0]["id"], page, page_size)