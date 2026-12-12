"""Objašnjenje i sastavljanje preporuka: puni bazu činjenica iz podataka, pokreće mehanizam zaključivanja
i uz svaku stavku vraća pravila koja su se aktivirala („Zašto vidim ovo?").
Filteri korisnika se obrađuju samo u memoriji; ne čuvaju se i ne loguju."""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..knowledge import glossary
from ..knowledge.diseases import DISEASES
from ..knowledge.rules import (rules_for, area_countries, DISCLAIMER, SECTION_NEW, SECTION_INVESTIGATIONAL,
                               SECTION_PARTICIPATION, SECTION_KNOWLEDGE, SECTION_PRACTICE)
from ..knowledge.treatment_categories import CATEGORIES
from ..models import (Disease, Study, StudyDisease, MedicineDisease, Medicine, OrphanDesignation, Article)
from ..translation.translator import source_hash
from ..collector.ema import matches
from .engine import forward_chain
from .facts import Facts, LEVEL_NAMES

SECTION_TITLES = {
    SECTION_NEW: "Novo odobreno liječenje", SECTION_INVESTIGATIONAL: "Liječenje koje se ispituje",
    SECTION_PARTICIPATION: "Studije u koje se možete uključiti", SECTION_KNOWLEDGE: "Nova saznanja",
    SECTION_PRACTICE: "Primjeri iz prakse",
}
ALL_SECTIONS = list(SECTION_TITLES)
NOVELTY_DAYS = {"30d": 30, "3m": 90, "1y": 365}
SOURCE_TYPE_MAP = {  # filter „Vrsta izvora" -> tipovi radova u PubMed-u
    "guideline": {"Practice Guideline", "Guideline"}, "meta-analysis": {"Meta-Analysis", "Systematic Review"},
    "rct": {"Randomized Controlled Trial"}, "case-report": {"Case Reports"}, "preprint": {"__preprint__"},
}


def _user_facts(profile: dict, disease: Disease, today: date):
    subs = disease.subtypes or []
    chosen = next((s for s in subs if s["name_me"] == profile.get("subtype")), None)
    cats = profile.get("categories")
    narrowed = cats is not None and set(cats) != set(CATEGORIES)
    f = Facts(values={
        "role": profile.get("role"), "age": profile.get("age"), "sex": profile.get("sex"),
        "area": profile.get("area"), "country": profile.get("country"),
        "area_list": area_countries(profile.get("area"), profile.get("country")),
        "disease_frequency": disease.prevalence_class,
        "subtype_keywords": chosen["keywords"] if chosen else [],
        "all_subtype_keywords": [k for s in subs for k in s["keywords"]],
        "categories_selected": list(cats) if narrowed else None, "today": today,
    })
    fired = forward_chain(rules_for("user"), f)  # K1-K4
    return f, fired


def _item_facts(user: Facts, kind: str, values: dict) -> Facts:
    f = Facts(values={**user.values, **values, "kind": kind}, flags=set(user.flags))
    return f


def _tr(db: Session, text: str) -> dict:
    """Prevedeni tekst ili original uz oznaku (prevod se čita iz keša, nikad se ne poziva servis)."""
    if "tr_map" not in db.info:       # svi keširani prevodi jednim upitom (ne po jedan upit po stavci)
        from ..models import Translation
        from ..config import settings
        rows = db.query(Translation.source_hash, Translation.translated_text).filter_by(
            target_lang=settings.TRANSLATION_TARGET_LANG)
        db.info["tr_map"] = {h: t for h, t in rows}
    t = db.info["tr_map"].get(source_hash(text)) if text else None
    return {"text": t or text or "", "original": text or "", "machine_translated": t is not None,
            "translation_available": t is not None or not text}


