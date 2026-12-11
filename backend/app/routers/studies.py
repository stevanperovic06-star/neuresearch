from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..db import get_db
from ..models import Study, StudyDisease, Disease, StudyLocation
from ..schemas import StudyOut, StudyDetailOut, StudiesPage, StudyLocationOut
from ..knowledge.diseases import REGION_COUNTRIES

router = APIRouter(prefix="/api/studies", tags=["studies"])


@router.get("", response_model=StudiesPage)
def list_studies(
    disease: str | None = None,
    country: str | None = None,
    region: bool = False,
    phase: str | None = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(Study).distinct()
    if disease:
        d = db.query(Disease).filter(Disease.slug == disease).one_or_none()
        if not d:
            raise HTTPException(404, "Bolest nije pronađena")
        q = q.join(StudyDisease, StudyDisease.nct_id == Study.nct_id).filter(
            StudyDisease.disease_id == d.id
        )
    if status:
        q = q.filter(Study.status == status)
    else:
        q = q.filter(Study.status.in_(["RECRUITING", "NOT_YET_RECRUITING"]))
    if country or region:
        q = q.join(StudyLocation, StudyLocation.nct_id == Study.nct_id)
        if region:
            q = q.filter(StudyLocation.country.in_(list(REGION_COUNTRIES)))
        if country:
            q = q.filter(StudyLocation.country == country)
    items_q = q.order_by(Study.updated_at.desc())
    total = items_q.count()
    rows = items_q.offset((page - 1) * page_size).limit(page_size).all()

    if phase:
        rows = [r for r in rows if phase in (r.phases or [])]

    return StudiesPage(
        page=page, page_size=page_size, total=total,
        items=[StudyOut.model_validate(r) for r in rows],
    )


@router.get("/{nct_id}", response_model=StudyDetailOut)
def study_detail(nct_id: str, db: Session = Depends(get_db)):
    s = db.get(Study, nct_id)
    if not s:
        raise HTTPException(404, "Studija nije pronađena")
    data = StudyDetailOut.model_validate(s)
    data.locations = [StudyLocationOut.model_validate(l) for l in s.locations]
    return data
