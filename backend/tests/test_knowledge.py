import pytest
from app.knowledge.treatment_categories import categorize, CATEGORIES
from app.knowledge.diseases import DISEASES

# (naziv, tip, očekivana kategorija koja UPADA)
IN = {
    "drugs": ("Levodopa", "DRUG"),
    "biologics": ("Ocrelizumab", "BIOLOGICAL"),
    "gene-cell": ("AAV9 gene therapy", "GENETIC"),
    "neuromodulation": ("Deep brain stimulation", "DEVICE"),
    "procedures": ("Mechanical thrombectomy", "PROCEDURE"),
    "rehab": ("Physiotherapy program", "BEHAVIORAL"),
    "digital": ("Smartphone app for tremor", "BEHAVIORAL"),
    "nutrition": ("Ketogenic diet", "DIETARY_SUPPLEMENT"),
}
# primjer koji NE upada u datu kategoriju
OUT = {
    "drugs": ("MRI scan", "DIAGNOSTIC_TEST"),
    "biologics": ("Levodopa", "DRUG"),
    "gene-cell": ("Ocrelizumab", "BIOLOGICAL"),
    "neuromodulation": ("Levodopa", "DRUG"),
    "procedures": ("Levodopa", "DRUG"),
    "rehab": ("Levodopa", "DRUG"),
    "digital": ("Levodopa", "DRUG"),
    "nutrition": ("Levodopa", "DRUG"),
}


@pytest.mark.parametrize("slug", list(CATEGORIES))
def test_category_matches(slug):
    name, typ = IN[slug]
    assert slug in categorize(name, "", typ)


@pytest.mark.parametrize("slug", list(CATEGORIES))
def test_category_does_not_match(slug):
    name, typ = OUT[slug]
    assert slug not in categorize(name, "", typ)


def test_unknown_device_is_neuromodulation():
    assert categorize("Wearable sensor", "", "DEVICE") == ["neuromodulation"]


def test_other_without_keyword_has_no_category():
    assert categorize("Questionnaire", "", "OTHER") == []


def test_surgery_is_never_in_drugs():
    assert "drugs" not in categorize("Brain surgery", "", "PROCEDURE")


def test_disease_list_is_consistent():
    slugs = [d["slug"] for d in DISEASES]
    assert len(slugs) == len(set(slugs))
    assert all(d["wiki_title"] and d["ct_query"] and d["pubmed_query"] for d in DISEASES)
    # bolesti izbačene jer imaju manje od 10 aktivnih studija
    assert not {"lennox-gastaut", "angelman", "mld", "cln2"} & set(slugs)
