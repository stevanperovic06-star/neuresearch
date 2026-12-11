"""Baza znanja: pravila „ako ... onda ...". Svako pravilo ima id, opis (crnogorski), uslov, zaključak i prioritet.
`applies_to`: user (profil korisnika), study, medicine, orphan (lijek siroče u razvoju), article.
`show`: da li se pravilo prikazuje korisniku u objašnjenju „Zašto vidim ovo?"."""
from dataclasses import dataclass
from datetime import timedelta
from typing import Callable

from .diseases import REGION_COUNTRIES, EUROPE_COUNTRIES
from .glossary import PHASE

SECTION_NEW = "new_approved"
SECTION_INVESTIGATIONAL = "investigational"
SECTION_PARTICIPATION = "participation"
SECTION_KNOWLEDGE = "knowledge"
SECTION_PRACTICE = "practice"

PROCEDURE_NOTE = "Zahvat se izvodi u bolnici; o tome da li je pogodan za vas odlučuje ljekar."
EARLY_ACCESS_NOTE = ("Ovaj lijek još nije odobren, ali se u posebnim slučajevima može dobiti i prije odobrenja. "
                     "To odobravaju ljekar, proizvođač i nadležna agencija. Razgovarajte sa svojim ljekarom.")
CASE_NOTE = "Opisuje jednog ili nekoliko pacijenata – nije opšti dokaz"
DISCLAIMER = ("NeuReSearch je informativni alat i ne daje medicinske savjete. O liječenju i učešću u "
              "kliničkoj studiji odlučite zajedno sa svojim ljekarom.")


@dataclass
class Rule:
    id: str
    opis: str
    applies_to: str
    priority: int
    when: Callable
    then: Callable
    show: bool = True


def area_countries(area: str | None, country: str | None):
    """Skup država za izabrano područje; None = cijeli svijet (bez ograničenja)."""
    if country:
        return [country]
    return {"me": ["Montenegro"], "region": REGION_COUNTRIES, "europe": EUROPE_COUNTRIES}.get(area or "", None)


def _in_age_range(f) -> bool:
    age, lo, hi = f.v("age"), f.v("min_age_years"), f.v("max_age_years")
    return (lo is None or age >= lo) and (hi is None or age <= hi)


def _recruiting(f) -> bool:
    return f.v("status") in ("RECRUITING", "NOT_YET_RECRUITING")


def _is_late_phase(f) -> bool:
    return any(p in ("PHASE3", "PHASE4") for p in f.v("phases", []))


def _is_available_ea(f) -> bool:
    return f.v("study_type") == "EXPANDED_ACCESS" and f.v("status") == "AVAILABLE"


def _is_treatment_study(f) -> bool:
    return f.v("study_type") != "EXPANDED_ACCESS"


def _only_healthy(f) -> bool:
    """Heuristika: dobrovoljci su zdravi ako uslovi učešća ne pominju pacijente ni dijagnozu."""
    if not f.v("healthy_volunteers"):
        return False
    text = (f.v("eligibility") or "").lower()
    return "patient" not in text and "diagnos" not in text


def _location_ok(f) -> bool:
    countries = f.v("area_list")
    if countries is None:
        return True                              # cijeli svijet
    if not f.v("countries"):
        return f.v("study_type") == "EXPANDED_ACCESS"   # zapisi o ranom pristupu obično nemaju lokacije
    return any(c in countries for c in f.v("countries"))


def _subtype_hit(f) -> bool:
    sub = f.v("subtype_keywords")
    text = f"{f.v('title', '')} {f.v('summary', '')}".lower()
    return bool(sub) and any(k in text for k in sub)


def _any_subtype_mentioned(f) -> bool:
    text = f"{f.v('title', '')} {f.v('summary', '')}".lower()
    return any(k in text for k in f.v("all_subtype_keywords", []))


