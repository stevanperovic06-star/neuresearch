"""Najčešći pojmovi iz sažetaka. Jednostavna obrada po gradivu sa vježbi."""
import re
from collections import Counter
from sqlalchemy.orm import Session

from ..models import Article, TopTerm, Disease

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "was", "were", "are",
    "has", "had", "have", "not", "but", "its", "their", "they", "which", "who",
    "will", "can", "may", "been", "than", "also", "such", "into", "between",
    "these", "those", "there", "here", "when", "where", "why", "how", "all",
    "any", "some", "more", "most", "less", "many", "much", "one", "two", "three",
    "after", "before", "during", "over", "under", "about", "while", "upon",
    "both", "each", "other", "another", "same", "different",
    "patients", "patient", "study", "studies", "results", "methods", "method",
    "conclusion", "conclusions", "background", "objective", "objectives",
    "disease", "diseases", "analysis", "data", "based", "use", "used", "using",
    "showed", "shown", "found", "suggest", "suggested", "including", "included",
    "clinical", "trial", "trials", "group", "groups", "treatment", "treatments",
    "effect", "effects", "associated", "association", "compared", "related",
}

TOKEN_RE = re.compile(r"[a-zA-Z]+")


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text or "") if len(t) >= 3]


def compute_top_terms(db: Session, disease: Disease, limit: int = 30) -> int:
    """Obradi sve sažetke bolesti i upiši top_terms."""
    extra_stop = set(_tokens(disease.name_me)) | set(_tokens(disease.ct_query))
    stop = STOPWORDS | extra_stop

    counter: Counter[str] = Counter()
    rows = db.query(Article.abstract).filter(Article.disease_id == disease.id).all()
    for (abstract,) in rows:
        for tok in _tokens(abstract):
            if tok in stop:
                continue
            counter[tok] += 1

    db.query(TopTerm).filter_by(disease_id=disease.id).delete()
    for term, cnt in counter.most_common(limit):
        db.add(TopTerm(disease_id=disease.id, term=term, count=cnt))
    db.commit()
    return len(counter)
