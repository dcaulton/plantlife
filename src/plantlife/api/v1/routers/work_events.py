from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from plantlife.db.models import WorkEvent
from plantlife.db.session import get_db

router = APIRouter(prefix="/work-events", tags=["Work Events"])


@router.get("/")
async def list_work_events(db: Annotated[AsyncSession, Depends(get_db)]) -> Sequence[WorkEvent]:
    result = await db.execute(select(WorkEvent))
    return result.scalars().all()


@router.post("/", status_code=201)
async def create_work_event(
    work_event: WorkEvent, db: Annotated[AsyncSession, Depends(get_db)]
) -> WorkEvent:
    db.add(work_event)
    await db.commit()
    await db.refresh(work_event)
    return work_event


@router.delete("/{work_event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_work_event(
    work_event_id: int, db: Annotated[AsyncSession, Depends(get_db)]
) -> None:
    work_event: WorkEvent | None = await db.get(WorkEvent, work_event_id)
    if not work_event:
        raise HTTPException(status_code=404, detail="Work Event not found")
    await db.delete(work_event)
    await db.commit()
