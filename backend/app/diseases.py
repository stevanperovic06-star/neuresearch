"""Bolesti koje sistem prati. Dodati novu bolest = samo dopisati stavku u listu."""

DISEASES = [
    {
        "slug": "parkinson",
        "name_me": "Parkinsonova bolest",
        "ct_query": "Parkinson Disease",
        "pubmed_query": '"Parkinson Disease"[MeSH]',
    },
    {
        "slug": "alzheimer",
        "name_me": "Alchajmerova bolest",
        "ct_query": "Alzheimer Disease",
        "pubmed_query": '"Alzheimer Disease"[MeSH]',
    },
    {
        "slug": "multiple-sclerosis",
        "name_me": "Multipla skleroza",
        "ct_query": "Multiple Sclerosis",
        "pubmed_query": '"Multiple Sclerosis"[MeSH]',
    },
    {
        "slug": "epilepsy",
        "name_me": "Epilepsija",
        "ct_query": "Epilepsy",
        "pubmed_query": '"Epilepsy"[MeSH]',
    },
    {
        "slug": "stroke",
        "name_me": "Moždani udar",
        "ct_query": "Stroke",
        "pubmed_query": '"Stroke"[MeSH]',
    },
    {
        "slug": "migraine",
        "name_me": "Migrena",
        "ct_query": "Migraine Disorders",
        "pubmed_query": '"Migraine Disorders"[MeSH]',
    },
]

REGION_COUNTRIES = {
    "Montenegro",
    "Serbia",
    "Croatia",
    "Bosnia and Herzegovina",
    "Slovenia",
    "North Macedonia",
    "Albania",
}
