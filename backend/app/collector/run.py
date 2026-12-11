"""Glavni ulaz za prikupljanje.
   python -m app.collector.run              # sve bolesti
   python -m app.collector.run parkinson    # samo jedna

Otpornost: mala transakcija po bolesti i izvoru, upsert svuda, ništa se ne briše prije novih podataka,
zaključavanje (running mlađi od 2 h), status se uvijek završi (try/finally)."""
import logging
import sys
from datetime import date, datetime, timedelta

from sqlalchemy import text

from ..db import SessionLocal, init_db, engine
from ..models import Disease, CollectionRun, Article
from . import clinicaltrials, pubmed, ema, wikipedia, text_analysis
from ..translation import translator

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("neuresearch.collect")

LOCK_HOURS = 2
OVERLAP_DAYS = 2          # inkrementalno: od posljednjeg uspjeha minus 2 dana
ARTICLE_MAX_AGE_DAYS = 18 * 30
RUN_MAX_AGE_DAYS = 90
FULL_SOURCES = {"ct_active"}  # kod ovih izvora naglo smanjenje broja zapisa je sumnjivo


def _last_success(db, source: str, disease_id: int | None) -> CollectionRun | None:
    return (db.query(CollectionRun)
            .filter(CollectionRun.source == source, CollectionRun.disease_id == disease_id,
                    CollectionRun.status.in_(("success", "warning")), CollectionRun.finished_at.isnot(None))
            .order_by(CollectionRun.finished_at.desc()).first())


def _since(source: str, disease_id: int | None) -> date | None:
    with SessionLocal() as db:
        last = _last_success(db, source, disease_id)
        return (last.finished_at.date() - timedelta(days=OVERLAP_DAYS)) if last else None


def _iso(d: date | None) -> str | None:
    return d.isoformat() if d else None


def _run_one(source: str, disease: Disease | None, fn) -> str:
    """Jedan izvor za jednu bolest, u vlastitoj sesiji; greška ne prekida ostale."""
    db = SessionLocal()
    disease_id = disease.id if disease else None
    prev = _last_success(db, source, disease_id)
    run = CollectionRun(source=source, disease_id=disease_id)
    db.add(run); db.commit(); db.refresh(run)
    try:
        records = fn(db) or 0
        run.records = records
        run.status = "success"
        if source in FULL_SOURCES and prev and prev.records > 0 and records < prev.records / 2:
            run.status = "warning"
            run.error = f"Broj zapisa pao sa {prev.records} na {records}; postojeći podaci su zadržani."
        elif source in FULL_SOURCES and records == 0 and prev:
            run.status, run.error = "warning", "Izvor je vratio 0 zapisa; postojeći podaci su zadržani."
    except Exception as e:  # noqa: BLE001
        log.exception("Greška u %s (%s)", source, disease.slug if disease else "-")
        db.rollback()
        run.status, run.error = "error", str(e)[:2000]
    finally:
        run.finished_at = datetime.utcnow()
        db.commit()
        status = run.status
        db.close()
    return status


def _acquire_lock() -> int | None:
    with SessionLocal() as db:
        cutoff = datetime.utcnow() - timedelta(hours=LOCK_HOURS)
        busy = db.query(CollectionRun).filter(
            CollectionRun.source == "collector", CollectionRun.status == "running",
            CollectionRun.started_at > cutoff).first()
        if busy:
            return None
        run = CollectionRun(source="collector")
        db.add(run); db.commit()
        return run.id


def _cleanup() -> None:
    """Neon free ima 1 GB: brišu se stari radovi i stari dnevnici; veličina baze ide u log."""
    with SessionLocal() as db:
        art_cut = (date.today() - timedelta(days=ARTICLE_MAX_AGE_DAYS)).isoformat()
        n = db.query(Article).filter(Article.pub_date != "", Article.pub_date < art_cut).delete()
        run_cut = datetime.utcnow() - timedelta(days=RUN_MAX_AGE_DAYS)
        m = db.query(CollectionRun).filter(CollectionRun.started_at < run_cut).delete()
        db.commit()
        log.info("Očišćeno: %d starih radova, %d starih dnevnika", n, m)
    if engine.dialect.name == "postgresql":
        with engine.connect() as c:
            size = c.execute(text("SELECT pg_database_size(current_database())")).scalar()
            log.info("Veličina baze: %.1f MB", size / 1024 / 1024)


def collect_disease(slug: str | None = None) -> None:
    init_db()
    lock_id = _acquire_lock()
    if lock_id is None:
        log.warning("Već radi prikupljanje (running mlađi od %d h); odustajem.", LOCK_HOURS)
        return
    statuses: list[str] = []
    try:
        with SessionLocal() as db:
            q = db.query(Disease)
            if slug:
                q = q.filter(Disease.slug == slug)
            diseases = q.all()
            for d in diseases:
                db.expunge(d)

        statuses.append(_run_one("ema", None, ema.collect))
        for d in diseases:
            log.info("== %s ==", d.slug)
            statuses += [
                _run_one("ct_active", d, lambda db, d=d: clinicaltrials.collect_active(db, d)),
                _run_one("ct_expanded_access", d, lambda db, d=d: clinicaltrials.collect_expanded_access(db, d)),
                _run_one("ct_stats", d, lambda db, d=d: clinicaltrials.collect_stats(db, d, _iso(_since("ct_stats", d.id)))),
                _run_one("pubmed", d, lambda db, d=d: pubmed.collect(db, d, _since("pubmed", d.id))),
                _run_one("terms", d, lambda db, d=d: text_analysis.compute_top_terms(db, d)),
                _run_one("wikipedia", d, lambda db, d=d: wikipedia.collect(db, d)),
            ]
        statuses.append(_run_one("translate", None, translator.translate_pending))
        _cleanup()
    finally:
        with SessionLocal() as db:
            run = db.get(CollectionRun, lock_id)
            run.finished_at = datetime.utcnow()
            run.status = ("error" if statuses and all(s == "error" for s in statuses)
                          else "warning" if any(s != "success" for s in statuses) else "success")
            db.commit()


if __name__ == "__main__":
    collect_disease(sys.argv[1] if len(sys.argv) > 1 else None)
    log.info("Gotovo.")
