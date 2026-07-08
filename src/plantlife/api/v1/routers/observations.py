from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from plantlife.db.models import Observation
from plantlife.db.session import get_db

router = APIRouter(prefix="/observations", tags=["Observations"])


@router.get("/")
async def list_observations(db: Annotated[AsyncSession, Depends(get_db)]) -> Sequence[Observation]:
    result = await db.execute(select(Observation))
    return result.scalars().all()


@router.post("/", status_code=201)
async def create_observation(
    observation: Observation, db: Annotated[AsyncSession, Depends(get_db)]
) -> Observation:
    db.add(observation)
    await db.commit()
    await db.refresh(observation)
    return observation


@router.delete("/{observation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_observation(
    observation_id: int, db: Annotated[AsyncSession, Depends(get_db)]
) -> None:
    observation: Observation | None = await db.get(Observation, observation_id)
    if not observation:
        raise HTTPException(status_code=404, detail="Observation not found")
    await db.delete(observation)
    await db.commit()
