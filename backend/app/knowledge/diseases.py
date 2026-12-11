"""Baza znanja: bolesti koje sistem prati. Nova bolest se dodaje samo ovdje.

Polje `frequency` je SAMO interno (pravila K1-K4); korisniku se nikad ne prikazuje.
"""

RARE, COMMON = "rijetka", "česta"


def _d(slug, name_me, category_me, frequency, ct_query, pubmed_query, wiki_title,
       synonyms=None, subtypes=None):
    return {
        "slug": slug, "name_me": name_me, "category_me": category_me, "frequency": frequency,
        "ct_query": ct_query, "pubmed_query": pubmed_query, "wiki_title": wiki_title,
        # Sinonimi i ključne riječi za EMA podatke (engleski, mala slova).
        "synonyms": synonyms or [ct_query],
        "ema_keywords": sorted({s.lower() for s in (synonyms or [ct_query])} | {ct_query.lower()}),
        "subtypes": subtypes or [],
    }


def _st(name_me, *keywords):
    return {"name_me": name_me, "keywords": list(keywords)}


NEURODEG = "Neurodegenerativne bolesti"
AUTOIMMUNE = "Autoimune i demijelinizacione bolesti"
NEUROMUSC = "Neuromišićne bolesti"
PERIPH = "Periferne neuropatije"
ATAXIA = "Nasljedne ataksije"
NEURODEV = "Genetski neurorazvojni sindromi"
LEUKO = "Leukodistrofije"

