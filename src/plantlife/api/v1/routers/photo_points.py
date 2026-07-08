from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from plantlife.db.models import PhotoPoint
from plantlife.db.session import get_db

router = APIRouter(prefix="/photo-points", tags=["Photo Points"])


@router.get("/")
async def list_photo_points(db: Annotated[AsyncSession, Depends(get_db)]) -> Sequence[PhotoPoint]:
    result = await db.execute(select(PhotoPoint))
    return result.scalars().all()


@router.post("/", status_code=201)
async def create_photo_point(
    photo_point: PhotoPoint, db: Annotated[AsyncSession, Depends(get_db)]
) -> PhotoPoint:
    db.add(photo_point)
    await db.commit()
    await db.refresh(photo_point)
    return photo_point


@router.delete("/{site_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_photo_point(
    photo_point_id: int, db: Annotated[AsyncSession, Depends(get_db)]
) -> None:
    photo_point: PhotoPoint | None = await db.get(PhotoPoint, photo_point_id)
    if not photo_point:
        raise HTTPException(status_code=404, detail="Photo Point not found")
    await db.delete(photo_point)
    await db.commit()
