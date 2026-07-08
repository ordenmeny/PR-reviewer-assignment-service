from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app import errors
from app.models import PullRequest, PullRequestReviewer, PullRequestStatus, User
from app.schemas.pull_requests import PullRequestSchema, ReassignPullRequestResponse
from app.services.mappers import to_pull_request_schema


async def create_pull_request(
    session: AsyncSession,
    pull_request_id: str,
    pull_request_name: str,
    author_id: str,
) -> PullRequestSchema:
    if await session.get(PullRequest, pull_request_id) is not None:
        raise errors.pr_exists()

    author = await session.get(User, author_id)
    if author is None:
        raise errors.not_found("author not found")

    result = await session.execute(
        select(User.user_id)
        .where(
            User.team_name == author.team_name,
            User.user_id != author_id,
            User.is_active.is_(True),
        )
        .order_by(User.user_id)
        .limit(2)
    )
    reviewer_ids = list(result.scalars().all())

    pr = PullRequest(
        pull_request_id=pull_request_id,
        pull_request_name=pull_request_name,
        author_id=author_id,
        status=PullRequestStatus.OPEN,
    )
    session.add(pr)
    await session.flush()

    for reviewer_id in reviewer_ids:
        session.add(PullRequestReviewer(pull_request_id=pull_request_id, user_id=reviewer_id))

    await session.commit()
    return await get_pull_request(session, pull_request_id)


async def merge_pull_request(session: AsyncSession, pull_request_id: str) -> PullRequestSchema:
    pr = await _get_pull_request_model(session, pull_request_id)
    if pr.status != PullRequestStatus.MERGED:
        pr.status = PullRequestStatus.MERGED
        pr.merged_at = datetime.now(UTC)
        await session.commit()
    return await get_pull_request(session, pull_request_id)


async def reassign_pull_request(
    session: AsyncSession,
    pull_request_id: str,
    old_user_id: str,
) -> ReassignPullRequestResponse:
    pr = await _get_pull_request_model(session, pull_request_id)
    if pr.status == PullRequestStatus.MERGED:
        raise errors.pr_merged()

    old_reviewer = await session.get(User, old_user_id)
    if old_reviewer is None:
        raise errors.not_found("user not found")

    assigned_user_ids = {reviewer.user_id for reviewer in pr.reviewers}
    if old_user_id not in assigned_user_ids:
        raise errors.not_assigned()

    result = await session.execute(
        select(User.user_id)
        .where(
            User.team_name == old_reviewer.team_name,
            User.is_active.is_(True),
            User.user_id != old_user_id,
            User.user_id != pr.author_id,
            User.user_id.not_in(assigned_user_ids),
        )
        .order_by(User.user_id)
        .limit(1)
    )
    replacement_id = result.scalar_one_or_none()
    if replacement_id is None:
        raise errors.no_candidate()

    await session.execute(
        delete(PullRequestReviewer).where(
            PullRequestReviewer.pull_request_id == pull_request_id,
            PullRequestReviewer.user_id == old_user_id,
        )
    )
    session.add(PullRequestReviewer(pull_request_id=pull_request_id, user_id=replacement_id))
    await session.commit()

    return ReassignPullRequestResponse(
        pr=await get_pull_request(session, pull_request_id),
        replaced_by=replacement_id,
    )


async def get_pull_request(session: AsyncSession, pull_request_id: str) -> PullRequestSchema:
    return to_pull_request_schema(await _get_pull_request_model(session, pull_request_id))


async def _get_pull_request_model(session: AsyncSession, pull_request_id: str) -> PullRequest:
    result = await session.execute(
        select(PullRequest)
        .where(PullRequest.pull_request_id == pull_request_id)
        .options(selectinload(PullRequest.reviewers))
        .execution_options(populate_existing=True)
    )
    pr = result.scalar_one_or_none()
    if pr is None:
        raise errors.not_found("pull request not found")
    return pr
