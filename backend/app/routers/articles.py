from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Article, Disease
from ..schemas import ArticleOut, ArticlesPage

router = APIRouter(prefix="/api/articles", tags=["articles"])


@router.get("", response_model=ArticlesPage)
def list_articles(
    disease: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(Article)
    if disease:
        d = db.query(Disease).filter(Disease.slug == disease).one_or_none()
        if not d:
            raise HTTPException(404, "Bolest nije pronađena")
        q = q.filter(Article.disease_id == d.id)
    q = q.order_by(Article.pub_date.desc())
    total = q.count()
    rows = q.offset((page - 1) * page_size).limit(page_size).all()
    return ArticlesPage(
        page=page, page_size=page_size, total=total,
        items=[ArticleOut.model_validate(r) for r in rows],
    )
