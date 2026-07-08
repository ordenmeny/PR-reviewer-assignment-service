from app.models import PullRequest, Team, User
from app.schemas.pull_requests import PullRequestSchema, PullRequestShortSchema
from app.schemas.teams import TeamMemberSchema, TeamSchema
from app.schemas.users import UserSchema


def to_team_schema(team: Team) -> TeamSchema:
    return TeamSchema(
        team_name=team.team_name,
        members=[
            TeamMemberSchema(
                user_id=member.user_id,
                username=member.username,
                is_active=member.is_active,
            )
            for member in sorted(team.members, key=lambda user: user.user_id)
        ],
    )


def to_user_schema(user: User) -> UserSchema:
    return UserSchema(
        user_id=user.user_id,
        username=user.username,
        team_name=user.team_name,
        is_active=user.is_active,
    )


def to_pull_request_schema(pr: PullRequest) -> PullRequestSchema:
    return PullRequestSchema(
        pull_request_id=pr.pull_request_id,
        pull_request_name=pr.pull_request_name,
        author_id=pr.author_id,
        status=pr.status.value,
        assigned_reviewers=[
            reviewer.user_id for reviewer in sorted(pr.reviewers, key=lambda r: r.user_id)
        ],
        created_at=pr.created_at,
        merged_at=pr.merged_at,
    )


def to_pull_request_short_schema(pr: PullRequest) -> PullRequestShortSchema:
    return PullRequestShortSchema(
        pull_request_id=pr.pull_request_id,
        pull_request_name=pr.pull_request_name,
        author_id=pr.author_id,
        status=pr.status.value,
    )
