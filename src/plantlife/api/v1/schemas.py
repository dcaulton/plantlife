from sqlmodel import SQLModel 
from pydantic import ConfigDict
from datetime import datetime, date
from typing import Any


class ZoneRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None = None
    sort_order: int
    created_at: datetime
    updated_at: datetime

class WorkEventRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    description: str | None = None
    created_at: datetime
    updated_at: datetime
    event_date: date
    event_type: str | None = None
    meta: dict[str, Any]


class PhotoPointRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None = None
    exemplar_image_path: str | None = None
    created_at: datetime
    updated_at: datetime
    meta: dict[str, Any]


class ObservationRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    observed_date: date
    year_planted: int | None = None
    health: str | None = None
    count: int | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime


class SiteRead(SQLModel):                    # ← Do NOT inherit from Site
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str | None = None
    lat: float | None = None
    lon: float | None = None
    description: str | None = None
    map_image_path: str | None = None
    meta: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    zones: list[ZoneRead] = []
    observations: list[ObservationRead] = []
    work_events: list[WorkEventRead] = []
    photo_points: list[PhotoPointRead] = []


SiteRead.model_rebuild()
WorkEventRead.model_rebuild()
PhotoPointRead.model_rebuild()
ZoneRead.model_rebuild()
ObservationRead.model_rebuild()