from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Disease(Base):
    __tablename__ = "diseases"
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name_me: Mapped[str] = mapped_column(String(128))
    ct_query: Mapped[str] = mapped_column(String(256))
    pubmed_query: Mapped[str] = mapped_column(String(256))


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
    sex: Mapped[str] = mapped_column(String(16), default="")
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
