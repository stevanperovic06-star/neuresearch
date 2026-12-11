"""EMA: zvanični otvoreni JSON fajlovi (ažurirani 2x dnevno). Nije scraping."""
import hashlib
import re

from sqlalchemy.orm import Session

from . import http
from .dates import normalize_date
from ..knowledge.treatment_categories import categorize
from ..models import Disease, Medicine, MedicineDisease, OrphanDesignation, SourceState

BASE = "https://www.ema.europa.eu/en/documents/report/"
MEDICINES_URL = BASE + "medicines-output-medicines_json-report_en.json"
ORPHANS_URL = BASE + "medicines-output-orphan_designations-json-report_en.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (NeuReSearch student project)"}


def _download(url: str) -> tuple[bytes, str]:
    content = http.get(url, headers=HEADERS).content
    return content, hashlib.sha256(content).hexdigest()


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("&nbsp;", " ")).strip()


def matches(text: str, keywords: list[str]) -> bool:
    """Ključna riječ se poredi kao cijela riječ/fraza (npr. 'cidp' ne pogađa 'acidpr...')."""
    t = text.lower()
    return any(re.search(r"(?<![a-z0-9])" + re.escape(k.lower()) + r"(?![a-z0-9])", t) for k in keywords)


def medicine_category(rec: dict) -> str:
    """Kategorija lijeka: napredne terapije su genske/ćelijske, ostalo po ključnim riječima, podrazumijevano lijek."""
    if (rec.get("advanced_therapy") or "").lower() == "yes":
        return "gene-cell"
    cats = categorize(f"{rec.get('name_of_medicine', '')} {rec.get('active_substance', '')}", "", "")
    return cats[0] if cats else "drugs"


def parse_medicine(rec: dict) -> dict:
    return {
        "ema_id": rec.get("ema_product_number", ""),
        "name": rec.get("name_of_medicine", "") or "",
        "active_substance": _clean(rec.get("active_substance", "")),
        "therapeutic_area": _clean(rec.get("therapeutic_area_mesh", "")),
        "indication": _clean(rec.get("therapeutic_indication", "")),
        # "Opinion" + pozitivno mišljenje CHMP-a = čeka odluku Evropske komisije (pravilo T7)
        "status": "Opinion (positive)" if rec.get("medicine_status") == "Opinion" and rec.get("opinion_status") == "Positive"
        else rec.get("medicine_status", "") or "",
        # datum PRVOG odobrenja; `european_commission_decision_date` je datum posljednje odluke (i izmjena),
        # pa bi stari lijekovi izgledali kao novi
        "decision_date": normalize_date(rec.get("marketing_authorisation_date")
                                        or rec.get("european_commission_decision_date")),
        "is_orphan": (rec.get("orphan_medicine") or "").lower() == "yes",
        "category": medicine_category(rec),
        "url": rec.get("medicine_url", "") or "",
    }


PARSER_VERSION = "v2"   # promijeni kad se promijeni obrada, da se isti fajl ponovo obradi


def _state(db: Session, key: str) -> SourceState:
    row = db.get(SourceState, key)
    if row is None:
        row = SourceState(key=key, value="")
        db.add(row)
    return row


def collect(db: Session) -> int:
    """Preuzmi oba fajla; ako je SHA-256 isti kao prošli put, preskoči obradu."""
    import json
    diseases = db.query(Disease).all()
    saved = 0

    raw, digest = _download(MEDICINES_URL)
    state = _state(db, "ema_medicines_sha256")
    if state.value != digest + PARSER_VERSION:
        for rec in json.loads(raw)["data"]:
            if rec.get("category") != "Human" or not rec.get("ema_product_number"):
                continue
            if rec.get("medicine_status") not in ("Authorised", "Opinion"):
                continue
            text = f"{rec.get('therapeutic_area_mesh', '')} {rec.get('therapeutic_indication', '')}"
            hits = [d for d in diseases if matches(text, d.ema_keywords or [])]
            if not hits:
                continue
            data = parse_medicine(rec)
            med = db.get(Medicine, data["ema_id"])
            if med is None:
                db.add(Medicine(**data))
            else:
                for k, v in data.items():
                    setattr(med, k, v)
            db.flush()
            for d in hits:
                if db.get(MedicineDisease, (data["ema_id"], d.id)) is None:
                    db.add(MedicineDisease(ema_id=data["ema_id"], disease_id=d.id))
            saved += 1
        state.value = digest + PARSER_VERSION
        db.commit()

    raw, digest = _download(ORPHANS_URL)
    state = _state(db, "ema_orphans_sha256")
    if state.value != digest:
        keep = [r for r in json.loads(raw)["data"]
                if r.get("status") == "Positive"
                and any(matches(r.get("intended_use", ""), d.ema_keywords or []) for d in diseases)]
        db.query(OrphanDesignation).delete()  # fajl je potpun pregled; zamjena tek kad je novi fajl uspješno pročitan
        for r in keep:
            db.add(OrphanDesignation(
                name=r.get("medicine_name", ""), active_substance=_clean(r.get("active_substance", "")),
                condition=_clean(r.get("intended_use", "")),
                decision_date=normalize_date(r.get("date_of_designation_or_refusal")),
                url=r.get("orphan_designation_url", "") or ""))
        state.value = digest
        saved += len(keep)
        db.commit()
    return saved
