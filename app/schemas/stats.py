from pydantic import BaseModel


class UserAssignmentsStats(BaseModel):
    user_id: str
    username: str
    assignments_count: int


class PullRequestAssignmentsStats(BaseModel):
    pull_request_id: str
    pull_request_name: str
    assignments_count: int


class AssignmentsStatsResponse(BaseModel):
    by_user: list[UserAssignmentsStats]
    by_pull_request: list[PullRequestAssignmentsStats]

