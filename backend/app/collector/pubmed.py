"""PubMed E-utilities: esearch -> esummary -> efetch."""
import time
import xml.etree.ElementTree as ET
from sqlalchemy.orm import Session

from . import http
from ..config import settings
from ..models import Article, Disease

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
BATCH = 50
RETMAX = 50


def _common_params() -> dict:
    p = {"tool": "neuresearch"}
    if settings.NCBI_EMAIL:
        p["email"] = settings.NCBI_EMAIL
    if settings.NCBI_API_KEY:
        p["api_key"] = settings.NCBI_API_KEY
    return p


def _pause() -> None:
    time.sleep(0.11 if settings.NCBI_API_KEY else 0.34)


def _esearch(query: str) -> list[str]:
    r = http.get(BASE + "esearch.fcgi", params={
        **_common_params(),
        "db": "pubmed",
        "term": f'{query} AND ("last 1 year"[dp])',
        "sort": "pub_date",
        "retmax": RETMAX,
        "retmode": "json",
    })
    _pause()
    return r.json().get("esearchresult", {}).get("idlist", []) or []


def _esummary(ids: list[str]) -> dict:
    r = http.get(BASE + "esummary.fcgi", params={
        **_common_params(),
        "db": "pubmed",
        "id": ",".join(ids),
        "retmode": "json",
    })
    _pause()
    return r.json().get("result", {}) or {}


def _efetch_abstracts(ids: list[str]) -> dict[str, str]:
    r = http.get(BASE + "efetch.fcgi", params={
        **_common_params(),
        "db": "pubmed",
        "id": ",".join(ids),
        "rettype": "abstract",
        "retmode": "xml",
    })
    _pause()
    root = ET.fromstring(r.text)
    out: dict[str, str] = {}
    for art in root.findall(".//PubmedArticle"):
        pmid = art.findtext(".//PMID") or ""
        parts = [t.text or "" for t in art.findall(".//Abstract/AbstractText")]
        out[pmid] = "\n\n".join(p for p in parts if p).strip()
    return out


def _parse_summary(uid: str, rec: dict) -> dict:
    doi = next(
        (i.get("value", "") for i in rec.get("articleids", []) if i.get("idtype") == "doi"),
        "",
    )
    return {
        "pmid": uid,
        "title": rec.get("title", "") or "",
        "journal": rec.get("fulljournalname") or rec.get("source") or "",
        "pub_date": rec.get("pubdate", "") or "",
        "authors": [a.get("name", "") for a in rec.get("authors", []) if a.get("name")],
        "doi": doi,
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{uid}/",
    }


def collect(db: Session, disease: Disease) -> int:
    ids = _esearch(disease.pubmed_query)
    if not ids:
        return 0

    saved = 0
    for i in range(0, len(ids), BATCH):
        batch = ids[i:i + BATCH]
        summary = _esummary(batch)
        abstracts = _efetch_abstracts(batch)
        for uid in batch:
            rec = summary.get(uid)
            if not isinstance(rec, dict):
                continue
            data = _parse_summary(uid, rec)
            data["disease_id"] = disease.id
            data["abstract"] = abstracts.get(uid, "")
            art = db.get(Article, uid)
            if art is None:
                db.add(Article(**data))
            else:
                for k, v in data.items():
                    setattr(art, k, v)
            saved += 1
        db.commit()
    return saved
