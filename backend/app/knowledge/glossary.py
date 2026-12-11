"""Rječnik: strukturirana polja se prevode ovdje, bez spoljnog servisa (100% tačno, radi bez interneta)."""

STATUS = {
    "RECRUITING": "Prima učesnike", "NOT_YET_RECRUITING": "Uskoro počinje",
    "ACTIVE_NOT_RECRUITING": "U toku, ne prima nove učesnike", "COMPLETED": "Završeno",
    "ENROLLING_BY_INVITATION": "Prima učesnike po pozivu", "SUSPENDED": "Obustavljeno privremeno",
    "TERMINATED": "Prekinuto", "WITHDRAWN": "Povučeno", "UNKNOWN": "Nepoznato",
    "AVAILABLE": "Dostupno prije odobrenja",
}
PHASE = {
    "EARLY_PHASE1": "Rani počeci (faza 1)", "PHASE1": "Rani počeci (faza 1)",
    "PHASE2": "Provjera djelovanja (faza 2)", "PHASE3": "Velika ispitivanja (faza 3)",
    "PHASE4": "Nakon odobrenja (faza 4)", "NA": "Nije primjenjivo",
}
SEX = {"ALL": "Svi", "MALE": "Muškarci", "FEMALE": "Žene"}
INTERVENTION_TYPE = {
    "DRUG": "Lijek", "BIOLOGICAL": "Biološki lijek", "GENETIC": "Genska terapija", "DEVICE": "Uređaj",
    "PROCEDURE": "Zahvat", "RADIATION": "Zračenje", "BEHAVIORAL": "Rehabilitacija ili vježbe",
    "DIETARY_SUPPLEMENT": "Dodatak ishrani", "COMBINATION_PRODUCT": "Kombinovani proizvod",
    "DIAGNOSTIC_TEST": "Dijagnostički test", "OTHER": "Ostalo",
}
COUNTRY = {
    "Montenegro": "Crna Gora", "Serbia": "Srbija", "Croatia": "Hrvatska",
    "Bosnia and Herzegovina": "Bosna i Hercegovina", "Slovenia": "Slovenija",
    "North Macedonia": "Sjeverna Makedonija", "Albania": "Albanija", "Kosovo": "Kosovo",
    "Germany": "Njemačka", "France": "Francuska", "Italy": "Italija", "Spain": "Španija",
    "United Kingdom": "Ujedinjeno Kraljevstvo", "United States": "Sjedinjene Američke Države",
    "Netherlands": "Holandija", "Belgium": "Belgija", "Austria": "Austrija", "Switzerland": "Švicarska",
    "Poland": "Poljska", "Hungary": "Mađarska", "Czechia": "Češka", "Greece": "Grčka",
    "Sweden": "Švedska", "Denmark": "Danska", "Norway": "Norveška", "Finland": "Finska",
    "Canada": "Kanada", "China": "Kina", "Japan": "Japan", "Australia": "Australija",
    "Turkey": "Turska", "Romania": "Rumunija", "Bulgaria": "Bugarska", "Portugal": "Portugal",
    "Ireland": "Irska", "Israel": "Izrael", "Brazil": "Brazil", "India": "Indija", "Korea, Republic of": "Južna Koreja",
}
ARTICLE_TYPE = {
    "guideline": "Preporuke stručnjaka", "meta-analysis": "Pregled više studija",
    "systematic-review": "Sistematski pregled", "rct": "Uporedno ispitivanje (randomizovana studija)",
    "case-report": "Primjer iz prakse", "preprint": "Rad prije recenzije", "other": "Naučni rad",
}
RELEVANCE = {"high": "Visoka", "medium": "Srednja", "low": "Niska"}

# Kratka objašnjenja uz filtere i oznake.
HINTS = {
    "phase": "Faze pokazuju koliko je ispitivanje odmaklo, od prvih provjera bezbjednosti (faza 1) do velikih ispitivanja (faza 3).",
    "recruiting": "„Prima učesnike“ znači da studija trenutno traži ljude koji žele da učestvuju.",
    "randomized": "Uporedno ispitivanje: učesnici se nasumično dijele u grupe da bi se poredilo liječenje.",
    "orphan": "Lijek za rijetku bolest (tzv. lijek siroče) ima poseban status u Evropskoj uniji.",
    "biologic": "Biološki lijek se pravi od živih ćelija ili iz njih, npr. antitijela.",
    "gene": "Genska terapija ispravlja ili „utišava“ gen koji uzrokuje bolest.",
    "early_access": "Dostupno prije odobrenja: lijek još nije odobren, ali se u posebnim slučajevima može dobiti.",
}


def tr(mapping: dict, key: str, default: str = "nije navedeno") -> str:
    """Prevod ključa; ako ga nema, vraća podrazumijevanu vrijednost (nikad ne izmišljamo)."""
    return mapping.get(key, default)
