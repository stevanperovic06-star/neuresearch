from collections import Counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..knowledge import glossary
from ..knowledge.treatment_categories import CATEGORIES
from ..models import Disease, StudyStat, TopTerm, StudyDisease, StudyIntervention
from ..translation.translator import get_translation

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/{slug}")
def stats(slug: str, db: Session = Depends(get_db)):
    d = db.query(Disease).filter_by(slug=slug).one_or_none()
    if not d:
        raise HTTPException(404, "Bolest nije pronađena")
    by_year, by_phase, by_country = Counter(), Counter(), Counter()
    for r in db.query(StudyStat).filter_by(disease_id=d.id):
        if r.start_year:
            by_year[r.start_year] += 1
        for p in (r.phases or ["NA"]):
            by_phase[glossary.tr(glossary.PHASE, p)] += 1
        for c in r.countries or []:
            by_country[glossary.COUNTRY.get(c, c)] += 1
    # po kategoriji liječenja: broj različitih studija
    by_cat: Counter = Counter()
    pairs = (db.query(StudyIntervention.nct_id, StudyIntervention.category)
             .join(StudyDisease, StudyDisease.nct_id == StudyIntervention.nct_id)
             .filter(StudyDisease.disease_id == d.id, StudyIntervention.category != "").distinct())
    for _, cat in pairs:
        by_cat[CATEGORIES[cat]["name_me"]] += 1
    terms = db.query(TopTerm).filter_by(disease_id=d.id).order_by(TopTerm.count.desc()).limit(30).all()
    return {"by_year": {str(y): by_year[y] for y in sorted(by_year)}, "by_phase": dict(by_phase),
            "by_country": by_country.most_common(10), "by_category": dict(by_cat),
            "top_terms": [[get_translation(db, t.term) or t.term, t.count] for t in terms]}
