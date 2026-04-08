from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.admin import (
    AdminDeletePostResponse,
    AdminPostsResponse,
    AdminReportsResponse,
    AdminStatsResponse,
    AdminUsersResponse,
    Report,
    SuspendUserResponse,
)
from app.schemas.posts import PostListItem
from app.schemas.users import UserPublic


class AdminService:
    @staticmethod
    def stats(db: Session) -> AdminStatsResponse:
        return AdminStatsResponse(
            total_users=db.execute(text("SELECT COUNT(1) FROM users")).scalar_one(),
            total_posts=db.execute(text("SELECT COUNT(1) FROM posts")).scalar_one(),
            total_comments=db.execute(text("SELECT COUNT(1) FROM comments")).scalar_one(),
            total_views=db.execute(text("SELECT ISNULL(SUM(views_count), 0) FROM posts")).scalar_one(),
            total_likes=db.execute(text("SELECT COUNT(1) FROM likes")).scalar_one(),
            total_shares=db.execute(text("SELECT COUNT(1) FROM shares")).scalar_one(),
            open_reports=db.execute(text("SELECT COUNT(1) FROM reports WHERE status='open'")).scalar_one(),
            active_users=db.execute(text("SELECT COUNT(1) FROM users WHERE status='active'")).scalar_one(),
        )

    @staticmethod
    def users(db: Session) -> AdminUsersResponse:
        rows = db.execute(
            text("SELECT id, username, full_name, bio, profile_image AS profile_image_url, role, status, created_at FROM users")
        ).fetchall()
        return AdminUsersResponse(users=[UserPublic(**dict(row._mapping)) for row in rows])

    @staticmethod
    def suspend_user(db: Session, user_id: int) -> SuspendUserResponse:
        db.execute(text("UPDATE users SET status='suspended' WHERE id=:id"), {"id": user_id})
        db.commit()
        return SuspendUserResponse()

    @staticmethod
    def posts(db: Session) -> AdminPostsResponse:
        rows = db.execute(
            text(
                """
                SELECT id, user_id, title, slug, caption, category_id, location, year, cover_image AS cover_image_url, created_at
                FROM posts ORDER BY created_at DESC
                """
            )
        ).fetchall()
        return AdminPostsResponse(posts=[PostListItem(**dict(row._mapping)) for row in rows])

    @staticmethod
    def delete_post(db: Session, post_id: int) -> AdminDeletePostResponse:
        db.execute(text("DELETE FROM post_images WHERE post_id=:id"), {"id": post_id})
        db.execute(text("DELETE FROM posts WHERE id=:id"), {"id": post_id})
        db.commit()
        return AdminDeletePostResponse()

    @staticmethod
    def reports(db: Session) -> AdminReportsResponse:
        rows = db.execute(
            text("SELECT id, reporter_id, post_id, reason, status, created_at FROM reports ORDER BY created_at DESC")
        ).fetchall()
        return AdminReportsResponse(reports=[Report(**dict(row._mapping)) for row in rows])

