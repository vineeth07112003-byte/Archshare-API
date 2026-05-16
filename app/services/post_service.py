from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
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


def _get_stats(post_id: int) -> PostStats:
    sb = get_supabase()
    likes = sb.table("likes").select("id", count="exact").eq("post_id", post_id).execute().count or 0
    comments = sb.table("comments").select("id", count="exact").eq("post_id", post_id).execute().count or 0
    saves = sb.table("saves").select("id", count="exact").eq("post_id", post_id).execute().count or 0
    post = sb.table("posts").select("views_count, shares_count").eq("id", post_id).execute().data
    views = (post[0].get("views_count") or 0) if post else 0
    shares = (post[0].get("shares_count") or 0) if post else 0
    return PostStats(likes_count=likes, comments_count=comments, saves_count=saves, views_count=views, shares_count=shares)


def _get_images(post_id: int) -> list[PostImage]:
    sb = get_supabase()
    rows = sb.table("post_images").select("*").eq("post_id", post_id).order("display_order").execute().data
    return [PostImage(**r) for r in rows]


def _get_author(user_id: int) -> UserPublic | None:
    sb = get_supabase()
    result = sb.table("users").select(
        "id, username, full_name, bio, profile_image_url, role, status, created_at"
    ).eq("id", user_id).execute().data
    return UserPublic(**result[0]) if result else None


def _viewer_flags(post_id: int, viewer_id: int | None) -> tuple[bool | None, bool | None]:
    if viewer_id is None:
        return None, None
    sb = get_supabase()
    liked = bool(sb.table("likes").select("id").eq("post_id", post_id).eq("user_id", viewer_id).execute().data)
    saved = bool(sb.table("saves").select("id").eq("post_id", post_id).eq("user_id", viewer_id).execute().data)
    return liked, saved


def _build_post_detail(row: dict, viewer_id: int | None = None) -> PostDetail:
    pid = row["id"]
    stats = _get_stats(pid)
    images = _get_images(pid)
    author = _get_author(row["user_id"])
    is_liked, is_saved = _viewer_flags(pid, viewer_id)
    return PostDetail(
        id=row["id"],
        user_id=row["user_id"],
        title=row["title"],
        slug=row["slug"],
        caption=row.get("caption"),
        description=row.get("description"),
        category_id=row.get("category_id"),
        project_type=row.get("project_type"),
        location=row.get("location"),
        year=row.get("year"),
        area=row.get("area"),
        materials=row.get("materials"),
        cover_image_url=row.get("cover_image_url"),
        status=row.get("status"),
        created_at=row["created_at"],
        updated_at=row.get("updated_at"),
        author=author,
        images=images,
        stats=stats,
        is_liked=is_liked,
        is_saved=is_saved,
    )


class PostService:
    @staticmethod
    def create(user_id: int, payload: CreatePostRequest) -> CreatePostResponse:
        sb = get_supabase()
        base_slug = slugify(payload.title)
        exists = bool(sb.table("posts").select("id").eq("slug", base_slug).execute().data)
        slug = make_unique_slug(base_slug, exists)

        result = sb.table("posts").insert({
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
            "cover_image_url": str(payload.cover_image_url),
            "views_count": 0,
            "shares_count": 0,
            "status": "published",
        }).execute()
        row = result.data[0]
        post_id = row["id"]

        for idx, image_url in enumerate(payload.gallery_image_urls):
            sb.table("post_images").insert({
                "post_id": post_id,
                "image_url": str(image_url),
                "display_order": idx,
            }).execute()

        return CreatePostResponse(post_id=post_id, slug=row["slug"], title=row["title"], created_at=row["created_at"])

    @staticmethod
    def list_posts(page: int, limit: int) -> dict:
        sb = get_supabase()
        offset = to_offset(page, limit)
        total = sb.table("posts").select("id", count="exact").execute().count or 0
        rows = sb.table("posts").select("*").order("created_at", desc=True).limit(limit).offset(offset).execute().data

        items: list[PostListItem] = []
        for row in rows:
            pid = row["id"]
            likes = sb.table("likes").select("id", count="exact").eq("post_id", pid).execute().count or 0
            comments = sb.table("comments").select("id", count="exact").eq("post_id", pid).execute().count or 0
            saves = sb.table("saves").select("id", count="exact").eq("post_id", pid).execute().count or 0
            stats = PostStats(
                likes_count=likes, comments_count=comments, saves_count=saves,
                views_count=row.get("views_count") or 0, shares_count=row.get("shares_count") or 0,
            )
            items.append(PostListItem(
                id=row["id"], user_id=row["user_id"], title=row["title"], slug=row["slug"],
                caption=row.get("caption"), category_id=row.get("category_id"),
                location=row.get("location"), year=row.get("year"),
                cover_image_url=row.get("cover_image_url"), created_at=row["created_at"], stats=stats,
            ))
        return {"posts": items, "total": total, "page": page, "limit": limit}

    @staticmethod
    def get_by_slug(slug: str, viewer_id: int | None = None) -> PostDetail:
        sb = get_supabase()
        result = sb.table("posts").select("*").eq("slug", slug).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        row = result.data[0]
        pid = row["id"]
        sb.table("posts").update({"views_count": (row.get("views_count") or 0) + 1}).eq("id", pid).execute()
        updated = sb.table("posts").select("*").eq("id", pid).execute().data[0]
        return _build_post_detail(updated, viewer_id)

    @staticmethod
    def get_by_id(post_id: int, viewer_id: int | None = None) -> PostDetail:
        sb = get_supabase()
        result = sb.table("posts").select("*").eq("id", post_id).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        return _build_post_detail(result.data[0], viewer_id)

    @staticmethod
    def update(post_id: int, user_id: int, payload: UpdatePostRequest) -> UpdatePostResponse:
        sb = get_supabase()
        owner = sb.table("posts").select("user_id, title, slug").eq("id", post_id).execute()
        if not owner.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        if owner.data[0]["user_id"] != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")

        updates: dict = {}
        if payload.title is not None:
            base_slug = slugify(payload.title)
            exists = bool(sb.table("posts").select("id").eq("slug", base_slug).neq("id", post_id).execute().data)
            updates["title"] = payload.title
            updates["slug"] = make_unique_slug(base_slug, exists)
        for field in ("caption", "description", "project_type", "location", "year", "area", "materials", "status"):
            val = getattr(payload, field, None)
            if val is not None:
                updates[field] = val
        if payload.category_id is not None:
            updates["category_id"] = payload.category_id
        if payload.cover_image_url is not None:
            updates["cover_image_url"] = str(payload.cover_image_url)
        if updates:
            sb.table("posts").update(updates).eq("id", post_id).execute()

        if payload.gallery_image_urls is not None:
            sb.table("post_images").delete().eq("post_id", post_id).execute()
            for idx, url in enumerate(payload.gallery_image_urls):
                sb.table("post_images").insert({"post_id": post_id, "image_url": str(url), "display_order": idx}).execute()

        return UpdatePostResponse(post=PostService.get_by_id(post_id))

    @staticmethod
    def delete(post_id: int, user_id: int, role: str) -> DeletePostResponse:
        sb = get_supabase()
        owner = sb.table("posts").select("user_id").eq("id", post_id).execute()
        if not owner.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        if owner.data[0]["user_id"] != user_id and role != "admin":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")
        sb.table("post_images").delete().eq("post_id", post_id).execute()
        sb.table("posts").delete().eq("id", post_id).execute()
        return DeletePostResponse()
