"""ClinicalTrials.gov API v2: tri prolaza po bolesti.
1. aktivne studije (puni zapisi), 2. statistika svih studija (laka polja, inkrementalno),
3. lijekovi dostupni prije odobrenja (EXPANDED_ACCESS)."""
import time
from typing import Iterable

from sqlalchemy.orm import Session

from . import http
from .dates import normalize_date, year_of, parse_age_years
from ..knowledge.treatment_categories import categorize
from ..models import Study, StudyLocation, StudyDisease, StudyStat, StudyIntervention, Disease

BASE = "https://clinicaltrials.gov/api/v2/studies"
PAGE_SLEEP = 0.5
ACTIVE = "RECRUITING,NOT_YET_RECRUITING"
EXPANDED_ACCESS_FILTER = "AREA[StudyType]EXPANDED_ACCESS"  # probni poziv: radi; filter.overallStatus ne radi za EA


def _iter_pages(params: dict) -> Iterable[dict]:
    """Prolazak kroz sve stranice pomoću nextPageToken (jedna stranica u memoriji)."""
    token = None
    while True:
        p = dict(params)
        if token:
            p["pageToken"] = token
        data = http.get(BASE, params=p).json()
        yield data
        token = data.get("nextPageToken")
        if not token:
            return
        time.sleep(PAGE_SLEEP)


def _facility(loc: dict) -> str:
    f = loc.get("facility")
    return f if isinstance(f, str) else (f or {}).get("name", "") or ""


def parse_study(study: dict) -> dict:
    """Izvlači polja iz protocolSection; sva polja su opciona (mnoge studije nemaju fazu, lokacije, starost)."""
    ps = study.get("protocolSection") or {}
    ident = ps.get("identificationModule") or {}
    status = ps.get("statusModule") or {}
    design = ps.get("designModule") or {}
    elig = ps.get("eligibilityModule") or {}
    nct_id = ident.get("nctId", "")
    study_type = design.get("studyType") or "INTERVENTIONAL"
    start = (status.get("startDateStruct") or {}).get("date", "")

    interventions = []
    for i in (ps.get("armsInterventionsModule") or {}).get("interventions") or []:
        name, typ = i.get("name", "") or "", i.get("type", "") or ""
        cats = categorize(name, i.get("description", "") or "", typ)
        interventions.append({"name": name[:500], "type": typ, "category": cats[0] if cats else ""})
        for extra in cats[1:]:  # više kategorija = više redova
            interventions.append({"name": name[:500], "type": typ, "category": extra})

    return {
        "nct_id": nct_id,
        "title": ident.get("briefTitle", "") or "",
        "summary": (ps.get("descriptionModule") or {}).get("briefSummary", "") or "",
        "status": status.get("overallStatus", "") or "",
        "phases": design.get("phases") or [],
        "study_type": study_type,
        "expanded_access_status": status.get("overallStatus", "") if study_type == "EXPANDED_ACCESS" else "",
        "start_date": normalize_date(start),
        "start_year": year_of(start),
        "first_posted": normalize_date((status.get("studyFirstPostDateStruct") or {}).get("date", "")),
        "sponsor": ((ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}).get("name", "") or "",
        "min_age": elig.get("minimumAge", "") or "",
        "max_age": elig.get("maximumAge", "") or "",
        "min_age_years": parse_age_years(elig.get("minimumAge")),
        "max_age_years": parse_age_years(elig.get("maximumAge")),
        "sex": elig.get("sex", "") or "",
        "healthy_volunteers": bool(elig.get("healthyVolunteers")),
        "eligibility": elig.get("eligibilityCriteria", "") or "",
        "url": f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else "",
        "locations": [
            {"facility": _facility(l), "city": l.get("city", "") or "", "country": l.get("country", "") or "",
             "lat": (l.get("geoPoint") or {}).get("lat"), "lon": (l.get("geoPoint") or {}).get("lon")}
            for l in (ps.get("contactsLocationsModule") or {}).get("locations") or []
        ],
        "interventions": interventions,
    }


