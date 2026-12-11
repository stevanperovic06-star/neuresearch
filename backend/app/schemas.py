from datetime import datetime
from pydantic import BaseModel


class DiseaseOut(BaseModel):
    slug: str
    name_me: str
    active_studies: int = 0
    articles: int = 0


class StudyLocationOut(BaseModel):
    facility: str = ""
    city: str = ""
    country: str = ""
    lat: float | None = None
    lon: float | None = None

    class Config:
        from_attributes = True


class StudyOut(BaseModel):
    nct_id: str
    title: str
    summary: str
    status: str
    phases: list[str] = []
    start_date: str = ""
    sponsor: str = ""
    min_age: str = ""
    max_age: str = ""
    sex: str = ""
    url: str

    class Config:
        from_attributes = True


class StudyDetailOut(StudyOut):
    eligibility: str = ""
    locations: list[StudyLocationOut] = []


class ArticleOut(BaseModel):
    pmid: str
    title: str
    journal: str = ""
    pub_date: str = ""
    authors: list[str] = []
    abstract: str = ""
    doi: str = ""
    url: str

    class Config:
        from_attributes = True


class Paginated(BaseModel):
    page: int
    page_size: int
    total: int


class StudiesPage(Paginated):
    items: list[StudyOut]


class ArticlesPage(Paginated):
    items: list[ArticleOut]


class StatsOut(BaseModel):
    by_year: dict[int, int]
    by_phase: dict[str, int]
    by_country: list[tuple[str, int]]
    top_terms: list[tuple[str, int]]


class RunStatus(BaseModel):
    source: str
    finished_at: datetime | None
    status: str
    records: int
    error: str = ""
