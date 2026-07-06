"""SQLModel definitions for the expanded domain model."""

from datetime import UTC, datetime
import uuid

from sqlmodel import Field, SQLModel


class Site(SQLModel, table=True):
    """A physical site/parcel (yard or remote location)."""

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(index=True, max_length=200)
    description: str | None = None
    latitude: float
    longitude: float
    timezone: str = Field(default="UTC", description="IANA timezone name, e.g. America/Chicago")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
