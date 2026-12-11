"""Faza 2: za svaku bolest provjeri broj aktivnih studija (countTotal) i da PubMed upit vraća rezultate.
   python -m app.collector.probe_diseases   -> ispisuje tabelu (markdown)
"""
import time
import requests

from ..knowledge.diseases import DISEASES
from ..config import settings

CT = "https://clinicaltrials.gov/api/v2/studies"
PM = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"


def ct_count(cond: str) -> int:
    r = requests.get(CT, params={"query.cond": cond, "filter.overallStatus": "RECRUITING,NOT_YET_RECRUITING",
                                 "pageSize": 1, "countTotal": "true", "format": "json"}, timeout=30)
    r.raise_for_status()
    return r.json().get("totalCount", 0)


def pm_count(query: str) -> int:
    r = requests.get(PM, params={"db": "pubmed", "term": query, "retmode": "json", "retmax": 0,
                                 "tool": "neuresearch", "email": settings.NCBI_EMAIL}, timeout=30)
    r.raise_for_status()
    return int(r.json()["esearchresult"]["count"])


if __name__ == "__main__":
    print("| slug | aktivne studije | PubMed |\n|---|---|---|")
    for d in DISEASES:
        try:
            c, p = ct_count(d["ct_query"]), pm_count(d["pubmed_query"])
        except Exception as e:  # noqa: BLE001
            c, p = f"greška: {e}", "?"
        print(f"| {d['slug']} | {c} | {p} |", flush=True)
        time.sleep(0.4)