def _study_item(db: Session, s: Study, ints: list, user: Facts) -> Facts:
    countries = sorted({l.country for l in s.locations if l.country})
    cats = sorted({i.category for i in ints if i.category})
    f = _item_facts(user, "study", {
        "status": s.status, "phases": s.phases or [], "study_type": s.study_type, "title": s.title,
        "summary": s.summary, "min_age_years": s.min_age_years, "max_age_years": s.max_age_years,
        "study_sex": s.sex, "healthy_volunteers": s.healthy_volunteers, "eligibility": s.eligibility,
        "countries": countries, "categories": cats, "intervention_types": [i.type for i in ints],
    })
    return f


def _haystack(item: dict) -> str:
    """Tekst stavke (original i prevod) u kome se traže ključne riječi; samo u memoriji."""
    parts = [item.get("extra") or ""]
    for key in ("title", "indication", "abstract"):
        t = item.get(key)
        if t:
            parts += [t.get("text", ""), t.get("original", "")]
    return " ".join(parts).lower()


def _passes_filters(item: dict, profile: dict, today: date) -> bool:
    """„Više opcija": faza, kada počinje, koliko je novo, vrsta izvora."""
    phases = profile.get("phases")
    if phases and item["kind"] == "study" and not set(phases) & set(item.get("phases_raw", [])):
        return False
    start = profile.get("start")
    if start and item["kind"] == "study":
        want = "RECRUITING" if start == "now" else "NOT_YET_RECRUITING"
        if item.get("status_raw") != want:
            return False
    novelty = profile.get("novelty")
    if novelty and item.get("date"):
        if item["date"] < (today - timedelta(days=NOVELTY_DAYS[novelty])).isoformat():
            return False
    words = [w for w in (profile.get("keywords") or "").lower().split() if len(w) >= 2]
    if words and not all(w in _haystack(item) for w in words):   # sve unesene riječi moraju postojati
        return False
    types = profile.get("source_types")
    if types and item["kind"] == "article":
        wanted = set().union(*(SOURCE_TYPE_MAP.get(t, set()) for t in types))
        if not wanted & (set(item.get("types_raw", [])) | ({"__preprint__"} if item.get("is_preprint") else set())):
            return False
    return True


