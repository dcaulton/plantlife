"""
Plantlife models (single file, SQLModel style matching sound-detection).

Core entities:
- Site (multitenant root)
- Zone
- Taxon (starter)
- Observation
- WorkEvent
- PhotoPoint
"""

from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import func
from sqlmodel import JSON, Column, Field, Relationship, SQLModel

# =============================================================================
# Mixins
# =============================================================================


class TimestampMixin:
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"server_default": func.now()},
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"server_default": func.now(), "onupdate": func.now()},
    )


# =============================================================================
# Site
# =============================================================================


class Site(SQLModel, TimestampMixin, table=True):
    __tablename__ = "sites"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    slug: str | None = Field(default=None, unique=True, index=True)

    lat: float | None = None
    lon: float | None = None

    map_image_path: str | None = None
    description: str | None = None

    meta: dict[str, Any] = Field(
        default_factory=dict, sa_column=Column(JSON, nullable=False, server_default="{}")
    )

    zones: list[Zone] = Relationship(
        back_populates="site", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    observations: list[Observation] = Relationship(
        back_populates="site", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    work_events: list[WorkEvent] = Relationship(
        back_populates="site", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    photo_points: list[PhotoPoint] = Relationship(
        back_populates="site", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


# =============================================================================
# Zone
# =============================================================================


class Zone(SQLModel, TimestampMixin, table=True):
    __tablename__ = "zones"

    id: int | None = Field(default=None, primary_key=True)
    site_id: int = Field(foreign_key="sites.id", index=True)

    name: str
    description: str | None = None
    sort_order: int = Field(default=0, index=True)

    meta: dict[str, Any] = Field(
        default_factory=dict, sa_column=Column(JSON, nullable=False, server_default="{}")
    )

    site: Site | None = Relationship(back_populates="zones")
    observations: list[Observation] = Relationship(back_populates="zone")
    work_events: list[WorkEvent] = Relationship(back_populates="zone")


# =============================================================================
# Taxon (starter)
# =============================================================================


class Taxon(SQLModel, TimestampMixin, table=True):
    __tablename__ = "taxa"

    id: int | None = Field(default=None, primary_key=True)
    scientific_name: str = Field(unique=True, index=True)
    common_name: str | None = None
    family: str | None = None
    native_status: str | None = None  # e.g. "native", "introduced", "unknown"

    meta: dict[str, Any] = Field(
        default_factory=dict, sa_column=Column(JSON, nullable=False, server_default="{}")
    )

    observations: list[Observation] = Relationship(back_populates="taxon")


# =============================================================================
# Observation
# =============================================================================


class HealthStatus(StrEnum):
    POOR = "poor"
    FAIR = "fair"
    GOOD = "good"
    EXCELLENT = "excellent"


class Observation(SQLModel, TimestampMixin, table=True):
    __tablename__ = "observations"

    id: int | None = Field(default=None, primary_key=True)
    site_id: int = Field(foreign_key="sites.id", index=True)
    zone_id: int | None = Field(default=None, foreign_key="zones.id", index=True)
    taxon_id: int | None = Field(default=None, foreign_key="taxa.id", index=True)

    observed_date: date = Field(default_factory=date.today)
    year_planted: int | None = None
    health: HealthStatus | None = None  # ← Changed from Literal
    count: int | None = None

    indicators: dict[str, Any] = Field(
        default_factory=dict, sa_column=Column(JSON, nullable=False, server_default="{}")
    )
    notes: str | None = None

    site: Site | None = Relationship(back_populates="observations")
    zone: Zone | None = Relationship(back_populates="observations")
    taxon: Taxon | None = Relationship(back_populates="observations")


# =============================================================================
# WorkEvent (work log / events)
# =============================================================================


class WorkEvent(SQLModel, TimestampMixin, table=True):
    __tablename__ = "work_events"

    id: int | None = Field(default=None, primary_key=True)
    site_id: int = Field(foreign_key="sites.id", index=True)
    zone_id: int | None = Field(default=None, foreign_key="zones.id", index=True)

    event_date: date = Field(default_factory=date.today)
    event_type: str = Field(
        index=True
    )  # e.g. "weed_pull", "planting", "storm_damage", "wildlife_sighting"
    description: str | None = None

    meta: dict[str, Any] = Field(
        default_factory=dict, sa_column=Column(JSON, nullable=False, server_default="{}")
    )

    site: Site | None = Relationship(back_populates="work_events")
    zone: Zone | None = Relationship(back_populates="work_events")


# =============================================================================
# PhotoPoint
# =============================================================================


class PhotoPoint(SQLModel, TimestampMixin, table=True):
    __tablename__ = "photo_points"

    id: int | None = Field(default=None, primary_key=True)
    site_id: int = Field(foreign_key="sites.id", index=True)

    name: str
    description: str | None = None
    exemplar_image_path: str | None = None  # current "best" or first photo from this point

    meta: dict[str, Any] = Field(
        default_factory=dict, sa_column=Column(JSON, nullable=False, server_default="{}")
    )

    site: Site | None = Relationship(back_populates="photo_points")