# ----------------------------- pravila -----------------------------
RULES: list[Rule] = [
    # --- klasifikacija (korisnik) ---
    Rule("K1", "Bolest je u bazi znanja označena kao rijetka.", "user", 100,
         lambda f: f.v("disease_frequency") == "rijetka",
         lambda f: f.add("rijetka_bolest"), show=False),
    Rule("K2", "Za ovu bolest ima malo studija, pa tražimo u cijelom svijetu.", "user", 90,
         lambda f: f.has("rijetka_bolest") and not f.v("area"),
         lambda f: (f.values.__setitem__("area", "world"), f.values.__setitem__("area_list", None))),
    Rule("K3", "Za ovu bolest uključujemo i lijekove koji su u razvoju (status lijeka siroteta).", "user", 80,
         lambda f: f.has("rijetka_bolest"),
         lambda f: f.add("ukljuci_siročad")),
    Rule("K4", "Pošto niste izabrali područje, tražimo u Evropi.", "user", 70,
         lambda f: not f.v("area") and not f.has("rijetka_bolest"),
         lambda f: (f.values.__setitem__("area", "europe"),
                    f.values.__setitem__("area_list", EUROPE_COUNTRIES))),

    # --- studije u koje se korisnik može uključiti ---
    Rule("P7", "Studija prima samo zdrave dobrovoljce, pa se ne prikazuje pacijentu.", "study", 60,
         lambda f: _only_healthy(f),
         lambda f: (f.add("samo_zdravi"), f.hide_from(SECTION_PARTICIPATION), f.hide_from(SECTION_INVESTIGATIONAL)),
         show=False),
    Rule("P1", "Vaša starost je u granicama koje studija navodi.", "study", 50,
         lambda f: (_recruiting(f) or _is_available_ea(f)) and f.v("age") is not None and _in_age_range(f),
         lambda f: f.add("starost_odgovara")),
    Rule("P1x", "Vaša starost nije u granicama koje studija navodi.", "study", 50,
         lambda f: (_recruiting(f) or _is_available_ea(f)) and f.v("age") is not None and not _in_age_range(f),
         lambda f: f.add("starost_ne_odgovara"), show=False),
    Rule("P2", "Studija prima učesnike vašeg pola.", "study", 50,
         lambda f: f.v("sex") and f.v("study_sex") in ("ALL", "", None, f.v("sex")),
         lambda f: f.add("pol_odgovara")),
    Rule("P2x", "Studija ne prima učesnike vašeg pola.", "study", 50,
         lambda f: f.v("sex") and f.v("study_sex") not in ("ALL", "", None, f.v("sex")),
         lambda f: f.add("pol_ne_odgovara"), show=False),
    Rule("P3", "Studija ima lokaciju u izabranom području.", "study", 50,
         lambda f: _location_ok(f),
         lambda f: f.add("lokacija_odgovara")),
    Rule("P6", "Unesite starost i pol za precizniji rezultat.", "study", 45,
         lambda f: f.v("age") is None or not f.v("sex"),
         lambda f: ((f.add("starost_odgovara") if f.v("age") is None else None),
                    (f.add("pol_odgovara") if not f.v("sex") else None),
                    f.note("Unesite starost i pol za precizniji rezultat."))),
    Rule("P5", "Starost ili pol ne odgovaraju, pa se studija ne prikazuje među studijama u koje se možete uključiti.",
         "study", 40,
         lambda f: f.has("starost_ne_odgovara") or f.has("pol_ne_odgovara"),
         lambda f: (f.hide_from(SECTION_PARTICIPATION), f.hide_from(SECTION_INVESTIGATIONAL)), show=False),
    Rule("P4", "Možda ispunjavate osnovne uslove (starost, pol i lokacija); o učešću odlučujete sa svojim "
               "ljekarom i timom studije.", "study", 30,
         lambda f: _recruiting(f) and _is_treatment_study(f) and f.has("starost_odgovara")
         and f.has("pol_odgovara") and f.has("lokacija_odgovara") and not f.has("samo_zdravi"),
         lambda f: (f.add("moguca_studija"), f.show_in(SECTION_PARTICIPATION, "high"))),
    Rule("P8a", "Studija pominje oblik bolesti koji ste izabrali.", "study", 25,
         lambda f: _subtype_hit(f),
         lambda f: (f.add("oblik_odgovara"), setattr(f, "bonus", f.bonus + 1))),
    Rule("P8b", "Studija ne pominje poseban oblik bolesti, pa se prikazuje sa srednjom relevantnošću.", "study", 24,
         lambda f: bool(f.v("subtype_keywords")) and not _any_subtype_mentioned(f) and f.has("moguca_studija"),
         lambda f: (f.cap_level(SECTION_PARTICIPATION, "medium"), f.add("oblik_nije_naveden")), show=False),

    # --- terapije ---
    Rule("T2", "Studija je u kasnoj fazi ispitivanja (faza 3 ili 4) i ispituje liječenje.", "study", 35,
         lambda f: _recruiting(f) and _is_treatment_study(f) and _is_late_phase(f) and bool(f.v("categories")),
         lambda f: (f.add("lijecenje_se_ispituje"), f.show_in(SECTION_INVESTIGATIONAL, "medium"))),
    Rule("T3", "Riječ je o genskoj terapiji.", "study", 34,
         lambda f: "GENETIC" in f.v("intervention_types", []),
         lambda f: f.label("Genska terapija")),
    Rule("T5", "Procedure i zahvati se prikazuju samo u svojoj kategoriji, uz napomenu da odlučuje ljekar.",
         "study", 33,
         lambda f: "procedures" in f.v("categories", []),
         lambda f: f.note(PROCEDURE_NOTE)),
    Rule("T9", "Genska, ćelijska ili ciljana biološka terapija u kasnoj fazi ili odobrena: oznaka Inovacija.",
         "study", 20,
         lambda f: bool({"gene-cell", "biologics"} & set(f.v("categories", []))) and _is_late_phase(f),
         lambda f: f.label("Inovacija")),

    Rule("T5n", "Intervencije u ovoj studiji nisu liječenje (npr. dijagnostika), pa nije u odjeljcima o liječenju.",
         "study", 32,
         lambda f: _is_treatment_study(f) and not f.v("categories"),
         lambda f: (f.add("bez_kategorije"), f.hide_from(SECTION_INVESTIGATIONAL)), show=False),
    Rule("T8", "Prikazujemo samo liječenje iz kategorija koje ste izabrali.", "any", 31,
         lambda f: f.v("categories_selected") is not None and f.v("kind") in ("study", "medicine", "orphan")
         and not (set(f.v("categories", [])) & set(f.v("categories_selected"))),
         lambda f: (f.add("izvan_izabranih_kategorija"), f.hide_from(SECTION_PARTICIPATION),
                    f.hide_from(SECTION_INVESTIGATIONAL), f.hide_from(SECTION_NEW)), show=False),

    # --- lijekovi dostupni prije odobrenja ---
    Rule("E1", "Lijek još nije odobren, ali je dostupan prije odobrenja.", "study", 36,
         lambda f: _is_available_ea(f) and not f.has("starost_ne_odgovara") and not f.has("pol_ne_odgovara")
         and f.has("lokacija_odgovara"),
         lambda f: (f.add("dostupno_prije_odobrenja"), f.label("Dostupno prije odobrenja"),
                    f.show_in(SECTION_INVESTIGATIONAL, "medium"))),
    Rule("E2", "Uz lijek dostupan prije odobrenja stoji objašnjenje ko ga odobrava.", "study", 19,
         lambda f: f.has("dostupno_prije_odobrenja"),
         lambda f: f.note(EARLY_ACCESS_NOTE), show=False),

    # --- EMA lijekovi ---
    Rule("T1", "Lijek je odobren u Evropskoj uniji u posljednjih 12 mjeseci.", "medicine", 50,
         lambda f: f.v("status") == "Authorised" and bool(f.v("decision_date"))
         and f.v("decision_date") >= (f.v("today") - timedelta(days=365)).isoformat(),
         lambda f: (f.add("novo_odobreno"), f.show_in(SECTION_NEW, "high"))),
    Rule("T7", "Evropska agencija za lijekove je dala pozitivno mišljenje; čeka se odluka Evropske komisije. "
               "Uskoro moguće odobrenje u EU.", "medicine", 50,
         lambda f: f.v("status") == "Opinion (positive)",
         lambda f: (f.add("uskoro_odobrenje"), f.label("Uskoro moguće odobrenje u EU"), f.show_in(SECTION_NEW, "high"))),
    Rule("T4", "Za ovu bolest postoji lijek u razvoju sa statusom lijeka siroteta u Evropskoj uniji.", "orphan", 50,
         lambda f: f.has("ukljuci_siročad"),
         lambda f: (f.add("terapija_u_razvoju"), f.label("Terapija u razvoju"), f.show_in(SECTION_NEW, "high"))),
    Rule("T9m", "Genska, ćelijska ili ciljana biološka terapija: oznaka Inovacija.", "medicine", 20,
         lambda f: f.v("category") in ("gene-cell", "biologics") and (f.has("novo_odobreno") or f.has("uskoro_odobrenje")),
         lambda f: f.label("Inovacija")),

    # --- istraživanja ---
    Rule("I1", "Smjernice, pregled više studija ili sistematski pregled: visoka relevantnost.", "article", 50,
         lambda f: bool({"Practice Guideline", "Guideline", "Meta-Analysis", "Systematic Review"} & set(f.v("types", []))),
         lambda f: (f.add("vrijedan_izvor"), f.show_in(SECTION_KNOWLEDGE, "high"))),
    Rule("I2", "Uporedno ispitivanje (randomizovana studija): srednja relevantnost.", "article", 49,
         lambda f: "Randomized Controlled Trial" in f.v("types", []) and not f.has("vrijedan_izvor"),
         lambda f: f.show_in(SECTION_KNOWLEDGE, "medium")),
    Rule("I4", "Prikaz slučaja iz prakse.", "article", 60,
         lambda f: f.v("is_case_report"),
         lambda f: (f.add("prikaz_slucaja"), f.label("Primjer iz prakse"), f.note(CASE_NOTE),
                    f.show_in(SECTION_PRACTICE, "low"))),
    Rule("I5", "Rad još nije recenziran (preprint).", "article", 60,
         lambda f: f.v("is_preprint"),
         lambda f: (f.add("preprint"), f.label("Nije još recenzirano"), f.show_in(SECTION_KNOWLEDGE, "low"))),
    Rule("I3", "Ostali radovi: niska relevantnost, od najnovijih.", "article", 10,
         lambda f: not f.has("vrijedan_izvor") and not f.has("prikaz_slucaja") and not f.has("preprint")
         and "Randomized Controlled Trial" not in f.v("types", []),
         lambda f: f.show_in(SECTION_KNOWLEDGE, "low")),

    # --- prikaz ---
    Rule("S1", "Aplikacija ne daje medicinske savjete; uz rezultate uvijek stoji napomena.", "any", 1,
         lambda f: True, lambda f: f.add("napomena_nije_savjet"), show=False),
    Rule("U1", "Prikazujemo objašnjenje jednostavnim jezikom; puni stručni kriterijumi su dostupni na klik.",
         "any", 5,
         lambda f: f.v("role") in ("patient", "family"),
         lambda f: f.add("prikaz_jednostavan"), show=False),
    Rule("U2", "Odmah prikazujemo pune kriterijume, fazu i sponzora.", "any", 5,
         lambda f: f.v("role") in ("doctor", "student"),
         lambda f: f.add("prikaz_strucan"), show=False),
]


def rules_for(kind: str) -> list[Rule]:
    return [r for r in RULES if r.applies_to in (kind, "any")]


def rules_catalog() -> list[dict]:
    """Za /api/rules i stranicu „Kako radi"."""
    return [{"id": r.id, "opis": r.opis, "primjenjuje_se_na": r.applies_to, "prioritet": r.priority}
            for r in sorted(RULES, key=lambda r: r.id)]
