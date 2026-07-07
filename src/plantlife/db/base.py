from datetime import UTC, datetime
from typing import Annotated

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, mapped_column
from sqlmodel import Field

timestamp = Annotated[datetime, mapped_column(DateTime(timezone=True), server_default=func.now())]


class Base(DeclarativeBase):
    created_at: timestamp
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
