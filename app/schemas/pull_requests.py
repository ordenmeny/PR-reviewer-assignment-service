from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class PullRequestStatusSchema(str, Enum):
    OPEN = "OPEN"
    MERGED = "MERGED"


class PullRequestSchema(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: PullRequestStatusSchema
    assigned_reviewers: list[str]
    created_at: datetime | None = Field(default=None, serialization_alias="createdAt")
    merged_at: datetime | None = Field(default=None, serialization_alias="mergedAt")

    model_config = ConfigDict(populate_by_name=True)


class PullRequestShortSchema(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: PullRequestStatusSchema


class CreatePullRequestRequest(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str


class PullRequestIdRequest(BaseModel):
    pull_request_id: str


class ReassignPullRequestRequest(BaseModel):
    pull_request_id: str
    old_user_id: str


class PullRequestResponse(BaseModel):
    pr: PullRequestSchema


class ReassignPullRequestResponse(BaseModel):
    pr: PullRequestSchema
    replaced_by: str


class UserReviewResponse(BaseModel):
    user_id: str
    pull_requests: list[PullRequestShortSchema]

