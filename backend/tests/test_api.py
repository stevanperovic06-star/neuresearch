import json
import os
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_neuresearch.db")

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine, SessionLocal, init_db
from app.main import app
from app.models import Disease, Medicine, MedicineDisease, SearchCount, Feedback
from app.collector import clinicaltrials, ema

SAMPLES = Path(__file__).resolve().parents[1] / "samples"


@pytest.fixture(scope="module")
def client():
    from app import models  # noqa: F401
    Base.metadata.drop_all(bind=engine)
    init_db()
    with SessionLocal() as db:
        d = db.query(Disease).filter_by(slug="parkinson").one()
        for s in json.loads((SAMPLES / "ct_parkinson.json").read_text(encoding="utf-8"))["studies"]:
            clinicaltrials.upsert_study(db, d, clinicaltrials.parse_study(s))
        m = ema.parse_medicine(json.loads((SAMPLES / "ema_medicines.json").read_text(encoding="utf-8"))["data"][0])
        db.add(Medicine(**m)); db.flush()
        db.add(MedicineDisease(ema_id=m["ema_id"], disease_id=d.id))
        db.commit()
    with TestClient(app) as c:
        yield c


BODY = {"role": "patient", "disease": "parkinson", "age": 60, "sex": "male"}


def test_diseases_grouped_and_no_frequency_label(client):
    r = client.get("/api/diseases")
    assert r.status_code == 200 and len(r.json()) > 5
    assert "rijetk" not in r.text.lower() and "česta" not in r.text.lower()


def test_recommendations_structure_and_disclaimer(client):
    j = client.post("/api/recommendations", json=BODY).json()
    assert [s["id"] for s in j["sections"]] == ["new_approved", "investigational", "participation", "knowledge", "practice"]
    assert "ne daje medicinske savjete" in j["disclaimer"]
    assert "rijetk" not in json.dumps(j, ensure_ascii=False).lower()
    part = next(s for s in j["sections"] if s["id"] == "participation")
    assert part["count"] > 0 and part["items"][0]["why"]            # „Zašto vidim ovo?"


def test_interests_limit_sections(client):
    j = client.post("/api/recommendations", json={**BODY, "interests": ["participation"]}).json()
    assert [s["id"] for s in j["sections"]] == ["participation"]


def test_invalid_age_is_rejected(client):
    assert client.post("/api/recommendations", json={**BODY, "age": 200}).status_code == 422
    assert client.post("/api/recommendations", json={**BODY, "disease": "nema"}).status_code == 404


def test_search_counter_is_anonymous(client):
    with SessionLocal() as db:
        before = sum(r.count for r in db.query(SearchCount))
    client.post("/api/recommendations", json=BODY)
    with SessionLocal() as db:
        assert sum(r.count for r in db.query(SearchCount)) == before + 1
    assert {c.name for c in SearchCount.__table__.columns} == {"disease_id", "day", "count"}


def test_search_trends_hidden_below_30(client):
    assert client.get("/api/search-trends").json() == {"items": []}


def test_feedback_shown_only_from_five_ratings(client):
    for i in range(4):
        assert client.post("/api/feedback", json={"item_type": "study", "item_id": "NCT-X", "useful": i < 3}).status_code == 201
    assert client.get("/api/feedback", params={"item_type": "study", "ids": "NCT-X"}).json() == {}
    client.post("/api/feedback", json={"item_type": "study", "item_id": "NCT-X", "useful": True})
    got = client.get("/api/feedback", params={"item_type": "study", "ids": "NCT-X"}).json()
    assert got["NCT-X"] == {"ratings": 5, "useful_percent": 80}


def test_feedback_table_has_no_personal_data():
    assert {c.name for c in Feedback.__table__.columns} == {"id", "item_type", "item_id", "useful", "created_at"}


def test_rules_endpoint_and_status(client):
    ids = {r["id"] for r in client.get("/api/rules").json()}
    assert {"K1", "P4", "T8", "E1", "I4", "S1"} <= ids
    assert "last_success" in client.get("/api/status").json()


def test_study_detail_uses_dictionary_and_not_invented_values(client):
    items = client.get("/api/studies", params={"disease": "parkinson", "page_size": 1}).json()["items"]
    d = client.get(f"/api/studies/{items[0]['nct_id']}").json()
    assert d["sex"] in ("Svi", "Muškarci", "Žene", "nije navedeno")
    assert client.get("/api/studies/NCT00000000").status_code == 404


def teardown_module(module):
    engine.dispose()
    if os.path.exists("test_neuresearch.db"):
        os.remove("test_neuresearch.db")
