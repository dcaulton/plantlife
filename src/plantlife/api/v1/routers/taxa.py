from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from plantlife.db.models import Taxon
from plantlife.db.session import get_db

router = APIRouter(prefix="/taxa", tags=["Taxa"])


@router.get("/")
async def list_taxa(db: Annotated[AsyncSession, Depends(get_db)]) -> Sequence[Taxon]:
    result = await db.execute(select(Taxon))
    return result.scalars().all()


@router.post("/", status_code=201)
async def create_taxon(taxon: Taxon, db: Annotated[AsyncSession, Depends(get_db)]) -> Taxon:
    db.add(taxon)
    await db.commit()
    await db.refresh(taxon)
    return taxon


@router.delete("/{taxon_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_taxon(taxon_id: int, db: Annotated[AsyncSession, Depends(get_db)]) -> None:
    taxon: Taxon | None = await db.get(Taxon, taxon_id)
    if not taxon:
        raise HTTPException(status_code=404, detail="Taxon not found")
    await db.delete(taxon)
    await db.commit()
