from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..knowledge import glossary
from ..models import Article, Disease
from ..translation.translator import get_translation

router = APIRouter(prefix="/api/articles", tags=["articles"])
TYPE_FILTERS = {"guideline": {"Practice Guideline", "Guideline"}, "meta-analysis": {"Meta-Analysis", "Systematic Review"},
                "rct": {"Randomized Controlled Trial"}, "case-report": {"Case Reports"}}


def article_kind(a: Article) -> str:
    t = set(a.publication_types or [])
    if a.is_preprint:
        return "preprint"
    for kind in ("case-report", "guideline", "meta-analysis", "rct"):
        if (kind == "case-report" and a.is_case_report) or (kind != "case-report" and t & TYPE_FILTERS[kind]):
            return kind
    return "other"


@router.get("")
def list_articles(disease: str | None = None, type: str | None = None, page: int = Query(1, ge=1),
                  page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    q = db.query(Article)
    if disease:
        d = db.query(Disease).filter_by(slug=disease).one_or_none()
        if not d:
            raise HTTPException(404, "Bolest nije pronađena")
        q = q.filter(Article.disease_id == d.id)
    rows = q.order_by(Article.pub_date.desc()).all()
    if type == "preprint":
        rows = [r for r in rows if r.is_preprint]
    elif type:
        rows = [r for r in rows if article_kind(r) == type]
    total = len(rows)
    items = []
    for a in rows[(page - 1) * page_size: page * page_size]:
        t = get_translation(db, a.title)
        items.append({"pmid": a.pmid, "title": {"text": t or a.title, "original": a.title, "machine_translated": t is not None},
                      "journal": a.journal, "date": a.pub_date or "nije navedeno", "authors": a.authors or [],
                      "type": glossary.ARTICLE_TYPE[article_kind(a)], "url": a.url, "doi": a.doi})
    return {"page": page, "page_size": page_size, "total": total, "items": items}
