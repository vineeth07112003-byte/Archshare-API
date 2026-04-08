from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.clients.ssms_client import get_db
from app.schemas.search import SearchQuery, SearchResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
def search(
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    location: str | None = Query(default=None),
    year: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> SearchResponse:
    query = SearchQuery(q=q, category=category, location=location, year=year, page=page, limit=limit)
    return SearchService.search(db, query)
