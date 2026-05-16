from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.helpers.pagination_helper import to_offset
from app.helpers.post_helper import post_flat as _post_flat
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
        gallery_images=[{"url": str(img.image_url), "description": img.description} for img in images],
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

        for idx, gallery_img in enumerate(payload.gallery_images):
            img_result = sb.table("post_images").insert({
                "post_id": post_id,
                "image_url": str(gallery_img.url),
                "description": gallery_img.description,
                "display_order": idx,
            }).execute()
            if not img_result.data:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Gallery image save failed — check that the 'post_images' table exists in Supabase. Error: {getattr(img_result, 'error', 'no data returned')}",
                )

        return CreatePostResponse(post_id=post_id, slug=row["slug"], title=row["title"], created_at=row["created_at"])

    @staticmethod
    def get_saved(user_id: int, page: int, page_size: int) -> dict:
        sb = get_supabase()
        offset = to_offset(page, page_size)
        total = sb.table("saves").select("id", count="exact").eq("user_id", user_id).execute().count or 0
        saves = (
            sb.table("saves").select("post_id")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
            .execute().data
        )
        post_ids = [s["post_id"] for s in saves]
        if not post_ids:
            return {"items": [], "total": total, "page": page, "page_size": page_size, "has_next": False}
        rows = sb.table("posts").select("*").in_("id", post_ids).execute().data
        id_order = {pid: i for i, pid in enumerate(post_ids)}
        rows.sort(key=lambda r: id_order.get(r["id"], 0))
        items = [_post_flat(row, sb) for row in rows]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_next": (offset + len(items)) < total,
        }

    @staticmethod
    def list_posts(page: int, page_size: int, tab: str = "latest", user_id: int | None = None) -> dict:
        sb = get_supabase()
        offset = to_offset(page, page_size)

        if tab == "following":
            if not user_id:
                return {"items": [], "total": 0, "page": page, "page_size": page_size, "has_next": False}
            following = sb.table("follows").select("following_id").eq("follower_id", user_id).execute().data
            following_ids = [f["following_id"] for f in following]
            if not following_ids:
                return {"items": [], "total": 0, "page": page, "page_size": page_size, "has_next": False}
            total = (
                sb.table("posts").select("id", count="exact")
                .in_("user_id", following_ids)
                .execute().count or 0
            )
            rows = (
                sb.table("posts").select("*")
                .in_("user_id", following_ids)
                .order("created_at", desc=True)
                .range(offset, offset + page_size - 1)
                .execute().data
            )
        else:
            order_col = "views_count" if tab == "trending" else "created_at"
            query = sb.table("posts").select("*")
            count_query = sb.table("posts").select("id", count="exact")
            if tab == "explore" and user_id:
                query = query.neq("user_id", user_id)
                count_query = count_query.neq("user_id", user_id)
            total = count_query.execute().count or 0
            rows = (
                query
                .order(order_col, desc=True)
                .range(offset, offset + page_size - 1)
                .execute().data
            )

        items = [_post_flat(row, sb) for row in rows]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_next": (offset + len(items)) < total,
        }

    @staticmethod
    def get_related(slug: str, limit: int = 8) -> list[dict]:
        sb = get_supabase()
        post = sb.table("posts").select("id, category_id").eq("slug", slug).execute()
        if not post.data:
            return []
        post_id = post.data[0]["id"]
        category_id = post.data[0].get("category_id")

        if category_id:
            rows = (
                sb.table("posts").select("*")
                .eq("category_id", category_id)
                .neq("id", post_id)
                .order("created_at", desc=True)
                .limit(limit)
                .execute().data
            )
        else:
            rows = (
                sb.table("posts").select("*")
                .neq("id", post_id)
                .order("created_at", desc=True)
                .limit(limit)
                .execute().data
            )
        return [_post_flat(row, sb) for row in rows]

    @staticmethod
    def get_by_user(user_id: int, page: int, page_size: int) -> dict:
        sb = get_supabase()
        offset = to_offset(page, page_size)
        total = sb.table("posts").select("id", count="exact").eq("user_id", user_id).execute().count or 0
        rows = (
            sb.table("posts").select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
            .execute().data
        )
        items = [_post_flat(row, sb) for row in rows]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_next": (offset + len(items)) < total,
        }

    @staticmethod
    def get_by_slug(slug: str, viewer_id: int | None = None) -> PostDetail:
        sb = get_supabase()
        result = sb.table("posts").select("*").eq("slug", slug).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        row = result.data[0]
        # Don't inflate view count for the post's own author
        if viewer_id != row["user_id"]:
            pid = row["id"]
            sb.table("posts").update({"views_count": (row.get("views_count") or 0) + 1}).eq("id", pid).execute()
            row = sb.table("posts").select("*").eq("id", pid).execute().data[0]
        return _build_post_detail(row, viewer_id)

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

        if payload.gallery_images is not None:
            sb.table("post_images").delete().eq("post_id", post_id).execute()
            for idx, gallery_img in enumerate(payload.gallery_images):
                sb.table("post_images").insert({
                    "post_id": post_id,
                    "image_url": str(gallery_img.url),
                    "description": gallery_img.description,
                    "display_order": idx,
                }).execute()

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