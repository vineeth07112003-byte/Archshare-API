from fastapi import APIRouter, Query

from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search(
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    location: str | None = Query(default=None),
    year: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=100),
) -> dict:
    return SearchService.search(
        q=q, category=category, location=location,
        year=year, page=page, page_size=page_size,
    )
