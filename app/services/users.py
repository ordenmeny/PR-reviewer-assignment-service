from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import errors
from app.models import PullRequest, PullRequestReviewer, User
from app.schemas.pull_requests import UserReviewResponse
from app.schemas.users import UserSchema
from app.services.mappers import to_pull_request_short_schema, to_user_schema


async def set_is_active(session: AsyncSession, user_id: str, is_active: bool) -> UserSchema:
    user = await session.get(User, user_id)
    if user is None:
        raise errors.not_found("user not found")

    user.is_active = is_active
    await session.commit()
    await session.refresh(user)
    return to_user_schema(user)


async def get_user_review(session: AsyncSession, user_id: str) -> UserReviewResponse:
    user = await session.get(User, user_id)
    if user is None:
        raise errors.not_found("user not found")

    result = await session.execute(
        select(PullRequest)
        .join(
            PullRequestReviewer,
            PullRequestReviewer.pull_request_id == PullRequest.pull_request_id,
        )
        .where(PullRequestReviewer.user_id == user_id)
        .order_by(PullRequest.pull_request_id)
    )
    prs = result.scalars().all()
    return UserReviewResponse(
        user_id=user_id,
        pull_requests=[to_pull_request_short_schema(pr) for pr in prs],
    )
