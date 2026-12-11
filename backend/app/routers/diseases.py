from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..db import get_db
from ..knowledge.treatment_categories import CATEGORIES
from ..models import Disease, StudyDisease, Study, Article, PublicInterest
from ..translation.translator import get_translation

router = APIRouter(prefix="/api/diseases", tags=["diseases"])
ACTIVE = ("RECRUITING", "NOT_YET_RECRUITING")


@router.get("")
def list_diseases(db: Session = Depends(get_db)):
    """Bolesti grupisane po kategorijama, sa brojem aktivnih studija. Bez oznake učestalosti."""
    active = dict(db.query(StudyDisease.disease_id, func.count(StudyDisease.nct_id))
                  .join(Study, Study.nct_id == StudyDisease.nct_id)
                  .filter(Study.status.in_(ACTIVE)).group_by(StudyDisease.disease_id).all())
    groups = defaultdict(list)
    for d in db.query(Disease).order_by(Disease.name_me):
        if not d.category_me:      # stare bolesti bez kategorije (izbačene iz baze znanja)
            continue
        groups[d.category_me].append({"slug": d.slug, "name_me": d.name_me,
                                      "active_studies": active.get(d.id, 0),
                                      "has_subtypes": bool(d.subtypes)})
    return [{"category": c, "diseases": groups[c]} for c in sorted(groups)]


@router.get("/{slug}")
def disease_detail(slug: str, db: Session = Depends(get_db)):
    d = db.query(Disease).filter_by(slug=slug).one_or_none()
    if not d:
        raise HTTPException(404, "Bolest nije pronađena")
    active = (db.query(func.count(StudyDisease.nct_id)).join(Study, Study.nct_id == StudyDisease.nct_id)
              .filter(StudyDisease.disease_id == d.id, Study.status.in_(ACTIVE)).scalar() or 0)
    arts = db.query(Article).filter_by(disease_id=d.id).order_by(Article.pub_date.desc()).limit(5).all()
    pi = (db.query(PublicInterest).filter_by(disease_id=d.id)
          .order_by(PublicInterest.period_end.desc()).first())
    return {
        "slug": d.slug, "name_me": d.name_me, "category_me": d.category_me,
        "active_studies": active,
        "articles": db.query(func.count(Article.pmid)).filter_by(disease_id=d.id).scalar() or 0,
        "subtypes": [s["name_me"] for s in d.subtypes or []],
        "description_me": None,   # MedlinePlus nije urađen (opcioni izvor)
        "latest_articles": [{"pmid": a.pmid, "url": a.url, "date": a.pub_date,
                             "title": get_translation(db, a.title) or a.title,
                             "machine_translated": get_translation(db, a.title) is not None} for a in arts],
        "public_interest": ({"views_30d": pi.views_30d, "views_prev_30d": pi.views_prev_30d,
                             "period_end": pi.period_end} if pi else None),
        "categories": [{"slug": k, "name_me": v["name_me"]} for k, v in CATEGORIES.items()],
    }
