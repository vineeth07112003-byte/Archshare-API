from __future__ import annotations

from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.helpers.pagination_helper import to_offset
from app.helpers.slug_helper import make_unique_slug, slugify
from app.schemas.posts import (
    CreatePostRequest,
    CreatePostResponse,
    DeletePostResponse,
    PostDetail,
    PostImage,
    PostListItem,
    PostStats,
    UpdatePostRequest,
    UpdatePostResponse,
)
from app.schemas.users import UserPublic


def _load_post_images(db: Session, post_id: int) -> list[PostImage]:
    rows = db.execute(
        text(
            """
            SELECT id, image_path AS image_url, display_order, created_at
            FROM post_images
            WHERE post_id = :post_id
            ORDER BY display_order ASC
            """
        ),
        {"post_id": post_id},
    ).fetchall()
    return [PostImage(**dict(r._mapping)) for r in rows]


def _load_author(db: Session, user_id: int) -> UserPublic | None:
    row = db.execute(
        text(
            """
            SELECT id, username, full_name, bio, profile_image AS profile_image_url, role, status, created_at
            FROM users
            WHERE id = :id
            """
        ),
        {"id": user_id},
    ).first()
    return UserPublic(**dict(row._mapping)) if row else None


def _load_post_stats(db: Session, post_id: int, views_count: int, shares_count: int | None) -> PostStats:
    likes = db.execute(text("SELECT COUNT(1) FROM likes WHERE post_id = :pid"), {"pid": post_id}).scalar_one()
    comments = db.execute(text("SELECT COUNT(1) FROM comments WHERE post_id = :pid"), {"pid": post_id}).scalar_one()
    saves = db.execute(text("SELECT COUNT(1) FROM saves WHERE post_id = :pid"), {"pid": post_id}).scalar_one()
    return PostStats(
        likes_count=int(likes),
        comments_count=int(comments),
        saves_count=int(saves),
        views_count=int(views_count),
        shares_count=int(shares_count or 0),
    )


def _viewer_flags(db: Session, post_id: int, viewer_id: int | None) -> tuple[bool | None, bool | None]:
    if viewer_id is None:
        return None, None
    liked = (
        db.execute(
            text("SELECT 1 FROM likes WHERE post_id = :pid AND user_id = :uid"),
            {"pid": post_id, "uid": viewer_id},
        ).first()
        is not None
    )
    saved = (
        db.execute(
            text("SELECT 1 FROM saves WHERE post_id = :pid AND user_id = :uid"),
            {"pid": post_id, "uid": viewer_id},
        ).first()
        is not None
    )
    return liked, saved


def _row_to_post_detail(
    db: Session,
    row: Any,
    viewer_id: int | None = None,
) -> PostDetail:
    m = dict(row._mapping)
    pid = m["id"]
    uid = m["user_id"]
    stats = _load_post_stats(db, pid, m["views_count"], m.get("shares_count"))
    images = _load_post_images(db, pid)
    author = _load_author(db, uid)
    is_liked, is_saved = _viewer_flags(db, pid, viewer_id)
    return PostDetail(
        id=m["id"],
        user_id=m["user_id"],
        title=m["title"],
        slug=m["slug"],
        caption=m.get("caption"),
        description=m.get("description"),
        category_id=m.get("category_id"),
        project_type=m.get("project_type"),
        location=m.get("location"),
        year=m.get("year"),
        area=m.get("area"),
        materials=m.get("materials"),
        cover_image_url=m.get("cover_image_url"),
        status=m.get("status"),
        created_at=m["created_at"],
        updated_at=m.get("updated_at"),
        author=author,
        images=images,
        stats=stats,
        is_liked=is_liked,
        is_saved=is_saved,
    )


