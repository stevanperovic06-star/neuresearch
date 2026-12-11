"""Wikimedia Pageviews API: zbir pregleda članka u posljednjih 30 dana i prethodnih 30 dana."""
import time
import urllib.parse
from datetime import date, timedelta

from sqlalchemy.orm import Session

from . import http
from ..models import Disease, PublicInterest

API = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
       "en.wikipedia/all-access/user/{title}/daily/{start}/{end}")
# Wikimedia traži User-Agent sa kontaktom; koristimo naziv projekta i link na repozitorijum.
HEADERS = {"User-Agent": "NeuReSearch/1.0 (student project; https://github.com/stevanperovic06-star/neuresearch)"}


def _views(title: str, start: date, end: date) -> int:
    url = API.format(title=urllib.parse.quote(title.replace(" ", "_"), safe=""),
                     start=start.strftime("%Y%m%d"), end=end.strftime("%Y%m%d"))
    items = http.get(url, headers=HEADERS).json().get("items", [])
    return sum(i.get("views", 0) for i in items)


def collect(db: Session, disease: Disease) -> int:
    if not disease.wiki_title:
        return 0
    end = date.today() - timedelta(days=1)  # današnji dan još nije potpun
    recent = _views(disease.wiki_title, end - timedelta(days=29), end)
    time.sleep(0.2)
    prev = _views(disease.wiki_title, end - timedelta(days=59), end - timedelta(days=30))
    row = db.query(PublicInterest).filter_by(disease_id=disease.id, period_end=end.isoformat()).one_or_none()
    if row is None:
        db.add(PublicInterest(disease_id=disease.id, period_end=end.isoformat(),
                              views_30d=recent, views_prev_30d=prev))
    else:
        row.views_30d, row.views_prev_30d = recent, prev
    db.commit()
    return 1
