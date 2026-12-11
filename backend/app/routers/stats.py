from collections import Counter
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Disease, StudyStat, TopTerm
from ..schemas import StatsOut

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/{slug}", response_model=StatsOut)
def stats(slug: str, db: Session = Depends(get_db)):
    d = db.query(Disease).filter(Disease.slug == slug).one_or_none()
    if not d:
        raise HTTPException(404, "Bolest nije pronađena")

    rows = db.query(StudyStat).filter(StudyStat.disease_id == d.id).all()

    by_year: Counter[int] = Counter()
    by_phase: Counter[str] = Counter()
    by_country: Counter[str] = Counter()
    for r in rows:
        if r.start_year:
            by_year[r.start_year] += 1
        phases = r.phases or []
        if not phases:
            by_phase["Nije navedeno"] += 1
        else:
            for p in phases:
                by_phase[p] += 1
        for c in (r.countries or []):
            by_country[c] += 1

    terms = db.query(TopTerm).filter(TopTerm.disease_id == d.id)\
        .order_by(TopTerm.count.desc()).limit(30).all()

    return StatsOut(
        by_year={y: by_year[y] for y in sorted(by_year)},
        by_phase=dict(by_phase),
        by_country=by_country.most_common(10),
        top_terms=[(t.term, t.count) for t in terms],
    )