DISEASES = [
    _d("alzheimer", "Alchajmerova bolest", NEURODEG, COMMON, "Alzheimer Disease",
       '"Alzheimer Disease"[MeSH]', "Alzheimer's disease", ["Alzheimer's disease", "Alzheimer disease"],
       [_st("blago kognitivno oštećenje / rana faza", "mild cognitive impairment", "prodromal", "early"),
        _st("umjerena i teška faza", "moderate", "severe")]),
    _d("parkinson", "Parkinsonova bolest", NEURODEG, COMMON, "Parkinson Disease",
       '"Parkinson Disease"[MeSH]', "Parkinson's disease", ["Parkinson's disease", "Parkinson disease"]),
    _d("als", "Amiotrofična lateralna skleroza (ALS)", NEURODEG, RARE, "Amyotrophic Lateral Sclerosis",
       '"Amyotrophic Lateral Sclerosis"[MeSH]', "Amyotrophic lateral sclerosis",
       ["amyotrophic lateral sclerosis", "motor neurone disease"]),
    _d("huntington", "Hantingtonova bolest", NEURODEG, RARE, "Huntington Disease",
       '"Huntington Disease"[MeSH]', "Huntington's disease", ["Huntington's disease", "Huntington disease"]),
    _d("multiple-sclerosis", "Multipla skleroza", AUTOIMMUNE, COMMON, "Multiple Sclerosis",
       '"Multiple Sclerosis"[MeSH]', "Multiple sclerosis", ["multiple sclerosis"],
       [_st("relapsno-remitentna", "relapsing"), _st("sekundarno progresivna", "secondary progressive"),
        _st("primarno progresivna", "primary progressive")]),
    _d("nmosd", "Neuromijelitis optika (NMOSD)", AUTOIMMUNE, RARE, "Neuromyelitis Optica",
       '"Neuromyelitis Optica"[MeSH]', "Neuromyelitis optica", ["neuromyelitis optica", "NMOSD"]),
    _d("myasthenia-gravis", "Mijastenija gravis", NEUROMUSC, RARE, "Myasthenia Gravis",
       '"Myasthenia Gravis"[MeSH]', "Myasthenia gravis", ["myasthenia gravis"]),
    _d("sma", "Spinalna mišićna atrofija (SMA)", NEUROMUSC, RARE, "Spinal Muscular Atrophy",
       '"Muscular Atrophy, Spinal"[MeSH]', "Spinal muscular atrophy", ["spinal muscular atrophy"],
       [_st("tip 1", "type 1"), _st("tip 2", "type 2"), _st("tip 3", "type 3")]),
    _d("duchenne", "Dišenova mišićna distrofija", NEUROMUSC, RARE, "Duchenne Muscular Dystrophy",
       '"Muscular Dystrophy, Duchenne"[MeSH]', "Duchenne muscular dystrophy", ["Duchenne muscular dystrophy"]),
    _d("epilepsy", "Epilepsija", "Epilepsije", COMMON, "Epilepsy",
       '"Epilepsy"[MeSH]', "Epilepsy", ["epilepsy", "seizures"],
       [_st("žarišna", "focal"), _st("generalizovana", "generalized"),
        _st("otporna na lijekove", "drug-resistant", "refractory")]),
    _d("dravet", "Dravetov sindrom", "Epilepsije", RARE, "Dravet Syndrome",
       '"Dravet syndrome"[tiab]', "Dravet syndrome", ["Dravet syndrome"]),
    _d("stroke", "Moždani udar", "Cerebrovaskularne bolesti", COMMON, "Stroke",
       '"Stroke"[MeSH]', "Stroke", ["stroke", "ischaemic stroke", "ischemic stroke"],
       [_st("akutna faza", "acute"), _st("oporavak i rehabilitacija", "rehabilitation", "chronic", "recovery")]),
    _d("migraine", "Migrena", "Glavobolje", COMMON, "Migraine Disorders",
       '"Migraine Disorders"[MeSH]', "Migraine", ["migraine"],
       [_st("epizodna", "episodic"), _st("hronična", "chronic")]),
    _d("friedreich", "Fridrajhova ataksija", ATAXIA, RARE, "Friedreich Ataxia",
       '"Friedreich Ataxia"[MeSH]', "Friedreich's ataxia", ["Friedreich's ataxia", "Friedreich ataxia"]),
    # --- prvi talas ---
    _d("tuberous-sclerosis", "Tuberozna skleroza", "Neurokutani sindromi", RARE, "Tuberous Sclerosis",
       '"Tuberous Sclerosis"[MeSH]', "Tuberous sclerosis", ["tuberous sclerosis"]),
    _d("nf1", "Neurofibromatoza tip 1", "Neurokutani sindromi", RARE, "Neurofibromatosis 1",
       '"Neurofibromatosis 1"[MeSH]', "Neurofibromatosis type I", ["neurofibromatosis type 1", "neurofibromatosis 1"]),
    _d("hattr", "Nasljedna transtiretinska amiloidoza sa polineuropatijom", PERIPH, RARE,
       "Familial Amyloid Polyneuropathy", '"Amyloid Neuropathies, Familial"[MeSH]',
       "Transthyretin-related hereditary amyloidosis", ["hereditary transthyretin-mediated amyloidosis", "polyneuropathy"]),
    _d("cidp", "Hronična inflamatorna demijelinizaciona poliradikuloneuropatija (CIDP)", PERIPH, RARE,
       "Chronic Inflammatory Demyelinating Polyradiculoneuropathy",
       '"Polyradiculoneuropathy, Chronic Inflammatory Demyelinating"[MeSH]',
       "Chronic inflammatory demyelinating polyneuropathy", ["chronic inflammatory demyelinating polyneuropathy", "CIDP"]),
    _d("msa", "Multipla sistemska atrofija", NEURODEG, RARE, "Multiple System Atrophy",
       '"Multiple System Atrophy"[MeSH]', "Multiple system atrophy", ["multiple system atrophy"]),
    _d("psp", "Progresivna supranuklearna paraliza", NEURODEG, RARE, "Progressive Supranuclear Palsy",
       '"Supranuclear Palsy, Progressive"[MeSH]', "Progressive supranuclear palsy", ["progressive supranuclear palsy"]),
    _d("ftd", "Frontotemporalna demencija", NEURODEG, RARE, "Frontotemporal Dementia",
       '"Frontotemporal Dementia"[MeSH]', "Frontotemporal dementia", ["frontotemporal dementia"]),
    _d("narcolepsy", "Narkolepsija", "Poremećaji spavanja", RARE, "Narcolepsy",
       '"Narcolepsy"[MeSH]', "Narcolepsy", ["narcolepsy"]),
    _d("dm1", "Miotonička distrofija tip 1", NEUROMUSC, RARE, "Myotonic Dystrophy",
       '"Myotonic Dystrophy"[MeSH]', "Myotonic dystrophy", ["myotonic dystrophy"]),
    # --- drugi talas ---
    _d("fshd", "Facioskapulohumeralna mišićna distrofija", NEUROMUSC, RARE,
       "Facioscapulohumeral Muscular Dystrophy", '"Muscular Dystrophy, Facioscapulohumeral"[MeSH]',
       "Facioscapulohumeral muscular dystrophy", ["facioscapulohumeral muscular dystrophy"]),
    _d("sca", "Spinocerebelarne ataksije", ATAXIA, RARE, "Spinocerebellar Ataxias",
       '"Spinocerebellar Ataxias"[MeSH]', "Spinocerebellar ataxia", ["spinocerebellar ataxia"]),
    _d("cmt", "Šarko-Mari-Tutova bolest", PERIPH, RARE, "Charcot-Marie-Tooth Disease",
       '"Charcot-Marie-Tooth Disease"[MeSH]', "Charcot–Marie–Tooth disease", ["Charcot-Marie-Tooth disease"]),
    _d("mogad", "Bolest povezana sa MOG antitijelima (MOGAD)", AUTOIMMUNE, RARE, "MOG Antibody Disease",
       '("MOGAD"[tiab] OR "MOG antibody"[tiab])', "MOG antibody disease", ["MOG antibody disease", "MOGAD"]),
    _d("rett", "Retov sindrom", NEURODEV, RARE, "Rett Syndrome",
       '"Rett Syndrome"[MeSH]', "Rett syndrome", ["Rett syndrome"]),
]

# Države regiona za područje „Region".
REGION_COUNTRIES = [
    "Montenegro", "Serbia", "Croatia", "Bosnia and Herzegovina",
    "Slovenia", "North Macedonia", "Albania", "Kosovo",
]

# Evropske države (nazivi kako ih daje ClinicalTrials.gov) za područje „Evropa".
EUROPE_COUNTRIES = REGION_COUNTRIES + [
    "Austria", "Belarus", "Belgium", "Bulgaria", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland",
    "France", "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy", "Latvia", "Lithuania",
    "Luxembourg", "Malta", "Moldova, Republic of", "Netherlands", "Norway", "Poland", "Portugal",
    "Romania", "Slovakia", "Spain", "Sweden", "Switzerland", "Ukraine", "United Kingdom", "Turkey",
]
AREAS = {"me": "Crna Gora", "region": "Region", "europe": "Evropa", "world": "Cijeli svijet"}
