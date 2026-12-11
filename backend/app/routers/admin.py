from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..db import get_db
from ..config import settings
from ..models import CollectionRun
from ..collector.run import collect_disease

router = APIRouter(prefix="/api", tags=["admin"])


@router.get("/status")
def status(db: Session = Depends(get_db)):
    """Posljednji završeni run po izvoru i vrijeme posljednjeg uspješnog prikupljanja (za podnožje)."""
    last_ok = (db.query(func.max(CollectionRun.finished_at))
               .filter(CollectionRun.status.in_(("success", "warning")), CollectionRun.source == "collector").scalar())
    rows = (db.query(CollectionRun.source, func.max(CollectionRun.finished_at))
            .filter(CollectionRun.finished_at.isnot(None), CollectionRun.status.in_(("success", "warning", "ok")))
            .group_by(CollectionRun.source).all())
    if last_ok is None and rows:   # prije prvog potpunog prolaza novim sakupljačem
        last_ok = max(r[1] for r in rows)
    return {"last_success": last_ok.isoformat() if last_ok else None,
            "sources": [{"source": s, "finished_at": f.isoformat()} for s, f in sorted(rows)]}


@router.post("/admin/collect", status_code=202)
def trigger_collect(background: BackgroundTasks, slug: str | None = None, x_admin_token: str = Header(default="")):
    """Ručni test; odmah vraća 202, posao radi u pozadini (u produkciji prikupljanje radi GitHub Actions)."""
    if x_admin_token != settings.ADMIN_TOKEN:
        raise HTTPException(401, "Nevažeći admin token")
    background.add_task(collect_disease, slug)
    return {"ok": True, "slug": slug or "sve"}
