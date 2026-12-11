import time
from collections import defaultdict, deque
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func, cast, Integer
from sqlalchemy.orm import Session

from ..db import get_db
from ..knowledge.rules import rules_catalog
from ..models import Disease, PublicInterest, SearchCount, Feedback
from ..schemas import FeedbackIn

router = APIRouter(prefix="/api", tags=["public"])

MIN_SEARCHES = 30        # odjeljak „Najčešće pretraživano" tek od 30 pretraga u 30 dana
MIN_RATINGS = 5          # procenat korisnosti tek od 5 ocjena
RATE_LIMIT, RATE_WINDOW = 30, 3600
_hits: dict[str, deque] = defaultdict(deque)   # IP -> vremena zahtjeva; samo u memoriji, nikad u bazi


def _rate_limited(ip: str) -> bool:
    now, q = time.time(), _hits[ip]
    while q and q[0] < now - RATE_WINDOW:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False


@router.get("/rules")
def rules():
    return rules_catalog()


@router.get("/public-interest")
def public_interest(db: Session = Depends(get_db)):
    """Top 10 bolesti po pregledima članaka na Wikipediji, sa trendom (%) i istorijom za grafikon."""
    latest = db.query(func.max(PublicInterest.period_end)).scalar()
    if not latest:
        return {"items": [], "period_end": None}
    rows = db.query(PublicInterest, Disease).join(Disease, Disease.id == PublicInterest.disease_id) \
        .filter(PublicInterest.period_end == latest, Disease.category_me != "") \
        .order_by(PublicInterest.views_30d.desc()).limit(10).all()
    items = []
    for pi, d in rows:
        trend = round((pi.views_30d - pi.views_prev_30d) * 100 / pi.views_prev_30d, 1) if pi.views_prev_30d else None
        hist = [h.views_30d for h in db.query(PublicInterest).filter_by(disease_id=d.id)
                .order_by(PublicInterest.period_end).all()]
        items.append({"slug": d.slug, "name_me": d.name_me, "views_30d": pi.views_30d,
                      "views_prev_30d": pi.views_prev_30d, "trend_percent": trend,
                      "history": [pi.views_prev_30d] + hist if len(hist) < 2 else hist})
    return {"items": items, "period_end": latest}


@router.get("/search-trends")
def search_trends(db: Session = Depends(get_db)):
    """Prazno dok nema bar 30 pretraga u posljednjih 30 dana. Brojevi se nikad ne izmišljaju."""
    since = (date.today() - timedelta(days=30)).isoformat()
    rows = (db.query(Disease.slug, Disease.name_me, func.sum(SearchCount.count))
            .join(SearchCount, SearchCount.disease_id == Disease.id)
            .filter(SearchCount.day >= since).group_by(Disease.slug, Disease.name_me).all())
    if sum(r[2] for r in rows) < MIN_SEARCHES:
        return {"items": []}
    rows.sort(key=lambda r: -r[2])
    return {"items": [{"slug": s, "name_me": n, "searches": int(c)} for s, n, c in rows[:10]]}


@router.post("/feedback", status_code=201)
def feedback(body: FeedbackIn, request: Request, db: Session = Depends(get_db)):
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "?")).split(",")[0].strip()
    if _rate_limited(ip):
        raise HTTPException(429, "Previše ocjena u kratkom vremenu. Pokušajte kasnije.")
    db.add(Feedback(item_type=body.item_type, item_id=body.item_id, useful=body.useful))
    db.commit()
    return {"ok": True}


@router.get("/feedback")
def feedback_summary(item_type: str, ids: str, db: Session = Depends(get_db)):
    """Procenat korisnosti po stavci; samo za stavke sa bar 5 ocjena."""
    wanted = [i for i in ids.split(",") if i][:100]
    rows = (db.query(Feedback.item_id, func.count(Feedback.id), func.sum(cast(Feedback.useful, Integer)))
            .filter(Feedback.item_type == item_type, Feedback.item_id.in_(wanted)).group_by(Feedback.item_id).all())
    return {i: {"ratings": n, "useful_percent": round(int(u or 0) * 100 / n)} for i, n, u in rows if n >= MIN_RATINGS}
