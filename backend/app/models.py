from datetime import datetime
from sqlalchemy import String, Integer, Float, Boolean, Date, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Disease(Base):
    __tablename__ = "diseases"
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name_me: Mapped[str] = mapped_column(String(128))
    ct_query: Mapped[str] = mapped_column(String(256))
    pubmed_query: Mapped[str] = mapped_column(String(256))
    category_me: Mapped[str] = mapped_column(String(128), default="")
    prevalence_class: Mapped[str] = mapped_column(String(16), default="")  # samo interno (K1-K4)
    synonyms: Mapped[list] = mapped_column(JSON, default=list)
    ema_keywords: Mapped[list] = mapped_column(JSON, default=list)
    wiki_title: Mapped[str] = mapped_column(String(256), default="")
    subtypes: Mapped[list] = mapped_column(JSON, default=list)


class Study(Base):
    __tablename__ = "studies"
    nct_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    title: Mapped[str] = mapped_column(Text, default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(64), default="")
    phases: Mapped[list] = mapped_column(JSON, default=list)
    start_date: Mapped[str] = mapped_column(String(32), default="")
    start_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sponsor: Mapped[str] = mapped_column(String(256), default="")
    min_age: Mapped[str] = mapped_column(String(32), default="")
    max_age: Mapped[str] = mapped_column(String(32), default="")
    min_age_years: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_age_years: Mapped[float | None] = mapped_column(Float, nullable=True)
    sex: Mapped[str] = mapped_column(String(16), default="")
    healthy_volunteers: Mapped[bool] = mapped_column(Boolean, default=False)
    study_type: Mapped[str] = mapped_column(String(32), default="INTERVENTIONAL")
    expanded_access_status: Mapped[str] = mapped_column(String(32), default="")
    first_posted: Mapped[str] = mapped_column(String(32), default="")
    eligibility: Mapped[str] = mapped_column(Text, default="")
    url: Mapped[str] = mapped_column(String(256), default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    locations: Mapped[list["StudyLocation"]] = relationship(
        back_populates="study", cascade="all, delete-orphan"
    )


class StudyDisease(Base):
    __tablename__ = "study_diseases"
    nct_id: Mapped[str] = mapped_column(ForeignKey("studies.nct_id"), primary_key=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), primary_key=True)


class StudyLocation(Base):
    __tablename__ = "study_locations"
    id: Mapped[int] = mapped_column(primary_key=True)
    nct_id: Mapped[str] = mapped_column(ForeignKey("studies.nct_id"), index=True)
    facility: Mapped[str] = mapped_column(String(256), default="")
    city: Mapped[str] = mapped_column(String(128), default="")
    country: Mapped[str] = mapped_column(String(128), default="")
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)

    study: Mapped[Study] = relationship(back_populates="locations")


class StudyStat(Base):
    __tablename__ = "study_stats"
    id: Mapped[int] = mapped_column(primary_key=True)
    nct_id: Mapped[str] = mapped_column(String(32), index=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), index=True)
    status: Mapped[str] = mapped_column(String(64), default="")
    phases: Mapped[list] = mapped_column(JSON, default=list)
    start_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    countries: Mapped[list] = mapped_column(JSON, default=list)


class Article(Base):
    __tablename__ = "articles"
    pmid: Mapped[str] = mapped_column(String(32), primary_key=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), index=True)
    title: Mapped[str] = mapped_column(Text, default="")
    journal: Mapped[str] = mapped_column(String(256), default="")
    pub_date: Mapped[str] = mapped_column(String(32), default="")
    authors: Mapped[list] = mapped_column(JSON, default=list)
    abstract: Mapped[str] = mapped_column(Text, default="")
    doi: Mapped[str] = mapped_column(String(128), default="")
    url: Mapped[str] = mapped_column(String(256), default="")
    publication_types: Mapped[list] = mapped_column(JSON, default=list)
    is_case_report: Mapped[bool] = mapped_column(Boolean, default=False)
    is_preprint: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TopTerm(Base):
    __tablename__ = "top_terms"
    id: Mapped[int] = mapped_column(primary_key=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), index=True)
    term: Mapped[str] = mapped_column(String(128))
    count: Mapped[int] = mapped_column(Integer, default=0)


