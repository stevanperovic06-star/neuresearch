import os
os.environ["DATABASE_URL"] = "sqlite:///./test_translation.db"

import pytest
from app.config import settings
from app.db import Base, engine, SessionLocal
from app.models import Translation
from app.translation import translator as t


@pytest.fixture()
def db():
    Base.metadata.drop_all(bind=engine)
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as s:
        yield s


def fake(text):
    fake.calls += 1
    return "Prevod: " + text


def setup_function():
    fake.calls = 0
    settings.TRANSLATION_PROVIDER = "google"
    settings.TRANSLATION_MONTHLY_CHAR_LIMIT = 450000


def test_translation_is_cached(db):
    assert t.translate(db, "Parkinson trial", fake) == "Prevod: Parkinson trial"
    assert t.translate(db, "Parkinson trial", fake) == "Prevod: Parkinson trial"
    assert fake.calls == 1 and db.query(Translation).count() == 1


def test_provider_none_translates_nothing(db):
    settings.TRANSLATION_PROVIDER = "none"
    assert t.translate(db, "Some text", fake) is None and fake.calls == 0


def test_monthly_limit_blocks_new_translations(db):
    settings.TRANSLATION_MONTHLY_CHAR_LIMIT = 10
    assert t.translate(db, "This text is longer than ten characters", fake) is None
    assert fake.calls == 0


def test_postprocess_makes_montenegrin_terms():
    assert "ljekar" in t.postprocess("Razgovarajte sa doktorom").lower() or "ljekar" in t.postprocess("doktor")
    assert t.postprocess("liječnik") == "ljekar"


def teardown_module(module):
    engine.dispose()
    if os.path.exists("test_translation.db"):
        os.remove("test_translation.db")
