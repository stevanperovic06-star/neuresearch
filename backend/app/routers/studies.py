from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..knowledge import glossary
from ..knowledge.diseases import REGION_COUNTRIES
from ..knowledge.treatment_categories import CATEGORIES, PROCEDURE_NOTE_ME
from ..models import Study, StudyDisease, Disease, StudyLocation, StudyIntervention
from ..translation.translator import get_translation

router = APIRouter(prefix="/api/studies", tags=["studies"])
ACTIVE = ("RECRUITING", "NOT_YET_RECRUITING")


def _tr(db: Session, text: str) -> dict:
    t = get_translation(db, text) if text else None
    return {"text": t or text or "", "original": text or "", "machine_translated": t is not None}


def _brief(db: Session, s: Study) -> dict:
    return {"nct_id": s.nct_id, "title": _tr(db, s.title), "status": glossary.tr(glossary.STATUS, s.status),
            "phases": [glossary.tr(glossary.PHASE, p) for p in s.phases or []] or ["nije navedeno"],
            "sponsor": s.sponsor or "nije navedeno", "start_date": s.start_date or "nije navedeno", "url": s.url}


@router.get("")
def list_studies(disease: str | None = None, country: str | None = None, region: bool = False,
                 phase: str | None = None, status: str | None = None, category: str | None = None,
                 page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                 db: Session = Depends(get_db)):
    q = db.query(Study).filter(Study.study_type != "EXPANDED_ACCESS")
    if disease:
        d = db.query(Disease).filter_by(slug=disease).one_or_none()
        if not d:
            raise HTTPException(404, "Bolest nije pronađena")
        q = q.filter(Study.nct_id.in_(db.query(StudyDisease.nct_id).filter_by(disease_id=d.id)))
    q = q.filter(Study.status == status) if status else q.filter(Study.status.in_(ACTIVE))
    if country or region:
        names = [country] if country else list(REGION_COUNTRIES)
        q = q.filter(Study.nct_id.in_(db.query(StudyLocation.nct_id).filter(StudyLocation.country.in_(names))))
    if category:
        q = q.filter(Study.nct_id.in_(db.query(StudyIntervention.nct_id).filter_by(category=category)))
    rows = q.order_by(Study.updated_at.desc()).all()
    if phase:   # faze su JSON lista, pa se filtriraju u memoriji prije paginacije
        rows = [r for r in rows if phase in (r.phases or [])]
    total = len(rows)
    page_rows = rows[(page - 1) * page_size: page * page_size]
    return {"page": page, "page_size": page_size, "total": total, "items": [_brief(db, r) for r in page_rows]}


@router.get("/{nct_id}")
def study_detail(nct_id: str, db: Session = Depends(get_db)):
    s = db.get(Study, nct_id)
    if not s:
        raise HTTPException(404, "Studija nije pronađena")
    out = _brief(db, s)
    ints = db.query(StudyIntervention).filter_by(nct_id=nct_id).all()
    cats = sorted({i.category for i in ints if i.category})
    out.update({
        "summary": _tr(db, s.summary), "eligibility": s.eligibility or "nije navedeno",
        "min_age": s.min_age or "nije navedeno", "max_age": s.max_age or "nije navedeno",
        "sex": glossary.tr(glossary.SEX, s.sex),
        "available_before_approval": s.study_type == "EXPANDED_ACCESS" and s.status == "AVAILABLE",
        "treatments": [{"name": i.name, "type": glossary.tr(glossary.INTERVENTION_TYPE, i.type),
                        "category": CATEGORIES[i.category]["name_me"] if i.category else None} for i in ints],
        "procedure_note": PROCEDURE_NOTE_ME if "procedures" in cats else None,
        "locations": [{"facility": l.facility, "city": l.city, "country": glossary.COUNTRY.get(l.country, l.country),
                       "lat": l.lat, "lon": l.lon} for l in s.locations],
    })
    return out
