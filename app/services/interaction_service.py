from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.interactions import LikeResponse, SaveResponse, ShareResponse, UnlikeResponse, UnsaveResponse


class InteractionService:
    @staticmethod
    def like(db: Session, post_id: int, user_id: int) -> LikeResponse:
        db.execute(
            text(
                """
                IF NOT EXISTS (SELECT 1 FROM likes WHERE post_id=:post_id AND user_id=:user_id)
                INSERT INTO likes (post_id, user_id, created_at)
                VALUES (:post_id, :user_id, SYSUTCDATETIME())
                """
            ),
            {"post_id": post_id, "user_id": user_id},
        )
        likes_count = db.execute(text("SELECT COUNT(1) FROM likes WHERE post_id=:post_id"), {"post_id": post_id}).scalar_one()
        db.commit()
        return LikeResponse(likes_count=likes_count)

    @staticmethod
    def unlike(db: Session, post_id: int, user_id: int) -> UnlikeResponse:
        db.execute(text("DELETE FROM likes WHERE post_id=:post_id AND user_id=:user_id"), {"post_id": post_id, "user_id": user_id})
        likes_count = db.execute(text("SELECT COUNT(1) FROM likes WHERE post_id=:post_id"), {"post_id": post_id}).scalar_one()
        db.commit()
        return UnlikeResponse(likes_count=likes_count)

    @staticmethod
    def save(db: Session, post_id: int, user_id: int) -> SaveResponse:
        db.execute(
            text(
                """
                IF NOT EXISTS (SELECT 1 FROM saves WHERE post_id=:post_id AND user_id=:user_id)
                INSERT INTO saves (post_id, user_id, created_at)
                VALUES (:post_id, :user_id, SYSUTCDATETIME())
                """
            ),
            {"post_id": post_id, "user_id": user_id},
        )
        db.commit()
        return SaveResponse()

    @staticmethod
    def unsave(db: Session, post_id: int, user_id: int) -> UnsaveResponse:
        db.execute(text("DELETE FROM saves WHERE post_id=:post_id AND user_id=:user_id"), {"post_id": post_id, "user_id": user_id})
        db.commit()
        return UnsaveResponse()

    @staticmethod
    def share(db: Session, post_id: int, user_id: int, platform: str) -> ShareResponse:
        db.execute(
            text(
                """
                INSERT INTO shares (post_id, user_id, platform, created_at)
                VALUES (:post_id, :user_id, :platform, SYSUTCDATETIME())
                """
            ),
            {"post_id": post_id, "user_id": user_id, "platform": platform},
        )
        db.execute(text("UPDATE posts SET shares_count = ISNULL(shares_count, 0) + 1 WHERE id=:post_id"), {"post_id": post_id})
        count = db.execute(text("SELECT shares_count FROM posts WHERE id=:post_id"), {"post_id": post_id}).scalar_one()
        db.commit()
        return ShareResponse(shares_count=count)

