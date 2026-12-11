import json
from pathlib import Path

from app.collector.dates import normalize_date, parse_age_years, year_of
from app.collector.clinicaltrials import parse_study
from app.collector.pubmed import parse_summary
from app.collector.ema import parse_medicine, matches

SAMPLES = Path(__file__).resolve().parents[1] / "samples"


def test_normalize_date_forms():
    assert normalize_date("2026") == "2026-01-01"
    assert normalize_date("2026-03") == "2026-03-01"
    assert normalize_date("2026-03-15") == "2026-03-15"
    assert normalize_date("2026 Mar 15") == "2026-03-15"
    assert normalize_date("2026 Mar") == "2026-03-01"
    assert normalize_date("25/06/2026") == "2026-06-25"
    assert normalize_date("") == "" and normalize_date(None) == ""
    assert year_of("2026-03") == 2026


def test_age_parsing():
    assert parse_age_years("18 Years") == 18
    assert parse_age_years("6 Months") == 0.5
    assert parse_age_years(None) is None
    assert parse_age_years("N/A") is None


def test_parse_expanded_access_sample():
    study = json.loads((SAMPLES / "ct_expanded_access_alzheimer.json").read_text(encoding="utf-8"))["studies"][0]
    d = parse_study(study)
    assert d["nct_id"] == "NCT05959239"
    assert d["study_type"] == "EXPANDED_ACCESS" and d["expanded_access_status"] == "AVAILABLE"
    assert d["interventions"][0]["category"] == "drugs"
    assert d["locations"] == []  # nedostajuća polja ne smiju rušiti parser


def test_parse_study_with_missing_fields():
    d = parse_study({"protocolSection": {"identificationModule": {"nctId": "NCT0"}}})
    assert d["phases"] == [] and d["min_age_years"] is None and d["start_year"] is None


def test_parse_pubmed_sample():
    res = json.loads((SAMPLES / "pubmed_esummary.json").read_text(encoding="utf-8"))["result"]
    uid = res["uids"][0]
    a = parse_summary(uid, res[uid])
    assert a["pmid"] == uid and a["url"].endswith(f"/{uid}/")
    assert len(a["pub_date"]) == 10 and isinstance(a["publication_types"], list)


def test_case_report_flag():
    rec = {"title": "x", "pubtype": ["Case Reports", "Journal Article"], "pubdate": "2026 Jan"}
    assert parse_summary("1", rec)["is_case_report"] is True
    assert parse_summary("2", {"pubtype": ["Journal Article"]})["is_case_report"] is False


def test_parse_ema_sample_and_positive_opinion():
    data = json.loads((SAMPLES / "ema_medicines.json").read_text(encoding="utf-8"))["data"]
    m = parse_medicine(data[0])
    assert m["ema_id"].startswith("EMEA/H/C/") and "&nbsp;" not in m["indication"]
    rec = dict(data[0], medicine_status="Opinion", opinion_status="Positive")
    assert parse_medicine(rec)["status"] == "Opinion (positive)"


def test_ema_keyword_match_is_whole_word():
    assert matches("Treatment of CIDP in adults", ["cidp"])
    assert not matches("acidpro something", ["cidp"])


def test_decision_date_is_first_authorisation_not_latest_procedure():
    rec = {"ema_product_number": "EMEA/H/C/1", "marketing_authorisation_date": "18/12/2020",
           "european_commission_decision_date": "08/10/2026"}
    assert parse_medicine(rec)["decision_date"] == "2020-12-18"
