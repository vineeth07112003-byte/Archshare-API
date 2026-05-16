from __future__ import annotations

from app.clients.supabase_client import get_supabase
from app.helpers.pagination_helper import to_offset
from app.helpers.post_helper import post_flat


def _escape_pgrst(value: str) -> str:
    """Escape characters that break PostgREST or_() filter syntax (commas, parens, dots)."""
    return value.replace("\\", "\\\\").replace(",", "\\,").replace("(", "\\(").replace(")", "\\)")


def _apply_filters(query, q, location, year, category_id):
    if q:
        safe = _escape_pgrst(q)
        query = query.or_(f"title.ilike.%{safe}%,description.ilike.%{safe}%,location.ilike.%{safe}%")
    if location:
        query = query.ilike("location", f"%{location}%")
    if year:
        query = query.eq("year", year)
    if category_id:
        query = query.eq("category_id", category_id)
    return query

class SearchService:
    @staticmethod
    def search(q: str | None, category: str | None, location: str | None,
               year: int | None, page: int, page_size: int) -> dict:
        sb = get_supabase()
        offset = to_offset(page, page_size)

        search_q = (q or "").strip() or None
        search_loc = (location or "").strip() or None
        search_cat = (category or "").strip() or None

        category_id: int | None = None
        if search_cat:
            cat = sb.table("categories").select("id").or_(
                f"slug.eq.{search_cat},name.ilike.%{search_cat}%"
            ).execute().data
            if not cat:
                return {"items": [], "total": 0, "page": page, "page_size": page_size, "has_next": False}
            category_id = cat[0]["id"]

        # Count query (separate builder — do NOT reuse for data)
        count_q = sb.table("posts").select("id", count="exact")
        count_q = _apply_filters(count_q, search_q, search_loc, year, category_id)
        total = count_q.execute().count or 0

        # Data query (fresh builder)
        data_q = sb.table("posts").select("*")
        data_q = _apply_filters(data_q, search_q, search_loc, year, category_id)
        rows = (
            data_q
            .order("views_count", desc=True)
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
            .execute()
            .data
        )

        items = [post_flat(row, sb) for row in rows]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_next": (offset + len(items)) < total,
        }