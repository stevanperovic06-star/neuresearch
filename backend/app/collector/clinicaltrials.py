"""Parsiranje ClinicalTrials.gov API v2 odgovora i upis u bazu."""
import time
import re
from typing import Iterable

from sqlalchemy.orm import Session

from . import http
from ..models import Study, StudyLocation, StudyDisease, StudyStat, Disease

BASE = "https://clinicaltrials.gov/api/v2/studies"
PAGE_SLEEP = 0.5

YEAR_RE = re.compile(r"(\d{4})")


def _extract_year(date_str: str | None) -> int | None:
    if not date_str:
        return None
    m = YEAR_RE.search(date_str)
    return int(m.group(1)) if m else None


def _iter_pages(params: dict) -> Iterable[dict]:
    """Prolazak kroz sve stranice pomoću nextPageToken."""
    page_token = None
    while True:
        p = dict(params)
        if page_token:
            p["pageToken"] = page_token
        r = http.get(BASE, params=p)
        data = r.json()
        yield data
        page_token = data.get("nextPageToken")
        if not page_token:
            return
        time.sleep(PAGE_SLEEP)


def _parse_full(study: dict) -> dict:
    """Izvlači polja iz pune strukture protocolSection."""
    ps = study.get("protocolSection", {}) or {}
    ident = ps.get("identificationModule", {}) or {}
    status = ps.get("statusModule", {}) or {}
    design = ps.get("designModule", {}) or {}
    desc = ps.get("descriptionModule", {}) or {}
    elig = ps.get("eligibilityModule", {}) or {}
    sponsor = (ps.get("sponsorCollaboratorsModule", {}) or {}).get("leadSponsor", {}) or {}
    locs = (ps.get("contactsLocationsModule", {}) or {}).get("locations", []) or []

    start_date = (status.get("startDateStruct") or {}).get("date", "")
    nct_id = ident.get("nctId", "")

    return {
        "nct_id": nct_id,
        "title": ident.get("briefTitle", "") or "",
        "summary": desc.get("briefSummary", "") or "",
        "status": status.get("overallStatus", "") or "",
        "phases": design.get("phases") or [],
        "start_date": start_date or "",
        "start_year": _extract_year(start_date),
        "sponsor": sponsor.get("name", "") or "",
        "min_age": elig.get("minimumAge", "") or "",
        "max_age": elig.get("maximumAge", "") or "",
        "sex": elig.get("sex", "") or "",
        "eligibility": elig.get("eligibilityCriteria", "") or "",
        "url": f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else "",
        "locations": [
            {
                "facility": (l.get("facility") or "") if isinstance(l.get("facility"), str) else (l.get("facility", {}) or {}).get("name", ""),
                "city": l.get("city", "") or "",
                "country": l.get("country", "") or "",
                "lat": (l.get("geoPoint") or {}).get("lat"),
                "lon": (l.get("geoPoint") or {}).get("lon"),
            }
            for l in locs
        ],
    }


def collect_active(db: Session, disease: Disease) -> int:
    """Puni zapisi za RECRUITING / NOT_YET_RECRUITING."""
    params = {
        "query.cond": disease.ct_query,
        "filter.overallStatus": "RECRUITING,NOT_YET_RECRUITING",
        "pageSize": 100,
        "countTotal": "true",
        "format": "json",
    }
    saved = 0
    for page in _iter_pages(params):
        for s in page.get("studies", []):
            data = _parse_full(s)
            if not data["nct_id"]:
                continue
            _upsert_study(db, disease, data)
            saved += 1
        db.commit()
    return saved


def _upsert_study(db: Session, disease: Disease, data: dict) -> None:
    locs = data.pop("locations", [])
    study = db.get(Study, data["nct_id"])
    if study is None:
        study = Study(**data)
        db.add(study)
    else:
        for k, v in data.items():
            setattr(study, k, v)
        study.locations.clear()
    db.flush()

    for l in locs:
        study.locations.append(StudyLocation(**l))

    link = db.query(StudyDisease).filter_by(
        nct_id=study.nct_id, disease_id=disease.id
    ).one_or_none()
    if link is None:
        db.add(StudyDisease(nct_id=study.nct_id, disease_id=disease.id))


def collect_stats(db: Session, disease: Disease) -> int:
    """Lagani zapisi iz svih studija (ne samo aktivnih) za dashboard."""
    params = {
        "query.cond": disease.ct_query,
        "pageSize": 1000,
        "countTotal": "true",
        "format": "json",
        "fields": "NCTId,OverallStatus,Phase,StartDate,LocationCountry",
    }
    db.query(StudyStat).filter_by(disease_id=disease.id).delete()
    saved = 0
    for page in _iter_pages(params):
        for s in page.get("studies", []):
            ps = s.get("protocolSection", {}) or {}
            ident = ps.get("identificationModule", {}) or {}
            status_m = ps.get("statusModule", {}) or {}
            design = ps.get("designModule", {}) or {}
            locs = (ps.get("contactsLocationsModule", {}) or {}).get("locations", []) or []

            nct_id = ident.get("nctId", "")
            if not nct_id:
                continue
            start_date = (status_m.get("startDateStruct") or {}).get("date", "")
            db.add(StudyStat(
                nct_id=nct_id,
                disease_id=disease.id,
                status=status_m.get("overallStatus", "") or "",
                phases=design.get("phases") or [],
                start_year=_extract_year(start_date),
                countries=sorted({(l.get("country") or "") for l in locs if l.get("country")}),
            ))
            saved += 1
        db.commit()
    return saved
