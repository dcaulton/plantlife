from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, Load
from sqlmodel import select

from plantlife.db.models import Site
from plantlife.api.v1.schemas import SiteRead
from plantlife.db.session import get_db

router = APIRouter(prefix="/sites", tags=["Sites"])

def site_eager_load() -> list[Load]:
    """Reusable eager loading options for Site queries."""
    return [
        selectinload(Site.zones),
        selectinload(Site.photo_points),
        selectinload(Site.observations),
        selectinload(Site.work_events),
    ]


@router.get("/", response_model=list[SiteRead])
async def list_sites(db: Annotated[AsyncSession, Depends(get_db)]) -> Sequence[SiteRead]:
    result = await db.execute(
        select(Site)
        .options(*site_eager_load())
        .order_by(desc(Site.updated_at))  # type: ignore[arg-type]
    )
    sites = result.scalars().all()
    return [SiteRead.model_validate(site, from_attributes=True) for site in sites]


@router.get("/{site_id}", response_model=SiteRead)
async def get_site(site_id: int, db: Annotated[AsyncSession, Depends(get_db)]) -> SiteRead:
    result = await db.execute(
        select(Site)
        .options(
            selectinload(Site.zones),
            selectinload(Site.observations),
            selectinload(Site.work_events),
            selectinload(Site.photo_points),
        )
        .where(Site.id == site_id)
    )
    site = result.scalar_one_or_none()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")
    
    return SiteRead.model_validate(site, from_attributes=True)

@router.post("/", status_code=201)
async def create_site(site: Site, db: Annotated[AsyncSession, Depends(get_db)]) -> Site:
    db.add(site)
    await db.commit()
    await db.refresh(site)
    return site


@router.delete("/{site_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_site(site_id: int, db: Annotated[AsyncSession, Depends(get_db)]) -> None:
    site: Site | None = await db.get(Site, site_id)
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")
    await db.delete(site)
    await db.commit()
