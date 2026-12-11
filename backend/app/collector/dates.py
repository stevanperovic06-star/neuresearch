"""Normalizacija datuma: izvori daju '2026', '2026-03', '2026-03-15', '2026 Mar 15', '15/03/2026'."""
import re
from datetime import date

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def normalize_date(text: str | None) -> str:
    """Vraća 'YYYY-MM-DD' (nepoznat mjesec/dan = 01) ili '' ako se ne može pročitati."""
    t = (text or "").strip()
    if not t:
        return ""
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", t)          # EMA: dd/mm/yyyy
    if m:
        return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    m = re.match(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", t)       # ISO ili samo godina
    if m and (m[2] or re.fullmatch(r"\d{4}", t)):
        return f"{m[1]}-{int(m[2] or 1):02d}-{int(m[3] or 1):02d}"
    m = re.match(r"(\d{4})\s+([A-Za-z]{3})[a-z]*(?:\s+(\d{1,2}))?", t)  # PubMed: 2026 Mar 15
    if m and m[2].lower() in MONTHS:
        return f"{m[1]}-{MONTHS[m[2].lower()]:02d}-{int(m[3] or 1):02d}"
    m = re.match(r"(\d{4})", t)
    return f"{m[1]}-01-01" if m else ""


def year_of(text: str | None) -> int | None:
    d = normalize_date(text)
    return int(d[:4]) if d else None


def parse_age_years(text: str | None) -> float | None:
    """'18 Years' -> 18.0, '6 Months' -> 0.5; bez vrijednosti granica ne postoji (None)."""
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*(year|month|week|day)", (text or "").lower())
    if not m:
        return None
    n, unit = float(m[1]), m[2]
    return round(n / {"year": 1, "month": 12, "week": 52, "day": 365}[unit], 3)


def today() -> date:
    return date.today()
