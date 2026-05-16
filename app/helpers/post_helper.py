from __future__ import annotations


def post_flat(row: dict, sb) -> dict:
    """Flatten a posts row + its like/comment/save counts into a dict for list responses."""
    pid = row["id"]
    likes = sb.table("likes").select("id", count="exact").eq("post_id", pid).execute().count or 0
    comments = sb.table("comments").select("id", count="exact").eq("post_id", pid).execute().count or 0
    saves = sb.table("saves").select("id", count="exact").eq("post_id", pid).execute().count or 0
    return {
        "id": row["id"],
        "user_id": row["user_id"],
        "category_id": row.get("category_id"),
        "title": row["title"],
        "slug": row["slug"],
        "caption": row.get("caption"),
        "description": row.get("description"),
        "project_type": row.get("project_type"),
        "location": row.get("location"),
        "year": row.get("year"),
        "area": row.get("area"),
        "materials": row.get("materials"),
        "cover_image_url": row.get("cover_image_url"),
        "views_count": row.get("views_count") or 0,
        "shares_count": row.get("shares_count") or 0,
        "likes_count": likes,
        "saves_count": saves,
        "comments_count": comments,
        "status": row.get("status", "published"),
        "created_at": row["created_at"],
        "updated_at": row.get("updated_at"),
    }