class CollectionRun(Base):
    __tablename__ = "collection_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(64))
    disease_id: Mapped[int | None] = mapped_column(ForeignKey("diseases.id"), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    records: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(32), default="running")
    error: Mapped[str] = mapped_column(Text, default="")


class StudyIntervention(Base):
    __tablename__ = "study_interventions"
    id: Mapped[int] = mapped_column(primary_key=True)
    nct_id: Mapped[str] = mapped_column(ForeignKey("studies.nct_id"), index=True)
    name: Mapped[str] = mapped_column(String(512), default="")
    type: Mapped[str] = mapped_column(String(32), default="")
    category: Mapped[str] = mapped_column(String(32), default="")  # slug iz treatment_categories (prazno = nije terapija)


class Medicine(Base):
    __tablename__ = "medicines"
    ema_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(256), default="")
    active_substance: Mapped[str] = mapped_column(Text, default="")
    therapeutic_area: Mapped[str] = mapped_column(Text, default="")
    indication: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(64), default="")
    decision_date: Mapped[str] = mapped_column(String(32), default="")
    is_orphan: Mapped[bool] = mapped_column(Boolean, default=False)
    category: Mapped[str] = mapped_column(String(32), default="")
    url: Mapped[str] = mapped_column(String(512), default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class MedicineDisease(Base):
    __tablename__ = "medicine_diseases"
    ema_id: Mapped[str] = mapped_column(ForeignKey("medicines.ema_id"), primary_key=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), primary_key=True)


class OrphanDesignation(Base):
    __tablename__ = "orphan_designations"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(256), default="")
    active_substance: Mapped[str] = mapped_column(Text, default="")
    condition: Mapped[str] = mapped_column(Text, default="")
    decision_date: Mapped[str] = mapped_column(String(32), default="")
    url: Mapped[str] = mapped_column(String(512), default="")


class Translation(Base):
    __tablename__ = "translations"
    id: Mapped[int] = mapped_column(primary_key=True)
    source_hash: Mapped[str] = mapped_column(String(64), index=True)  # SHA-256 originalnog teksta
    target_lang: Mapped[str] = mapped_column(String(8), default="bs")
    translated_text: Mapped[str] = mapped_column(Text, default="")
    provider: Mapped[str] = mapped_column(String(16), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TranslationUsage(Base):
    __tablename__ = "translation_usage"
    month: Mapped[str] = mapped_column(String(7), primary_key=True)  # YYYY-MM
    characters_used: Mapped[int] = mapped_column(Integer, default=0)


class PublicInterest(Base):
    __tablename__ = "public_interest"
    id: Mapped[int] = mapped_column(primary_key=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), index=True)
    period_end: Mapped[str] = mapped_column(String(10))
    views_30d: Mapped[int] = mapped_column(Integer, default=0)
    views_prev_30d: Mapped[int] = mapped_column(Integer, default=0)


class SearchCount(Base):
    """Anonimni dnevni brojač pretraga po bolesti. Ništa drugo se ne bilježi."""
    __tablename__ = "search_counts"
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id"), primary_key=True)
    day: Mapped[str] = mapped_column(String(10), primary_key=True)
    count: Mapped[int] = mapped_column(Integer, default=0)


class Feedback(Base):
    __tablename__ = "feedback"
    id: Mapped[int] = mapped_column(primary_key=True)
    item_type: Mapped[str] = mapped_column(String(16))
    item_id: Mapped[str] = mapped_column(String(64), index=True)
    useful: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SourceState(Base):
    """Mali ključ-vrijednost za stanje izvora (npr. SHA-256 posljednjeg EMA fajla)."""
    __tablename__ = "source_state"
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")
