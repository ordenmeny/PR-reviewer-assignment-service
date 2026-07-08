from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.common import ErrorResponse
from app.schemas.teams import TeamResponse, TeamSchema
from app.services import teams

router = APIRouter(tags=["Teams"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "/team/add",
    response_model=TeamResponse,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": ErrorResponse}},
)
async def add_team(payload: TeamSchema, session: SessionDep) -> TeamResponse:
    return TeamResponse(team=await teams.add_team(session, payload))


@router.get(
    "/team/get",
    response_model=TeamSchema,
    responses={404: {"model": ErrorResponse}},
)
async def get_team(team_name: str, session: SessionDep) -> TeamSchema:
    return await teams.get_team(session, team_name)
