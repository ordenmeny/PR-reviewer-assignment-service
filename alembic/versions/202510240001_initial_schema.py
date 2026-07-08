"""initial schema

Revision ID: 202510240001
Revises:
Create Date: 2025-10-24 00:01:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "202510240001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pr_status = postgresql.ENUM(
        "OPEN",
        "MERGED",
        name="pull_request_status",
        create_type=False,
    )
    pr_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "teams",
        sa.Column("team_name", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("team_name"),
    )
    op.create_table(
        "users",
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("username", sa.String(length=255), nullable=False),
        sa.Column("team_name", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["team_name"], ["teams.team_name"]),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_index(op.f("ix_users_team_name"), "users", ["team_name"], unique=False)
    op.create_table(
        "pull_requests",
        sa.Column("pull_request_id", sa.String(length=255), nullable=False),
        sa.Column("pull_request_name", sa.String(length=255), nullable=False),
        sa.Column("author_id", sa.String(length=255), nullable=False),
        sa.Column("status", pr_status, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("merged_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["author_id"], ["users.user_id"]),
        sa.PrimaryKeyConstraint("pull_request_id"),
    )
    op.create_index(
        op.f("ix_pull_requests_author_id"),
        "pull_requests",
        ["author_id"],
        unique=False,
    )
    op.create_table(
        "pull_request_reviewers",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("pull_request_id", sa.String(length=255), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(
            ["pull_request_id"],
            ["pull_requests.pull_request_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.user_id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pull_request_id", "user_id", name="uq_pull_request_reviewer"),
    )
    op.create_index(
        op.f("ix_pull_request_reviewers_pull_request_id"),
        "pull_request_reviewers",
        ["pull_request_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_pull_request_reviewers_user_id"),
        "pull_request_reviewers",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_pull_request_reviewers_user_id"), table_name="pull_request_reviewers")
    op.drop_index(
        op.f("ix_pull_request_reviewers_pull_request_id"),
        table_name="pull_request_reviewers",
    )
    op.drop_table("pull_request_reviewers")
    op.drop_index(op.f("ix_pull_requests_author_id"), table_name="pull_requests")
    op.drop_table("pull_requests")
    op.drop_index(op.f("ix_users_team_name"), table_name="users")
    op.drop_table("users")
    op.drop_table("teams")
    sa.Enum("OPEN", "MERGED", name="pull_request_status").drop(op.get_bind(), checkfirst=True)