def recommend(db: Session, profile: dict, today: date | None = None) -> dict:
    today = today or date.today()
    disease = db.query(Disease).filter_by(slug=profile["disease"]).one()
    user, user_fired = _user_facts(profile, disease, today)
    area_why = [{"id": r.id, "opis": r.opis} for r in user_fired if r.show]
    interests = profile.get("interests") or ALL_SECTIONS
    sections: dict[str, list] = {s: [] for s in ALL_SECTIONS}

    def place(f: Facts, fired, item: dict):
        explain = area_why + [{"id": r.id, "opis": r.opis} for r in fired if r.show]
        for sec, lvl in f.sections.items():
            if sec in f.hidden_in or sec not in interests:
                continue
            it = {**item, "section": sec, "relevance": LEVEL_NAMES[lvl],
                  "relevance_me": glossary.RELEVANCE[LEVEL_NAMES[lvl]], "labels": f.labels, "notes": f.notes,
                  "why": explain, "bonus": f.bonus, "simple_view": f.has("prikaz_jednostavan")}
            if _passes_filters(item, profile, today):
                it.pop("extra", None)
                sections[sec].append(it)

    # studije (aktivne i dostupne prije odobrenja)
    q = (db.query(Study).join(StudyDisease, StudyDisease.nct_id == Study.nct_id)
         .filter(StudyDisease.disease_id == disease.id,
                 Study.status.in_(("RECRUITING", "NOT_YET_RECRUITING", "AVAILABLE"))))
    from ..models import StudyIntervention
    from sqlalchemy.orm import selectinload
    q = q.options(selectinload(Study.locations))          # lokacije odjednom, ne po jedan upit
    ints_by_study: dict[str, list] = {}
    for i in (db.query(StudyIntervention).join(StudyDisease, StudyDisease.nct_id == StudyIntervention.nct_id)
              .filter(StudyDisease.disease_id == disease.id)):
        ints_by_study.setdefault(i.nct_id, []).append(i)   # intervencije odjednom
    for s in q:
        ints = ints_by_study.get(s.nct_id, [])
        f = _study_item(db, s, ints, user)
        fired = forward_chain(rules_for("study"), f)
        place(f, fired, {
            "extra": (s.summary or "") + " " + " ".join(i.name for i in ints),
            "kind": "study", "id": s.nct_id, "title": _tr(db, s.title), "url": s.url, "date": s.first_posted,
            "status": glossary.tr(glossary.STATUS, s.status), "status_raw": s.status, "phases_raw": s.phases or [],
            "phases": [glossary.tr(glossary.PHASE, p) for p in (s.phases or [])], "sponsor": s.sponsor,
            "categories": [CATEGORIES[c]["name_me"] for c in f.v("categories")],
            "eligibility": s.eligibility if f.has("prikaz_strucan") else None,
        })

    # EMA lijekovi
    meds = (db.query(Medicine).join(MedicineDisease, MedicineDisease.ema_id == Medicine.ema_id)
            .filter(MedicineDisease.disease_id == disease.id))
    for m in meds:
        f = _item_facts(user, "medicine", {"status": m.status, "decision_date": m.decision_date,
                                           "category": m.category, "categories": [m.category]})
        fired = forward_chain(rules_for("medicine"), f)
        place(f, fired, {"kind": "medicine", "id": m.ema_id, "title": {"text": m.name, "original": m.name,
              "machine_translated": False, "translation_available": True},
              "indication": _tr(db, m.indication), "extra": m.active_substance or "", "url": m.url, "date": m.decision_date,
              "categories": [CATEGORIES[m.category]["name_me"]] if m.category in CATEGORIES else []})

    # lijekovi siročad u razvoju (samo ako K3)
    if user.has("ukljuci_siročad"):
        for o in db.query(OrphanDesignation):
            if not matches(o.condition, disease.ema_keywords or []):
                continue
            f = _item_facts(user, "orphan", {"categories": []})
            fired = forward_chain(rules_for("orphan"), f)
            place(f, fired, {"kind": "orphan", "id": f"orphan-{o.id}", "title": {"text": o.name or o.active_substance, "original": o.name or o.active_substance,
                  "machine_translated": False, "translation_available": True}, "url": o.url, "date": o.decision_date})

    # radovi
    for a in db.query(Article).filter_by(disease_id=disease.id):
        f = _item_facts(user, "article", {"types": a.publication_types or [], "is_case_report": a.is_case_report,
                                          "is_preprint": a.is_preprint})
        fired = forward_chain(rules_for("article"), f)
        place(f, fired, {"kind": "article", "id": a.pmid, "title": _tr(db, a.title), "url": a.url,
                         "date": a.pub_date, "journal": a.journal, "abstract": _tr(db, a.abstract) if a.abstract else None,
                         "types_raw": a.publication_types or [],
                         "is_preprint": a.is_preprint})

    out = []
    for sec in ALL_SECTIONS:
        if sec not in interests:
            continue
        items = sorted(sections[sec], key=lambda i: (-_lvl(i["relevance"]) - 0.1 * i["bonus"], _neg(i.get("date"))))
        out.append({"id": sec, "title": SECTION_TITLES[sec], "count": len(items), "items": items[:100]})
    return {"disease": disease.slug, "area": user.v("area"), "area_note": _area_note(user),
            "sections": out, "disclaimer": DISCLAIMER}


def _lvl(name: str) -> int:
    return {"low": 1, "medium": 2, "high": 3}[name]


def _neg(d: str | None) -> str:
    """Sortiranje po datumu opadajuće: obrnuti znakove datuma."""
    return "".join(chr(255 - ord(c)) for c in (d or ""))


def _area_note(user: Facts) -> str | None:
    if user.has("rijetka_bolest") and user.v("area") == "world":
        return "Za ovu bolest ima malo studija, pa tražimo u cijelom svijetu."
    return None
