from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.stats import AssignmentsStatsResponse
from app.services import stats

router = APIRouter(tags=["Stats"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("/stats/assignments", response_model=AssignmentsStatsResponse)
async def get_assignments_stats(session: SessionDep) -> AssignmentsStatsResponse:
    return await stats.get_assignments_stats(session)

