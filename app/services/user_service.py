from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.users import FollowResponse, UnfollowResponse, UpdateMeRequest, UserMe, UserPublic


class UserService:
    @staticmethod
    def get_by_username(db: Session, username: str) -> UserPublic:
        row = db.execute(
            text(
                """
                SELECT id, username, full_name, bio, profile_image AS profile_image_url, role, status, created_at
                FROM users
                WHERE username = :username
                """
            ),
            {"username": username},
        ).first()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return UserPublic(**dict(row._mapping))

    @staticmethod
    def update_me(db: Session, current_user_id: int, payload: UpdateMeRequest) -> UserMe:
        db.execute(
            text(
                """
                UPDATE users
                SET
                    full_name = COALESCE(:full_name, full_name),
                    bio = COALESCE(:bio, bio),
                    profile_image = COALESCE(:profile_image_url, profile_image)
                WHERE id = :id
                """
            ),
            {
                "id": current_user_id,
                "full_name": payload.full_name,
                "bio": payload.bio,
                "profile_image_url": str(payload.profile_image_url) if payload.profile_image_url else None,
            },
        )
        row = db.execute(
            text(
                """
                SELECT id, username, full_name, email, bio, profile_image AS profile_image_url, role, status, created_at
                FROM users
                WHERE id = :id
                """
            ),
            {"id": current_user_id},
        ).first()
        db.commit()
        return UserMe(**dict(row._mapping))

    @staticmethod
    def follow(db: Session, follower_id: int, following_id: int) -> FollowResponse:
        if follower_id == following_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot follow yourself")
        db.execute(
            text(
                """
                IF NOT EXISTS (
                    SELECT 1 FROM follows WHERE follower_id=:follower_id AND following_id=:following_id
                )
                INSERT INTO follows (follower_id, following_id, created_at)
                VALUES (:follower_id, :following_id, SYSUTCDATETIME())
                """
            ),
            {"follower_id": follower_id, "following_id": following_id},
        )
        db.commit()
        return FollowResponse(message="Following")

    @staticmethod
    def unfollow(db: Session, follower_id: int, following_id: int) -> UnfollowResponse:
        db.execute(
            text("DELETE FROM follows WHERE follower_id=:follower_id AND following_id=:following_id"),
            {"follower_id": follower_id, "following_id": following_id},
        )
        db.commit()
        return UnfollowResponse(message="Unfollowed")

