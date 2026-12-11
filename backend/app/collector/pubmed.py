"""PubMed E-utilities: esearch -> esummary -> efetch. Tri upita po bolesti:
osnovni, smjernice/pregledi i prikazi slučajeva."""
import time
import xml.etree.ElementTree as ET
from datetime import date, timedelta

from sqlalchemy.orm import Session

from . import http
from .dates import normalize_date
from ..config import settings
from ..models import Article, Disease

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
BATCH = 50
GUIDELINES = "(Practice Guideline[pt] OR Guideline[pt] OR Meta-Analysis[pt] OR Systematic Review[pt])"
CASE_REPORTS = '"Case Reports"[pt]'
FIRST_RUN_DAYS = 365


def _common_params() -> dict:
    p = {"tool": "neuresearch"}
    if settings.NCBI_EMAIL:
        p["email"] = settings.NCBI_EMAIL
    if settings.NCBI_API_KEY:
        p["api_key"] = settings.NCBI_API_KEY
    return p


def _pause() -> None:
    # bez ključa najviše 3 zahtjeva u sekundi, sa ključem 10
    time.sleep(0.11 if settings.NCBI_API_KEY else 0.34)


def _esearch(query: str, since: date, retmax: int) -> list[str]:
    """Samo radovi uneseni u PubMed (edat) od `since`."""
    r = http.get(BASE + "esearch.fcgi", params={
        **_common_params(), "db": "pubmed", "term": query, "sort": "pub_date", "retmax": retmax,
        "retmode": "json", "datetype": "edat", "mindate": since.strftime("%Y/%m/%d"),
        "maxdate": date.today().strftime("%Y/%m/%d"),
    })
    _pause()
    return r.json().get("esearchresult", {}).get("idlist", []) or []


def _esummary(ids: list[str]) -> dict:
    r = http.get(BASE + "esummary.fcgi", params={**_common_params(), "db": "pubmed",
                                                 "id": ",".join(ids), "retmode": "json"})
    _pause()
    return r.json().get("result", {}) or {}


def _efetch_abstracts(ids: list[str]) -> dict[str, str]:
    r = http.get(BASE + "efetch.fcgi", params={**_common_params(), "db": "pubmed", "id": ",".join(ids),
                                               "rettype": "abstract", "retmode": "xml"})
    _pause()
    out: dict[str, str] = {}
    for art in ET.fromstring(r.text).findall(".//PubmedArticle"):
        pmid = art.findtext(".//PMID") or ""
        parts = ["".join(t.itertext()) for t in art.findall(".//Abstract/AbstractText")]
        out[pmid] = "\n\n".join(p for p in parts if p).strip()
    return out


def parse_summary(uid: str, rec: dict) -> dict:
    doi = next((i.get("value", "") for i in rec.get("articleids", []) if i.get("idtype") == "doi"), "")
    types = rec.get("pubtype") or []
    return {
        "pmid": uid,
        "title": (rec.get("title", "") or "").strip(),
        "journal": rec.get("fulljournalname") or rec.get("source") or "",
        "pub_date": normalize_date(rec.get("pubdate")) or normalize_date(rec.get("epubdate")),
        "authors": [a.get("name", "") for a in rec.get("authors", []) if a.get("name")][:10],
        "doi": doi,
        "publication_types": types,
        "is_case_report": "Case Reports" in types,
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{uid}/",
    }


def _fetch_and_store(db: Session, disease: Disease, ids: list[str]) -> int:
    saved = 0
    for i in range(0, len(ids), BATCH):
        batch = ids[i:i + BATCH]
        summary, abstracts = _esummary(batch), _efetch_abstracts(batch)
        for uid in batch:
            rec = summary.get(uid)
            if not isinstance(rec, dict):
                continue
            data = parse_summary(uid, rec)
            data.update(disease_id=disease.id, abstract=abstracts.get(uid, ""))
            art = db.get(Article, uid)
            if art is None:
                db.add(Article(**data))
            else:
                for k, v in data.items():
                    setattr(art, k, v)
            saved += 1
        db.commit()
    return saved


def collect(db: Session, disease: Disease, since: date | None = None) -> int:
    """Sva tri upita. `since` = posljednje uspješno prikupljanje minus 2 dana; prvi put 12 mjeseci."""
    since = since or date.today() - timedelta(days=FIRST_RUN_DAYS)
    q = disease.pubmed_query
    queries = [(q, 50), (f"{q} AND {GUIDELINES}", 50), (f"{q} AND {CASE_REPORTS}", 30)]
    seen: set[str] = set()
    total = 0
    for term, retmax in queries:
        ids = [i for i in _esearch(term, since, retmax) if i not in seen]
        seen.update(ids)
        if ids:
            total += _fetch_and_store(db, disease, ids)
    return total
