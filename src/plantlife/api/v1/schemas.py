"""
Pydantic / SQLModel schemas for Plantlife.

These are used for request/response validation and serialization.
Keep them separate from the database models.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlmodel import SQLModel

if TYPE_CHECKING:
    from datetime import date, datetime

    from plantlife.db.models import HealthStatus

# =============================================================================
# Shared / Base
# =============================================================================


class TimestampRead(SQLModel):
    created_at: datetime
    updated_at: datetime


# =============================================================================
# Site
# =============================================================================


class SiteBase(SQLModel):
    name: str
    slug: str | None = None
    lat: float | None = None
    lon: float | None = None
    map_image_path: str | None = None
    description: str | None = None
    meta: dict[str, Any] = {}


class SiteCreate(SiteBase):
    pass


class SiteUpdate(SQLModel):
    name: str | None = None
    slug: str | None = None
    lat: float | None = None
    lon: float | None = None
    map_image_path: str | None = None
    description: str | None = None
    meta: dict[str, Any] | None = None


class SiteRead(SiteBase, TimestampRead):
    id: int
    # Optionally include related data when needed
    # zones: list["ZoneRead"] = []


# =============================================================================
# Zone
# =============================================================================


class ZoneBase(SQLModel):
    site_id: int
    name: str
    description: str | None = None
    sort_order: int = 0
    meta: dict[str, Any] = {}


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(SQLModel):
    name: str | None = None
    description: str | None = None
    sort_order: int | None = None
    meta: dict[str, Any] | None = None


class ZoneRead(ZoneBase, TimestampRead):
    id: int


# =============================================================================
# Taxon
# =============================================================================


class TaxonBase(SQLModel):
    scientific_name: str
    common_name: str | None = None
    family: str | None = None
    native_status: str | None = None
    meta: dict[str, Any] = {}


class TaxonCreate(TaxonBase):
    pass


class TaxonUpdate(SQLModel):
    scientific_name: str | None = None
    common_name: str | None = None
    family: str | None = None
    native_status: str | None = None
    meta: dict[str, Any] | None = None


class TaxonRead(TaxonBase, TimestampRead):
    id: int


# =============================================================================
# Observation
# =============================================================================


class ObservationBase(SQLModel):
    site_id: int
    zone_id: int | None = None
    taxon_id: int | None = None
    observed_date: date
    year_planted: int | None = None
    health: HealthStatus | None = None  # string forward ref because of TYPE_CHECKING
    count: int | None = None
    indicators: dict[str, Any] = {}
    notes: str | None = None


class ObservationCreate(ObservationBase):
    pass


class ObservationUpdate(SQLModel):
    zone_id: int | None = None
    taxon_id: int | None = None
    observed_date: date | None = None
    year_planted: int | None = None
    health: HealthStatus | None = None  # string forward ref because of TYPE_CHECKING
    count: int | None = None
    indicators: dict[str, Any] | None = None
    notes: str | None = None


class ObservationRead(ObservationBase, TimestampRead):
    id: int


# =============================================================================
# WorkEvent
# =============================================================================


class WorkEventBase(SQLModel):
    site_id: int
    zone_id: int | None = None
    event_date: date
    event_type: str
    description: str | None = None
    meta: dict[str, Any] = {}


class WorkEventCreate(WorkEventBase):
    pass


class WorkEventUpdate(SQLModel):
    zone_id: int | None = None
    event_date: date | None = None
    event_type: str | None = None
    description: str | None = None
    meta: dict[str, Any] | None = None


class WorkEventRead(WorkEventBase, TimestampRead):
    id: int


# =============================================================================
# PhotoPoint
# =============================================================================


class PhotoPointBase(SQLModel):
    site_id: int
    name: str
    description: str | None = None
    exemplar_image_path: str | None = None
    meta: dict[str, Any] = {}


class PhotoPointCreate(PhotoPointBase):
    pass


class PhotoPointUpdate(SQLModel):
    name: str | None = None
    description: str | None = None
    exemplar_image_path: str | None = None
    meta: dict[str, Any] | None = None


class PhotoPointRead(PhotoPointBase, TimestampRead):
    id: int
