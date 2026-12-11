"""Kategorije liječenja. Stavka (intervencija ili lijek) dobija kategorije prema ključnim
riječima u nazivu i opisu, pa tek onda prema tipu iz ClinicalTrials.gov (tip često nije precizan)."""
import re

# slug -> opis (UI). `types` su tipovi iz API-ja, `keywords` engleske ključne riječi (cijela riječ ili fraza).
CATEGORIES = {
    "drugs": {"name_me": "Lijekovi", "hint_me": "Tablete, injekcije i infuzije",
              "badge_me": "Lijek", "types": ["DRUG", "COMBINATION_PRODUCT"], "keywords": []},
    "biologics": {"name_me": "Ciljani biološki lijekovi",
                  "hint_me": "Antitijela koja djeluju direktno na uzrok bolesti ili na imuni sistem",
                  "badge_me": "Biološki lijek", "types": ["BIOLOGICAL"],
                  "keywords": ["antibody", "immunoglobulin", "ivig"]},
    "gene-cell": {"name_me": "Genske i ćelijske terapije",
                  "hint_me": "Liječenje koje ispravlja ili „utišava“ gen, ili koristi ćelije",
                  "badge_me": "Genska terapija", "types": ["GENETIC"],
                  "keywords": ["gene therapy", "aav", "antisense", "oligonucleotide", "sirna", "rnai",
                               "gene editing", "crispr", "cell therapy", "stem cell"]},
    "neuromodulation": {"name_me": "Stimulacija mozga i nerava",
                        "hint_me": "Uređaji koji impulsima ili ultrazvukom utiču na rad nervnog sistema",
                        "badge_me": "Stimulacija", "types": ["DEVICE"],
                        "keywords": ["stimulation", "neuromodulation", "dbs", "tms", "tdcs", "vagus nerve",
                                     "focused ultrasound"]},
    "procedures": {"name_me": "Procedure i zahvati",
                   "hint_me": "Postupci u bolnici, npr. ugradnja stimulatora ili uklanjanje krvnog ugruška",
                   "badge_me": "Zahvat", "types": ["PROCEDURE", "RADIATION"],
                   "keywords": ["thrombectomy", "plasma exchange", "plasmapheresis", "surgery", "implantation"]},
    "rehab": {"name_me": "Rehabilitacija i vježbe", "hint_me": "Fizikalna, govorna i kognitivna terapija",
              "badge_me": "Rehabilitacija", "types": ["BEHAVIORAL"],
              "keywords": ["rehabilitation", "physiotherapy", "physical therapy", "exercise",
                           "speech therapy", "cognitive training"]},
    "digital": {"name_me": "Digitalne terapije",
                "hint_me": "Aplikacije, video-igre i virtuelna stvarnost kao dio liječenja",
                "badge_me": "Digitalna terapija", "types": [],
                "keywords": ["app", "smartphone", "digital", "virtual reality", "vr", "video game",
                             "software", "telemedicine"]},
    "nutrition": {"name_me": "Ishrana i dodaci", "hint_me": "Posebna ishrana i dodaci ishrani",
                  "badge_me": "Ishrana", "types": ["DIETARY_SUPPLEMENT"],
                  "keywords": ["diet", "ketogenic", "supplement", "vitamin"]},
}

PROCEDURE_NOTE_ME = "Zahvat se izvodi u bolnici; o tome da li je pogodan za vas odlučuje ljekar."

# Redoslijed provjere ključnih riječi; "digital" ide prvi jer aplikacija može biti DEVICE/BEHAVIORAL/OTHER.
_ORDER = ["digital", "gene-cell", "neuromodulation", "procedures", "rehab", "nutrition", "biologics"]


def _has_word(text: str, phrase: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text) is not None


def _is_mab(text: str) -> bool:
    """Naziv koji završava na „mab“ (npr. ocrelizumab -> ...zumab, natalizumab)."""
    return re.search(r"[a-z]{3,}mab(?![a-z])", text) is not None


def categorize(name: str, description: str = "", type_: str = "") -> list[str]:
    """Vraća listu slugova kategorija (prazna lista = nije terapija, npr. dijagnostika)."""
    text = f"{name} {description}".lower()
    found: list[str] = []
    # 1) ključne riječi imaju prednost nad tipom
    for slug in _ORDER:
        if any(_has_word(text, k) for k in CATEGORIES[slug]["keywords"]):
            found.append(slug)
    if _is_mab(text) and "biologics" not in found:
        found.append("biologics")
    # 2) tip iz API-ja, samo ako ključne riječi ništa nisu pogodile
    if not found:
        for slug, c in CATEGORIES.items():
            if type_ in c["types"]:
                found.append(slug)
        if not found and type_ == "DEVICE":
            found.append("neuromodulation")
    return found
