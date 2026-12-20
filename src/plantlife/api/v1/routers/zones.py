from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, Load
from sqlmodel import select

from plantlife.db.models import Zone
from plantlife.db.session import get_db

router = APIRouter(prefix="/zones", tags=["Zones"])

def zone_eager_load() -> list[Load]:
    """Reusable eager loading options for Site queries."""
    return [
        selectinload(Zone.observations),
        selectinload(Zone.work_events),
    ]

@router.get("/")
async def list_zones(db: Annotated[AsyncSession, Depends(get_db)]) -> Sequence[Zone]:
    result = await db.execute(
        select(Zone)
        .options(*zone_eager_load())
    )
    return result.scalars().all()


@router.post("/", status_code=201)
async def create_zone(zone: Zone, db: Annotated[AsyncSession, Depends(get_db)]) -> Zone:
    db.add(zone)
    await db.commit()
    await db.refresh(zone)
    return zone


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_zone(zone_id: int, db: Annotated[AsyncSession, Depends(get_db)]) -> None:
    zone: Zone | None = await db.get(Zone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    await db.delete(zone)
    await db.commit()
