"""Glavni ulaz za prikupljanje. Pokretanje:
   python -m app.collector.run              # sve bolesti
   python -m app.collector.run parkinson    # samo jedna
"""
import sys
import logging
from datetime import datetime

from ..db import SessionLocal, init_db
from ..models import Disease, CollectionRun
from . import clinicaltrials, pubmed, text_analysis

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("neuresearch.collect")


def _run_one(source: str, disease_id: int | None, fn) -> None:
    db = SessionLocal()
    run = CollectionRun(source=source, disease_id=disease_id)
    db.add(run); db.commit(); db.refresh(run)
    try:
        records = fn(db)
        run.records = records or 0
        run.status = "ok"
    except Exception as e:
        log.exception("Greška u %s", source)
        run.status = "error"
        run.error = str(e)[:2000]
    finally:
        run.finished_at = datetime.utcnow()
        db.commit()
        db.close()


def collect_disease(slug: str | None = None) -> None:
    init_db()
    db = SessionLocal()
    q = db.query(Disease)
    if slug:
        q = q.filter(Disease.slug == slug)
    diseases = q.all()
    db.close()

    for d in diseases:
        log.info("== %s ==", d.slug)
        _run_one(
            f"clinicaltrials:active:{d.slug}", d.id,
            lambda db, d=d: clinicaltrials.collect_active(db, d),
        )
        _run_one(
            f"clinicaltrials:stats:{d.slug}", d.id,
            lambda db, d=d: clinicaltrials.collect_stats(db, d),
        )
        _run_one(
            f"pubmed:{d.slug}", d.id,
            lambda db, d=d: pubmed.collect(db, d),
        )
        _run_one(
            f"terms:{d.slug}", d.id,
            lambda db, d=d: text_analysis.compute_top_terms(db, d),
        )


if __name__ == "__main__":
    slug = sys.argv[1] if len(sys.argv) > 1 else None
    collect_disease(slug)
    log.info("Gotovo.")
