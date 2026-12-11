"""Povlači po jedan uzorak iz oba API-ja i snima u backend/samples/.
Pokretanje: python -m app.collector.fetch_samples
"""
import json
from pathlib import Path

from . import http

SAMPLES = Path(__file__).resolve().parents[2] / "samples"
SAMPLES.mkdir(parents=True, exist_ok=True)


def fetch_clinicaltrials():
    url = "https://clinicaltrials.gov/api/v2/studies"
    params = {
        "query.cond": "Parkinson Disease",
        "filter.overallStatus": "RECRUITING,NOT_YET_RECRUITING",
        "pageSize": 5,
        "countTotal": "true",
        "format": "json",
    }
    r = http.get(url, params=params)
    data = r.json()
    (SAMPLES / "ct_parkinson.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"ClinicalTrials: {len(data.get('studies', []))} studija, total={data.get('totalCount')}")


def fetch_pubmed():
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    common = {"tool": "neuresearch", "email": "stevanperovic06@gmail.com"}

    r = http.get(base + "esearch.fcgi", params={
        **common,
        "db": "pubmed",
        "term": '"Parkinson Disease"[MeSH] AND ("last 1 year"[dp])',
        "sort": "pub_date",
        "retmax": 5,
        "retmode": "json",
    })
    esearch = r.json()
    (SAMPLES / "pubmed_esearch.json").write_text(
        json.dumps(esearch, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    ids = esearch.get("esearchresult", {}).get("idlist", [])
    print(f"PubMed esearch: {len(ids)} PMID-a")
    if not ids:
        return

    r = http.get(base + "esummary.fcgi", params={
        **common, "db": "pubmed", "id": ",".join(ids), "retmode": "json",
    })
    (SAMPLES / "pubmed_esummary.json").write_text(
        json.dumps(r.json(), indent=2, ensure_ascii=False), encoding="utf-8"
    )

    r = http.get(base + "efetch.fcgi", params={
        **common, "db": "pubmed", "id": ",".join(ids),
        "rettype": "abstract", "retmode": "xml",
    })
    (SAMPLES / "pubmed_efetch.xml").write_text(r.text, encoding="utf-8")
    print("PubMed esummary + efetch snimljeni")


if __name__ == "__main__":
    fetch_clinicaltrials()
    fetch_pubmed()
    print(f"Uzorci su u: {SAMPLES}")