class PostService:
    @staticmethod
    def create(db: Session, user_id: int, payload: CreatePostRequest) -> CreatePostResponse:
        base_slug = slugify(payload.title)
        exists = db.execute(text("SELECT 1 FROM posts WHERE slug=:slug"), {"slug": base_slug}).first() is not None
        slug = make_unique_slug(base_slug, exists)

        row = db.execute(
            text(
                """
                INSERT INTO posts (
                    user_id, title, slug, caption, description, category_id, project_type, location, year, area,
                    materials, cover_image, views_count, shares_count, status, created_at, updated_at
                )
                OUTPUT INSERTED.id AS post_id, INSERTED.slug, INSERTED.title, INSERTED.created_at
                VALUES (
                    :user_id, :title, :slug, :caption, :description, :category_id, :project_type, :location, :year, :area,
                    :materials, :cover_image, 0, 0, 'published', SYSUTCDATETIME(), SYSUTCDATETIME()
                )
                """
            ),
            {
                "user_id": user_id,
                "title": payload.title,
                "slug": slug,
                "caption": payload.caption,
                "description": payload.description,
                "category_id": payload.category_id,
                "project_type": payload.project_type,
                "location": payload.location,
                "year": payload.year,
                "area": payload.area,
                "materials": payload.materials,
                "cover_image": str(payload.cover_image_url),
            },
        ).first()
        post_id = row._mapping["post_id"]  # type: ignore[index]
        for idx, image_url in enumerate(payload.gallery_image_urls):
            db.execute(
                text(
                    """
                    INSERT INTO post_images (post_id, image_path, display_order, created_at)
                    VALUES (:post_id, :image_path, :display_order, SYSUTCDATETIME())
                    """
                ),
                {"post_id": post_id, "image_path": str(image_url), "display_order": idx},
            )
        db.commit()
        return CreatePostResponse(**dict(row._mapping))

    @staticmethod
    def list_posts(db: Session, page: int, limit: int) -> dict:
        offset = to_offset(page, limit)
        rows = db.execute(
            text(
                """
                SELECT
                    p.id,
                    p.user_id,
                    p.title,
                    p.slug,
                    p.caption,
                    p.category_id,
                    p.location,
                    p.year,
                    p.cover_image AS cover_image_url,
                    p.created_at,
                    (SELECT COUNT(*) FROM likes l WHERE l.post_id = p.id) AS likes_count,
                    (SELECT COUNT(*) FROM comments c WHERE c.post_id = p.id) AS comments_count,
                    (SELECT COUNT(*) FROM saves s WHERE s.post_id = p.id) AS saves_count,
                    p.views_count,
                    ISNULL(p.shares_count, 0) AS shares_count
                FROM posts p
                ORDER BY p.created_at DESC
                OFFSET :offset ROWS FETCH NEXT :limit ROWS ONLY
                """
            ),
            {"offset": offset, "limit": limit},
        ).fetchall()
        total = db.execute(text("SELECT COUNT(1) FROM posts")).scalar_one()
        items: list[PostListItem] = []
        for row in rows:
            m = dict(row._mapping)
            stats = PostStats(
                likes_count=int(m.pop("likes_count", 0)),
                comments_count=int(m.pop("comments_count", 0)),
                saves_count=int(m.pop("saves_count", 0)),
                views_count=int(m.pop("views_count", 0)),
                shares_count=int(m.pop("shares_count", 0)),
            )
            items.append(PostListItem(**m, stats=stats))
        return {"posts": items, "total": total, "page": page, "limit": limit}

    @staticmethod
    def get_by_slug(db: Session, slug: str, viewer_id: int | None = None) -> PostDetail:
        row = db.execute(
            text(
                """
                SELECT id, user_id, title, slug, caption, description, category_id, project_type, location, year, area,
                       materials, cover_image AS cover_image_url, status, views_count, shares_count, created_at, updated_at
                FROM posts
                WHERE slug = :slug
                """
            ),
            {"slug": slug},
        ).first()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

        pid = row._mapping["id"]
        db.execute(text("UPDATE posts SET views_count = views_count + 1 WHERE id = :id"), {"id": pid})
        db.commit()

        row2 = db.execute(
            text(
                """
                SELECT id, user_id, title, slug, caption, description, category_id, project_type, location, year, area,
                       materials, cover_image AS cover_image_url, status, views_count, shares_count, created_at, updated_at
                FROM posts
                WHERE id = :id
                """
            ),
            {"id": pid},
        ).first()
        return _row_to_post_detail(db, row2, viewer_id)

    @staticmethod
    def update(db: Session, post_id: int, user_id: int, payload: UpdatePostRequest) -> UpdatePostResponse:
        owner = db.execute(text("SELECT user_id, title, slug FROM posts WHERE id=:id"), {"id": post_id}).first()
        if not owner:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        if owner._mapping["user_id"] != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")

        new_slug: str | None = None
        if payload.title is not None:
            base_slug = slugify(payload.title)
            exists = (
                db.execute(
                    text("SELECT 1 FROM posts WHERE slug = :slug AND id <> :id"),
                    {"slug": base_slug, "id": post_id},
                ).first()
                is not None
            )
            new_slug = make_unique_slug(base_slug, exists)

        db.execute(
            text(
                """
                UPDATE posts
                SET
                    title = COALESCE(:title, title),
                    slug = COALESCE(:slug, slug),
                    caption = COALESCE(:caption, caption),
                    description = COALESCE(:description, description),
                    category_id = COALESCE(:category_id, category_id),
                    project_type = COALESCE(:project_type, project_type),
                    location = COALESCE(:location, location),
                    year = COALESCE(:year, year),
                    area = COALESCE(:area, area),
                    materials = COALESCE(:materials, materials),
                    cover_image = COALESCE(:cover_image, cover_image),
                    status = COALESCE(:status, status),
                    updated_at = SYSUTCDATETIME()
                WHERE id = :id
                """
            ),
            {
                "id": post_id,
                "title": payload.title,
                "slug": new_slug,
                "caption": payload.caption,
                "description": payload.description,
                "category_id": payload.category_id,
                "project_type": payload.project_type,
                "location": payload.location,
                "year": payload.year,
                "area": payload.area,
                "materials": payload.materials,
                "cover_image": str(payload.cover_image_url) if payload.cover_image_url else None,
                "status": payload.status,
            },
        )

        if payload.gallery_image_urls is not None:
            db.execute(text("DELETE FROM post_images WHERE post_id = :id"), {"id": post_id})
            for idx, url in enumerate(payload.gallery_image_urls):
                db.execute(
                    text(
                        """
                        INSERT INTO post_images (post_id, image_path, display_order, created_at)
                        VALUES (:post_id, :image_path, :display_order, SYSUTCDATETIME())
                        """
                    ),
                    {"post_id": post_id, "image_path": str(url), "display_order": idx},
                )

        db.commit()
        updated = PostService.get_by_id(db, post_id)
        return UpdatePostResponse(post=updated)

    @staticmethod
    def get_by_id(db: Session, post_id: int, viewer_id: int | None = None) -> PostDetail:
        row = db.execute(
            text(
                """
                SELECT id, user_id, title, slug, caption, description, category_id, project_type, location, year, area,
                       materials, cover_image AS cover_image_url, status, views_count, shares_count, created_at, updated_at
                FROM posts WHERE id=:id
                """
            ),
            {"id": post_id},
        ).first()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        return _row_to_post_detail(db, row, viewer_id)

    @staticmethod
    def delete(db: Session, post_id: int, user_id: int, role: str) -> DeletePostResponse:
        owner = db.execute(text("SELECT user_id FROM posts WHERE id=:id"), {"id": post_id}).first()
        if not owner:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        if owner._mapping["user_id"] != user_id and role != "admin":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")
        db.execute(text("DELETE FROM post_images WHERE post_id=:id"), {"id": post_id})
        db.execute(text("DELETE FROM posts WHERE id=:id"), {"id": post_id})
        db.commit()
        return DeletePostResponse()
