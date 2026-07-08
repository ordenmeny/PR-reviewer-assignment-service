import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class PullRequestStatus(str, enum.Enum):
    OPEN = "OPEN"
    MERGED = "MERGED"


class Team(Base):
    __tablename__ = "teams"

    team_name: Mapped[str] = mapped_column(String(255), primary_key=True)

    members: Mapped[list["User"]] = relationship(
        back_populates="team",
        cascade="all, delete-orphan",
        order_by="User.user_id",
    )


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    username: Mapped[str] = mapped_column(String(255), nullable=False)
    team_name: Mapped[str] = mapped_column(
        ForeignKey("teams.team_name"),
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    team: Mapped[Team] = relationship(back_populates="members")


class PullRequest(Base):
    __tablename__ = "pull_requests"

    pull_request_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    pull_request_name: Mapped[str] = mapped_column(String(255), nullable=False)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.user_id"), nullable=False, index=True)
    status: Mapped[PullRequestStatus] = mapped_column(
        Enum(PullRequestStatus, name="pull_request_status"),
        nullable=False,
        default=PullRequestStatus.OPEN,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    merged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    author: Mapped[User] = relationship()
    reviewers: Mapped[list["PullRequestReviewer"]] = relationship(
        back_populates="pull_request",
        cascade="all, delete-orphan",
        order_by="PullRequestReviewer.user_id",
    )


class PullRequestReviewer(Base):
    __tablename__ = "pull_request_reviewers"
    __table_args__ = (
        UniqueConstraint("pull_request_id", "user_id", name="uq_pull_request_reviewer"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    pull_request_id: Mapped[str] = mapped_column(
        ForeignKey("pull_requests.pull_request_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.user_id"), nullable=False, index=True)

    pull_request: Mapped[PullRequest] = relationship(back_populates="reviewers")
    user: Mapped[User] = relationship()
