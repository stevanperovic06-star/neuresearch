"""Rezerva: puni bazu iz snimljenih uzoraka u backend/samples/ (bez interneta).
   python -m app.seed_demo
"""
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from .db import SessionLocal, init_db
from .models import Disease, Article
from .collector import clinicaltrials, pubmed

SAMPLES = Path(__file__).resolve().parents[1] / "samples"


def main() -> None:
    init_db()
    with SessionLocal() as db:
        d = db.query(Disease).filter_by(slug="parkinson").one()

        ct = json.loads((SAMPLES / "ct_parkinson.json").read_text(encoding="utf-8"))
        n_studies = 0
        for s in ct.get("studies", []):
            data = clinicaltrials._parse_full(s)
            if data["nct_id"]:
                clinicaltrials._upsert_study(db, d, data)
                n_studies += 1

        summary = json.loads((SAMPLES / "pubmed_esummary.json").read_text(encoding="utf-8"))["result"]
        root = ET.fromstring((SAMPLES / "pubmed_efetch.xml").read_text(encoding="utf-8"))
        abstracts = {}
        for art in root.findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID") or ""
            abstracts[pmid] = "\n\n".join(t.text or "" for t in art.findall(".//Abstract/AbstractText")).strip()
        n_articles = 0
        for uid, rec in summary.items():
            if not isinstance(rec, dict):
                continue
            data = pubmed._parse_summary(uid, rec)
            data.update(disease_id=d.id, abstract=abstracts.get(uid, ""))
            if db.get(Article, uid) is None:
                db.add(Article(**data))
                n_articles += 1
        db.commit()
    print(f"Upisano: {n_studies} studija, {n_articles} radova (demo podaci).")


if __name__ == "__main__":
    main()