def upsert_study(db: Session, disease: Disease, data: dict) -> None:
    data = dict(data)
    locs = data.pop("locations", [])
    ints = data.pop("interventions", [])
    study = db.get(Study, data["nct_id"])
    if study is None:
        study = Study(**data)
        db.add(study)
    else:
        for k, v in data.items():
            setattr(study, k, v)
        study.locations.clear()
        db.query(StudyIntervention).filter_by(nct_id=study.nct_id).delete()
    db.flush()
    for l in locs:
        study.locations.append(StudyLocation(**l))
    for i in ints:
        db.add(StudyIntervention(nct_id=study.nct_id, **i))
    if db.get(StudyDisease, (study.nct_id, disease.id)) is None:
        db.add(StudyDisease(nct_id=study.nct_id, disease_id=disease.id))


def collect_active(db: Session, disease: Disease) -> int:
    """Prolaz 1: studije koje primaju ili uskoro počinju da primaju učesnike."""
    params = {"query.cond": disease.ct_query, "filter.overallStatus": ACTIVE,
              "pageSize": 100, "countTotal": "true", "format": "json"}
    saved = 0
    for page in _iter_pages(params):
        for s in page.get("studies", []):
            data = parse_study(s)
            if data["nct_id"]:
                upsert_study(db, disease, data)
                saved += 1
        db.commit()
    return saved


def collect_expanded_access(db: Session, disease: Disease) -> int:
    """Prolaz 3: zapisi tipa EXPANDED_ACCESS. Čuvaju se svi, a prikazuju samo AVAILABLE (pravilo E1)."""
    params = {"query.cond": disease.ct_query, "filter.advanced": EXPANDED_ACCESS_FILTER,
              "pageSize": 100, "format": "json"}
    saved = 0
    for page in _iter_pages(params):
        for s in page.get("studies", []):
            data = parse_study(s)
            if data["nct_id"]:
                upsert_study(db, disease, data)
                saved += 1
        db.commit()
    return saved


def collect_stats(db: Session, disease: Disease, since: str | None = None) -> int:
    """Prolaz 2: laka polja svih studija za grafike. Sa `since` (YYYY-MM-DD) uzima samo izmijenjene
    (filter LastUpdatePostDate je potvrđen probnim pozivom). Studija koja više nije aktivna
    dobija novi status i u tabeli studies."""
    params = {"query.cond": disease.ct_query, "pageSize": 1000, "format": "json",
              "fields": "NCTId,OverallStatus,Phase,StartDate,LocationCountry"}
    if since:
        params["filter.advanced"] = f"AREA[LastUpdatePostDate]RANGE[{since},MAX]"
    known = {r[0]: r[1] for r in db.query(StudyStat.nct_id, StudyStat.id).filter_by(disease_id=disease.id)}
    saved = 0
    for page in _iter_pages(params):
        for s in page.get("studies", []):
            ps = s.get("protocolSection") or {}
            nct_id = (ps.get("identificationModule") or {}).get("nctId", "")
            if not nct_id:
                continue
            status = (ps.get("statusModule") or {}).get("overallStatus", "") or ""
            fields = dict(
                status=status,
                phases=(ps.get("designModule") or {}).get("phases") or [],
                start_year=year_of(((ps.get("statusModule") or {}).get("startDateStruct") or {}).get("date")),
                countries=sorted({l.get("country") for l in
                                  (ps.get("contactsLocationsModule") or {}).get("locations") or []
                                  if l.get("country")}),
            )
            if nct_id in known:
                row = db.get(StudyStat, known[nct_id])
                for k, v in fields.items():
                    setattr(row, k, v)
            else:
                db.add(StudyStat(nct_id=nct_id, disease_id=disease.id, **fields))
            study = db.get(Study, nct_id)
            if study is not None and study.study_type != "EXPANDED_ACCESS":
                study.status = status
            saved += 1
        db.commit()
    return saved
