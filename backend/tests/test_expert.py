"""Za svako pravilo: bar jedan slučaj kad se aktivira i jedan kad se ne aktivira (izmišljeni profili)."""
from datetime import date

from app.expert.engine import forward_chain
from app.expert.facts import Facts
from app.knowledge.rules import RULES, rules_for, area_countries

TODAY = date(2026, 12, 11)


def run(kind, **values):
    f = Facts(values={"today": TODAY, "area_list": None, "kind": kind, **values})
    fired = forward_chain(rules_for(kind), f)
    return f, {r.id for r in fired}


def study(**kw):
    base = dict(status="RECRUITING", phases=["PHASE3"], study_type="INTERVENTIONAL", title="Trial", summary="",
                min_age_years=18, max_age_years=65, study_sex="ALL", healthy_volunteers=False,
                eligibility="patients with diagnosis", countries=["Montenegro"], categories=["drugs"],
                intervention_types=["DRUG"], age=40, sex="FEMALE", role="patient",
                area_list=["Montenegro"], area="me")
    base.update(kw)
    return run("study", **base)


# --- K1-K4 ---
def test_K1_rare_and_not():
    assert "K1" in run("user", disease_frequency="rijetka")[1]
    assert "K1" not in run("user", disease_frequency="česta")[1]


def test_K2_rare_without_area_goes_world():
    f, ids = run("user", disease_frequency="rijetka", area=None)
    assert "K2" in ids and f.v("area") == "world" and f.v("area_list") is None
    assert "K2" not in run("user", disease_frequency="rijetka", area="me")[1]


def test_K3_orphans_for_rare_only():
    assert run("user", disease_frequency="rijetka")[0].has("ukljuci_siročad")
    assert not run("user", disease_frequency="česta")[0].has("ukljuci_siročad")


def test_K4_common_without_area_goes_europe():
    f, ids = run("user", disease_frequency="česta", area=None)
    assert "K4" in ids and f.v("area") == "europe"
    assert "K4" not in run("user", disease_frequency="česta", area="me")[1]


# --- P1-P8 ---
def test_P1_age():
    assert "P1" in study(age=40)[1] and "P1" not in study(age=10)[1]
    assert "P1x" in study(age=10)[1]


def test_P2_sex():
    assert "P2" in study(sex="FEMALE", study_sex="FEMALE")[1]
    assert "P2" not in study(sex="MALE", study_sex="FEMALE")[1] and "P2x" in study(sex="MALE", study_sex="FEMALE")[1]


def test_P3_location():
    assert "P3" in study()[1]
    assert "P3" not in study(countries=["France"])[1]


def test_P4_possible_study_visible_in_participation():
    f, ids = study()
    assert "P4" in ids and f.sections.get("participation") == 3
    assert "P4" not in study(age=10)[1]


def test_P5_hides_when_age_or_sex_do_not_match():
    f, ids = study(age=10)
    assert "P5" in ids and "participation" in f.hidden_in and "participation" not in f.sections
    assert "P5" not in study()[1]


def test_P6_missing_age_or_sex_adds_note_and_does_not_check():
    f, ids = study(age=None, sex=None)
    assert "P6" in ids and "P4" in ids
    assert any("Unesite starost i pol" in n for n in f.notes)
    assert "P6" not in study()[1]


def test_P7_healthy_volunteers_only():
    f, ids = study(healthy_volunteers=True, eligibility="healthy adults only")
    assert "P7" in ids and "participation" in f.hidden_in
    assert "P7" not in study(healthy_volunteers=True, eligibility="patients with diagnosis of X")[1]


def test_P8_subtype():
    f, ids = study(subtype_keywords=["relapsing"], all_subtype_keywords=["relapsing", "primary progressive"],
                   title="Relapsing MS study")
    assert "P8a" in ids and f.bonus == 1
    f2, ids2 = study(subtype_keywords=["relapsing"], all_subtype_keywords=["relapsing", "primary progressive"],
                     title="General MS study")
    assert "P8a" not in ids2 and "P8b" in ids2 and f2.sections["participation"] == 2   # ne isključuje se


# --- T ---
def test_T2_late_phase_investigational():
    f, ids = study()
    assert "T2" in ids and f.sections.get("investigational") == 2
    assert "T2" not in study(phases=["PHASE1"])[1]


def test_T3_genetic_label():
    f, ids = study(intervention_types=["GENETIC"], categories=["gene-cell"])
    assert "T3" in ids and "Genska terapija" in f.labels
    assert "T3" not in study()[1]


def test_T5_procedure_note_and_no_category_hidden_from_treatment():
    f, ids = study(categories=["procedures"], intervention_types=["PROCEDURE"])
    assert "T5" in ids and any("ljekar" in n for n in f.notes)
    f2, ids2 = study(categories=[], intervention_types=["DIAGNOSTIC_TEST"])
    assert "T5n" in ids2 and "investigational" in f2.hidden_in and "T5" not in ids2
    assert "T5" not in study()[1]


