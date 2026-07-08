from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app import errors
from app.models import Team, User
from app.schemas.teams import TeamSchema
from app.services.mappers import to_team_schema


async def add_team(session: AsyncSession, payload: TeamSchema) -> TeamSchema:
    existing_team = await session.get(Team, payload.team_name)
    if existing_team is not None:
        raise errors.team_exists()

    team = Team(team_name=payload.team_name)
    session.add(team)
    await session.flush()

    for member in payload.members:
        user = await session.get(User, member.user_id)
        if user is None:
            session.add(
                User(
                    user_id=member.user_id,
                    username=member.username,
                    team_name=payload.team_name,
                    is_active=member.is_active,
                )
            )
        else:
            user.username = member.username
            user.team_name = payload.team_name
            user.is_active = member.is_active

    await session.commit()
    return await get_team(session, payload.team_name)


async def get_team(session: AsyncSession, team_name: str) -> TeamSchema:
    result = await session.execute(
        select(Team).where(Team.team_name == team_name).options(selectinload(Team.members))
    )
    team = result.scalar_one_or_none()
    if team is None:
        raise errors.not_found("team not found")
    return to_team_schema(team)

