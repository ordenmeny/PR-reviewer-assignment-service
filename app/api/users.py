from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.common import ErrorResponse
from app.schemas.pull_requests import UserReviewResponse
from app.schemas.users import SetIsActiveRequest, UserResponse
from app.services import users

router = APIRouter(tags=["Users"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "/users/setIsActive",
    response_model=UserResponse,
    responses={404: {"model": ErrorResponse}},
)
async def set_is_active(
    payload: SetIsActiveRequest,
    session: SessionDep,
) -> UserResponse:
    user = await users.set_is_active(session, payload.user_id, payload.is_active)
    return UserResponse(user=user)


@router.get(
    "/users/getReview",
    response_model=UserReviewResponse,
    responses={404: {"model": ErrorResponse}},
)
async def get_review(user_id: str, session: SessionDep) -> UserReviewResponse:
    return await users.get_user_review(session, user_id)