def test_T8_only_selected_categories():
    f, ids = study(categories_selected=["rehab"])
    assert "T8" in ids and "participation" in f.hidden_in
    assert "T8" not in study(categories_selected=["drugs"])[1]
    assert "T8" not in study(categories_selected=None)[1]


def test_T9_innovation():
    f, ids = study(categories=["gene-cell"], phases=["PHASE3"])
    assert "T9" in ids and "Inovacija" in f.labels
    assert "T9" not in study()[1]


def test_T1_recently_approved():
    ok = run("medicine", status="Authorised", decision_date="2026-06-25", category="drugs", categories=["drugs"])
    assert "T1" in ok[1] and ok[0].sections["new_approved"] == 3
    old = run("medicine", status="Authorised", decision_date="2020-06-25", category="drugs", categories=["drugs"])
    assert "T1" not in old[1]


def test_T7_positive_opinion():
    f, ids = run("medicine", status="Opinion (positive)", decision_date="", category="biologics", categories=["biologics"])
    assert "T7" in ids and "Uskoro moguće odobrenje u EU" in f.labels
    assert "T7" not in run("medicine", status="Authorised", decision_date="", category="drugs", categories=["drugs"])[1]


def test_T4_orphan_only_when_rare():
    f, ids = run("orphan", categories=[], **{})
    assert "T4" not in ids
    f2 = Facts(values={"today": TODAY, "kind": "orphan", "categories": []}, flags={"ukljuci_siročad"})
    assert "T4" in {r.id for r in forward_chain(rules_for("orphan"), f2)}


# --- E1/E2 ---
def ea(**kw):
    return study(study_type="EXPANDED_ACCESS", status="AVAILABLE", phases=[], countries=[], **kw)


def test_E1_E2_available_early_access():
    f, ids = ea()
    assert {"E1", "E2"} <= ids and "Dostupno prije odobrenja" in f.labels
    assert any("još nije odobren" in n for n in f.notes)
    assert f.sections.get("investigational") == 2


def test_E1_not_for_unavailable_or_wrong_age():
    assert "E1" not in study(study_type="EXPANDED_ACCESS", status="NO_LONGER_AVAILABLE", phases=[], countries=[])[1]
    assert "E1" not in ea(age=10)[1]


# --- I ---
def art(types=(), **kw):
    return run("article", types=list(types), is_case_report=False, is_preprint=False, **kw)


def test_I1_guideline_high():
    f, ids = art(["Meta-Analysis"])
    assert "I1" in ids and f.sections["knowledge"] == 3 and "I3" not in ids
    assert "I1" not in art(["Journal Article"])[1]


def test_I2_rct_medium():
    f, ids = art(["Randomized Controlled Trial"])
    assert "I2" in ids and f.sections["knowledge"] == 2
    assert "I2" not in art([])[1]


def test_I3_other_low():
    f, ids = art(["Journal Article"])
    assert "I3" in ids and f.sections["knowledge"] == 1


def test_I4_case_report():
    f, ids = run("article", types=["Case Reports"], is_case_report=True, is_preprint=False)
    assert "I4" in ids and f.sections == {"practice": 1} and any("nije opšti dokaz" in n for n in f.notes)
    assert "I4" not in art([])[1]


def test_I5_preprint():
    f, ids = run("article", types=[], is_case_report=False, is_preprint=True)
    assert "I5" in ids and "Nije još recenzirano" in f.labels and "I3" not in ids
    assert "I5" not in art([])[1]


# --- U / S ---
def test_U1_U2_by_role():
    assert "U1" in study(role="patient")[1] and "U2" not in study(role="patient")[1]
    assert "U2" in study(role="doctor")[1] and "U1" not in study(role="doctor")[1]


def test_S1_always():
    assert "S1" in art([])[1]


def test_forward_chaining_fires_each_rule_once_and_chains():
    f, ids = study()
    assert "P4" in ids                      # P4 čeka P1, P2, P3 (ulančavanje)
    fired = forward_chain(rules_for("study"), Facts(values=f.values))
    assert len([r.id for r in fired]) == len({r.id for r in fired})


def test_all_rules_have_descriptions_and_unique_ids():
    ids = [r.id for r in RULES]
    assert len(ids) == len(set(ids)) and all(r.opis for r in RULES)


def test_area_countries():
    assert area_countries("me", None) == ["Montenegro"]
    assert area_countries("world", None) is None
    assert area_countries("europe", "France") == ["France"]


def test_keywords_filter_matches_all_words_in_original_or_translation():
    from app.expert.recommend import _passes_filters
    item = {"kind": "study", "title": {"text": "Genska terapija", "original": "Gene therapy for SMA"}, "extra": "AAV9 vector"}
    today = date(2026, 12, 11)
    assert _passes_filters(item, {"keywords": "gene aav9"}, today)
    assert _passes_filters(item, {"keywords": "GENSKA"}, today)
    assert not _passes_filters(item, {"keywords": "gene ketogenic"}, today)
    assert _passes_filters(item, {}, today)
