from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..db import get_db
from ..models import Disease, StudyDisease, Study, Article
from ..schemas import DiseaseOut

router = APIRouter(prefix="/api/diseases", tags=["diseases"])


@router.get("", response_model=list[DiseaseOut])
def list_diseases(db: Session = Depends(get_db)):
    diseases = db.query(Disease).order_by(Disease.name_me).all()
    out = []
    for d in diseases:
        active = (
            db.query(func.count(StudyDisease.nct_id))
            .join(Study, Study.nct_id == StudyDisease.nct_id)
            .filter(
                StudyDisease.disease_id == d.id,
                Study.status.in_(["RECRUITING", "NOT_YET_RECRUITING"]),
            )
            .scalar() or 0
        )
        articles = (
            db.query(func.count(Article.pmid)).filter(Article.disease_id == d.id).scalar() or 0
        )
        out.append(DiseaseOut(
            slug=d.slug, name_me=d.name_me,
            active_studies=active, articles=articles,
        ))
    return out
