from typing import Literal
from pydantic import BaseModel, Field

Role = Literal["patient", "family", "doctor", "student"]
Area = Literal["me", "region", "europe", "world"]
Section = Literal["new_approved", "investigational", "participation", "knowledge", "practice"]


class RecommendationIn(BaseModel):
    """Filteri korisnika. Obrađuju se samo u memoriji; ne čuvaju se i ne loguju."""
    role: Role
    disease: str
    subtype: str | None = None
    sex: Literal["male", "female"] | None = None
    age: int | None = Field(default=None, ge=0, le=110)
    area: Area | None = None
    country: str | None = None
    interests: list[Section] | None = None
    categories: list[str] | None = None
    phases: list[Literal["PHASE1", "PHASE2", "PHASE3", "PHASE4"]] | None = None
    start: Literal["now", "soon"] | None = None
    novelty: Literal["30d", "3m", "1y"] | None = None
    keywords: str | None = Field(default=None, max_length=100)
    source_types: list[Literal["guideline", "meta-analysis", "rct", "case-report", "preprint"]] | None = None


class FeedbackIn(BaseModel):
    item_type: Literal["study", "medicine", "article"]
    item_id: str = Field(min_length=1, max_length=64)
    useful: bool
