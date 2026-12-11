from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session

from .config import settings


class Base(DeclarativeBase):
    pass


if settings.database_url.startswith("sqlite"):
    engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})
else:
    # pool_pre_ping: Neon uspava bazu, pa stara veza može biti mrtva.
    engine = create_engine(settings.database_url, pool_pre_ping=True, pool_recycle=300)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from . import models  # noqa: F401  ensure models are registered
    Base.metadata.create_all(bind=engine)
    _seed_diseases()


def _seed_diseases() -> None:
    from .diseases import DISEASES
    from .models import Disease

    with SessionLocal() as db:
        existing = {d.slug for d in db.query(Disease).all()}
        for d in DISEASES:
            if d["slug"] in existing:
                continue
            db.add(Disease(
                slug=d["slug"],
                name_me=d["name_me"],
                ct_query=d["ct_query"],
                pubmed_query=d["pubmed_query"],
            ))
        db.commit()
