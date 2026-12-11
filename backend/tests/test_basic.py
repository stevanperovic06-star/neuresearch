import os
os.environ["DATABASE_URL"] = "sqlite:///./test_neuresearch.db"

from fastapi.testclient import TestClient
from app.config import Settings
from app.main import app


def test_postgres_prefix_is_converted():
    assert Settings(DATABASE_URL="postgres://u:p@h/db").database_url.startswith("postgresql+psycopg://")
    assert Settings(DATABASE_URL="postgresql://u:p@h/db").database_url.startswith("postgresql+psycopg://")
    assert Settings(DATABASE_URL="sqlite:///x.db").database_url == "sqlite:///x.db"


def test_root_and_health():
    with TestClient(app) as c:
        assert c.get("/").json() == {"app": "NeuReSearch API", "docs": "/docs"}
        assert c.get("/api/health").json() == {"ok": True}


def test_vercel_preview_origin_allowed():
    with TestClient(app) as c:
        r = c.get("/api/health", headers={"Origin": "https://neuresearch-abc123.vercel.app"})
        assert r.headers.get("access-control-allow-origin") == "https://neuresearch-abc123.vercel.app"
