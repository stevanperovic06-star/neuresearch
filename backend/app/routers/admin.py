from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from ..db import get_db
from ..config import settings
from ..models import CollectionRun
from ..schemas import RunStatus
from ..collector.run import collect_disease

router = APIRouter(prefix="/api", tags=["admin"])


@router.get("/status", response_model=list[RunStatus])
def status(db: Session = Depends(get_db)):
    """Posljednji završeni run po izvoru."""
    subq = (
        db.query(CollectionRun.source, func.max(CollectionRun.finished_at).label("mx"))
        .filter(CollectionRun.finished_at.isnot(None))
        .group_by(CollectionRun.source)
        .subquery()
    )
    rows = (
        db.query(CollectionRun)
        .join(subq, (CollectionRun.source == subq.c.source) & (CollectionRun.finished_at == subq.c.mx))
        .order_by(desc(CollectionRun.finished_at))
        .all()
    )
    return [
        RunStatus(
            source=r.source, finished_at=r.finished_at,
            status=r.status, records=r.records, error=r.error or "",
        )
        for r in rows
    ]


@router.post("/admin/collect", status_code=202)
def trigger_collect(
    background: BackgroundTasks,
    slug: str | None = None,
    x_admin_token: str = Header(default=""),
):
    if x_admin_token != settings.ADMIN_TOKEN:
        raise HTTPException(401, "Nevažeći admin token")
    background.add_task(collect_disease, slug)
    return {"ok": True, "slug": slug or "sve"}
