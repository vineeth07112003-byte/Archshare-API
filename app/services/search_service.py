from __future__ import annotations

from app.clients.supabase_client import get_supabase
from app.helpers.pagination_helper import to_offset
from app.schemas.posts import PostListItem, PostStats
from app.schemas.search import SearchQuery, SearchResponse


class SearchService:
    @staticmethod
    def search(query: SearchQuery) -> SearchResponse:
        sb = get_supabase()
        offset = to_offset(query.page, query.limit)
        q = (query.q or "").strip() or None
        category = (query.category or "").strip() or None
        location = (query.location or "").strip() or None
        year = query.year

        # Resolve category_id if category slug/name provided
        category_id: int | None = None
        if category:
            cat = sb.table("categories").select("id").or_(
                f"slug.eq.{category},name.eq.{category}"
            ).execute().data
            if cat:
                category_id = cat[0]["id"]
            else:
                return SearchResponse(results=[], total=0, page=query.page, limit=query.limit)

        # Build filtered query
        base = sb.table("posts").select("*")
        if q:
            base = base.or_(f"title.ilike.%{q}%,description.ilike.%{q}%")
        if location:
            base = base.eq("location", location)
        if year:
            base = base.eq("year", year)
        if category_id:
            base = base.eq("category_id", category_id)

        total_result = base.select("id", count="exact").execute()
        total = total_result.count or 0

        rows = base.order("views_count", desc=True).order("created_at", desc=True).limit(query.limit).offset(offset).execute().data

        items: list[PostListItem] = []
        for row in rows:
            pid = row["id"]
            likes = sb.table("likes").select("id", count="exact").eq("post_id", pid).execute().count or 0
            comments = sb.table("comments").select("id", count="exact").eq("post_id", pid).execute().count or 0
            saves = sb.table("saves").select("id", count="exact").eq("post_id", pid).execute().count or 0
            stats = PostStats(
                likes_count=likes,
                comments_count=comments,
                saves_count=saves,
                views_count=row.get("views_count") or 0,
                shares_count=row.get("shares_count") or 0,
            )
            items.append(PostListItem(
                id=row["id"],
                user_id=row["user_id"],
                title=row["title"],
                slug=row["slug"],
                caption=row.get("caption"),
                category_id=row.get("category_id"),
                location=row.get("location"),
                year=row.get("year"),
                cover_image_url=row.get("cover_image_url"),
                created_at=row["created_at"],
                stats=stats,
            ))

        return SearchResponse(results=items, total=total, page=query.page, limit=query.limit)
