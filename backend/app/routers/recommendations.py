from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..expert.recommend import recommend
from ..models import Disease, SearchCount
from ..schemas import RecommendationIn

router = APIRouter(prefix="/api", tags=["expert"])
SEX = {"male": "MALE", "female": "FEMALE"}


def count_search(db: Session, disease_id: int) -> None:
    """Jedino što se bilježi: dnevni broj pretraga po bolesti. Bez starosti, pola, uloge, oblika i IP adrese."""
    day = date.today().isoformat()
    row = db.get(SearchCount, (disease_id, day))
    if row is None:
        db.add(SearchCount(disease_id=disease_id, day=day, count=1))
    else:
        row.count += 1
    db.commit()


@router.post("/recommendations")
def recommendations(body: RecommendationIn, db: Session = Depends(get_db)):
    disease = db.query(Disease).filter_by(slug=body.disease).one_or_none()
    if not disease:
        raise HTTPException(404, "Bolest nije pronađena")
    profile = body.model_dump()
    profile["sex"] = SEX.get(body.sex or "")
    result = recommend(db, profile)
    count_search(db, disease.id)
    return result


@router.get("/therapies")
def therapies(disease: str, db: Session = Depends(get_db)):
    """Nove odobrene terapije i terapije u kasnoj fazi, bez ličnih filtera."""
    if not db.query(Disease).filter_by(slug=disease).first():
        raise HTTPException(404, "Bolest nije pronađena")
    out = recommend(db, {"disease": disease, "role": "patient", "interests": ["new_approved", "investigational"]})
    return {"sections": out["sections"], "disclaimer": out["disclaimer"]}
