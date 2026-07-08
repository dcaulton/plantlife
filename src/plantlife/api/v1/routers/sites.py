from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from plantlife.db.models import Site
from plantlife.db.session import get_db

router = APIRouter(prefix="/sites", tags=["Sites"])


@router.get("/")
async def list_sites(db: Annotated[AsyncSession, Depends(get_db)]) -> Sequence[Site]:
    result = await db.execute(select(Site))
    return result.scalars().all()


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
