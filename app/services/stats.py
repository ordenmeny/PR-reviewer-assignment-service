from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PullRequest, PullRequestReviewer, User
from app.schemas.stats import (
    AssignmentsStatsResponse,
    PullRequestAssignmentsStats,
    UserAssignmentsStats,
)


async def get_assignments_stats(session: AsyncSession) -> AssignmentsStatsResponse:
    by_user_result = await session.execute(
        select(
            User.user_id,
            User.username,
            func.count(PullRequestReviewer.id).label("assignments_count"),
        )
        .join(PullRequestReviewer, PullRequestReviewer.user_id == User.user_id)
        .group_by(User.user_id, User.username)
        .order_by(User.user_id)
    )
    by_pull_request_result = await session.execute(
        select(
            PullRequest.pull_request_id,
            PullRequest.pull_request_name,
            func.count(PullRequestReviewer.id).label("assignments_count"),
        )
        .join(
            PullRequestReviewer,
            PullRequestReviewer.pull_request_id == PullRequest.pull_request_id,
        )
        .group_by(PullRequest.pull_request_id, PullRequest.pull_request_name)
        .order_by(PullRequest.pull_request_id)
    )

    return AssignmentsStatsResponse(
        by_user=[
            UserAssignmentsStats(
                user_id=row.user_id,
                username=row.username,
                assignments_count=row.assignments_count,
            )
            for row in by_user_result
        ],
        by_pull_request=[
            PullRequestAssignmentsStats(
                pull_request_id=row.pull_request_id,
                pull_request_name=row.pull_request_name,
                assignments_count=row.assignments_count,
            )
            for row in by_pull_request_result
        ],
    )

