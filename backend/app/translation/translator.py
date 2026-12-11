"""Mašinski prevod slobodnog teksta (naslovi, opisi, sažeci). Radi u sakupljaču, nikad pri zahtjevu korisnika.

Crnogorski ne podržava nijedan servis, pa se prevodi na bosanski (bs), a zatim se rječnikom zamijene
ključni pojmovi. Prevod se keširá po SHA-256 originalnog teksta; mjesečni limit karaktera je podesiv.
TRANSLATION_PROVIDER = google | deepl | none (sa `none` aplikacija prikazuje engleski original)."""
import hashlib
import logging
import re
from datetime import datetime

import requests
from sqlalchemy.orm import Session

from ..config import settings
from ..models import Translation, TranslationUsage, Study, Medicine, Article

log = logging.getLogger("neuresearch.translate")

# Bosanski -> crnogorski (ijekavica) za najčešće medicinske pojmove.
CNR_FIXES = [
    (r"\bliječnik", "ljekar"), (r"\bliječnika", "ljekara"), (r"\bdoktor", "ljekar"),
    (r"\bbolesnik", "pacijent"), (r"\bkliničko ispitivanje", "klinička studija"),
    (r"\bkliničkog ispitivanja", "kliničke studije"), (r"\blijek\b", "lijek"),
]


def source_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def postprocess(text: str) -> str:
    for pattern, repl in CNR_FIXES:
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
    return text


def _call_provider(text: str) -> str:
    """Jedan poziv ka provajderu; baca izuzetak ako ne uspije."""
    lang = settings.TRANSLATION_TARGET_LANG
    if settings.TRANSLATION_PROVIDER == "google":
        r = requests.post("https://translation.googleapis.com/language/translate/v2",
                          params={"key": settings.GOOGLE_TRANSLATE_API_KEY},
                          data={"q": text, "source": "en", "target": lang, "format": "text"}, timeout=30)
        r.raise_for_status()
        return r.json()["data"]["translations"][0]["translatedText"]
    if settings.TRANSLATION_PROVIDER == "deepl":
        r = requests.post("https://api-free.deepl.com/v2/translate",
                          headers={"Authorization": f"DeepL-Auth-Key {settings.DEEPL_API_KEY}"},
                          data={"text": text, "source_lang": "EN", "target_lang": lang.upper()}, timeout=30)
        r.raise_for_status()
        return r.json()["translations"][0]["text"]
    raise RuntimeError("Prevod nije uključen")


def get_translation(db: Session, text: str) -> str | None:
    """Keširan prevod ili None (API tada prikazuje original uz poruku „Prevod trenutno nije dostupan“)."""
    if not text:
        return None
    row = db.query(Translation).filter_by(source_hash=source_hash(text),
                                          target_lang=settings.TRANSLATION_TARGET_LANG).first()
    return row.translated_text if row else None


def _usage_row(db: Session) -> TranslationUsage:
    month = datetime.utcnow().strftime("%Y-%m")
    row = db.get(TranslationUsage, month)
    if row is None:
        row = TranslationUsage(month=month, characters_used=0)
        db.add(row)
        db.flush()
    return row


def translate(db: Session, text: str, caller=_call_provider) -> str | None:
    """Prevodi samo ako prevoda nema u kešu i ako mjesečni limit nije potrošen."""
    if not text or settings.TRANSLATION_PROVIDER == "none":
        return get_translation(db, text)
    cached = get_translation(db, text)
    if cached is not None:
        return cached
    usage = _usage_row(db)
    if usage.characters_used + len(text) > settings.TRANSLATION_MONTHLY_CHAR_LIMIT:
        log.warning("Mjesečni limit prevoda je potrošen.")
        return None
    out = postprocess(caller(text))
    usage.characters_used += len(text)
    db.add(Translation(source_hash=source_hash(text), target_lang=settings.TRANSLATION_TARGET_LANG,
                       translated_text=out, provider=settings.TRANSLATION_PROVIDER))
    db.commit()
    return out


def _priority_texts(db: Session):
    """Redoslijed: (1) naslovi aktivnih studija, (2) indikacije novih lijekova, (3) naslovi radova,
    (4) kratki opisi studija, (5) sažeci radova."""
    yield from (s.title for s in db.query(Study).filter(Study.status.in_(("RECRUITING", "NOT_YET_RECRUITING", "AVAILABLE"))))
    yield from (m.indication for m in db.query(Medicine))
    yield from (a.title for a in db.query(Article))
    yield from (s.summary for s in db.query(Study).filter(Study.status.in_(("RECRUITING", "NOT_YET_RECRUITING", "AVAILABLE"))))
    yield from (a.abstract for a in db.query(Article))


def translate_pending(db: Session, caller=_call_provider, max_items: int = 100000) -> int:
    """Prevodi samo tekstove kojih nema u kešu, po prioritetu, do limita. Vraća broj novih prevoda."""
    if settings.TRANSLATION_PROVIDER == "none":
        return 0
    done = 0
    for text in _priority_texts(db):
        if not text or get_translation(db, text) is not None:
            continue
        if translate(db, text[:4500], caller) is None:
            break  # limit potrošen ili greška
        done += 1
        if done >= max_items:
            break
    return done
