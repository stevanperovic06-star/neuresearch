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
    _add_missing_columns()
    _seed_diseases()


def _add_missing_columns() -> None:
    """create_all ne dodaje kolone u postojeće tabele; ovdje dodajemo nove (bez Alembica, jednostavno)."""
    from sqlalchemy import inspect, text
    insp = inspect(engine)
    with engine.begin() as conn:
        for table in Base.metadata.sorted_tables:
            have = {c["name"] for c in insp.get_columns(table.name)}
            for col in table.columns:
                if col.name in have:
                    continue
                ddl = col.type.compile(dialect=engine.dialect)
                conn.execute(text(f'ALTER TABLE {table.name} ADD COLUMN {col.name} {ddl}'))


def _seed_diseases() -> None:
    """Upsert bolesti iz baze znanja; bolesti koje su izbačene iz liste ostaju u bazi (zbog starih zapisa)."""
    from .knowledge.diseases import DISEASES
    from .models import Disease

    with SessionLocal() as db:
        existing = {d.slug: d for d in db.query(Disease).all()}
        for d in DISEASES:
            fields = dict(
                name_me=d["name_me"], category_me=d["category_me"], prevalence_class=d["frequency"],
                ct_query=d["ct_query"], pubmed_query=d["pubmed_query"], synonyms=d["synonyms"],
                ema_keywords=d["ema_keywords"], wiki_title=d["wiki_title"], subtypes=d["subtypes"],
            )
            row = existing.get(d["slug"])
            if row is None:
                db.add(Disease(slug=d["slug"], **fields))
            else:
                for k, v in fields.items():
                    setattr(row, k, v)
        db.commit()
