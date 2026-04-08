from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.helpers.pagination_helper import to_offset
from app.schemas.posts import PostListItem, PostStats
from app.schemas.search import SearchQuery, SearchResponse


class SearchService:
    @staticmethod
    def search(db: Session, query: SearchQuery) -> SearchResponse:
        offset = to_offset(query.page, query.limit)
        q = (query.q or "").strip() or None
        category = (query.category or "").strip() or None
        location = (query.location or "").strip() or None
        year = query.year

        base_where = """
            (:q IS NULL OR p.title LIKE '%' + :q + '%' OR p.description LIKE '%' + :q + '%')
            AND (:location IS NULL OR p.location = :location)
            AND (:year IS NULL OR p.year = :year)
            AND (
                :category IS NULL
                OR c.slug = :category
                OR c.name = :category
            )
        """

        count_sql = f"""
            SELECT COUNT(1) AS cnt
            FROM posts p
            LEFT JOIN categories c ON c.id = p.category_id
            WHERE {base_where}
        """
        total = db.execute(
            text(count_sql),
            {"q": q, "location": location, "year": year, "category": category},
        ).scalar_one()

        rows = db.execute(
            text(
                f"""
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
                    (SELECT COUNT(*) FROM comments cm WHERE cm.post_id = p.id) AS comments_count,
                    (SELECT COUNT(*) FROM saves s WHERE s.post_id = p.id) AS saves_count,
                    p.views_count,
                    ISNULL(p.shares_count, 0) AS shares_count
                FROM posts p
                LEFT JOIN categories c ON c.id = p.category_id
                WHERE {base_where}
                ORDER BY p.views_count DESC, p.created_at DESC
                OFFSET :offset ROWS FETCH NEXT :limit ROWS ONLY
                """
            ),
            {
                "q": q,
                "location": location,
                "year": year,
                "category": category,
                "offset": offset,
                "limit": query.limit,
            },
        ).fetchall()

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

        return SearchResponse(results=items, total=int(total), page=query.page, limit=query.limit)
