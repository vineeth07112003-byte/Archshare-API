from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.schemas.users import FollowResponse, UnfollowResponse, UpdateMeRequest, UserMe, UserPublic


class UserService:
    @staticmethod
    def get_by_username(username: str) -> UserPublic:
        sb = get_supabase()
        result = sb.table("users").select(
            "id, username, full_name, bio, profile_image_url, role, status, created_at"
        ).eq("username", username).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return UserPublic(**result.data[0])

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
    def follow(follower_id: int, following_id: int) -> FollowResponse:
        if follower_id == following_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot follow yourself")
        sb = get_supabase()
        sb.table("follows").upsert(
            {"follower_id": follower_id, "following_id": following_id}, ignore_duplicates=True
        ).execute()
        return FollowResponse(message="Following")

    @staticmethod
    def unfollow(follower_id: int, following_id: int) -> UnfollowResponse:
        sb = get_supabase()
        sb.table("follows").delete().eq("follower_id", follower_id).eq("following_id", following_id).execute()
        return UnfollowResponse(message="Unfollowed")
