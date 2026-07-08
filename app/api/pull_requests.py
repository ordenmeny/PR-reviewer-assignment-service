from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.common import ErrorResponse
from app.schemas.pull_requests import (
    CreatePullRequestRequest,
    PullRequestIdRequest,
    PullRequestResponse,
    ReassignPullRequestRequest,
    ReassignPullRequestResponse,
)
from app.services import pull_requests

router = APIRouter(tags=["PullRequests"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "/pullRequest/create",
    response_model=PullRequestResponse,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
async def create_pull_request(
    payload: CreatePullRequestRequest,
    session: SessionDep,
) -> PullRequestResponse:
    pr = await pull_requests.create_pull_request(
        session,
        payload.pull_request_id,
        payload.pull_request_name,
        payload.author_id,
    )
    return PullRequestResponse(pr=pr)


@router.post(
    "/pullRequest/merge",
    response_model=PullRequestResponse,
    responses={404: {"model": ErrorResponse}},
)
async def merge_pull_request(
    payload: PullRequestIdRequest,
    session: SessionDep,
) -> PullRequestResponse:
    return PullRequestResponse(
        pr=await pull_requests.merge_pull_request(session, payload.pull_request_id)
    )


@router.post(
    "/pullRequest/reassign",
    response_model=ReassignPullRequestResponse,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
async def reassign_pull_request(
    payload: ReassignPullRequestRequest,
    session: SessionDep,
) -> ReassignPullRequestResponse:
    return await pull_requests.reassign_pull_request(
        session,
        payload.pull_request_id,
        payload.old_user_id,
    )
