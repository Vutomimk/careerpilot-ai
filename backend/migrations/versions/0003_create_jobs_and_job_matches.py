"""Create jobs and job matches tables."""

import sqlalchemy as sa
from alembic import op

revision = "0003_create_jobs_and_job_matches"
down_revision = "0002_create_cv_documents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "jobs",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("company", sa.String(length=200), nullable=False),
        sa.Column("location", sa.String(length=200), nullable=True),
        sa.Column("employment_type", sa.String(length=50), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("required_skills", sa.JSON(), nullable=False),
        sa.Column("qualification_requirements", sa.Text(), nullable=True),
        sa.Column("experience_requirements", sa.Text(), nullable=True),
        sa.Column("salary_min", sa.Integer(), nullable=True),
        sa.Column("salary_max", sa.Integer(), nullable=True),
        sa.Column(
            "currency",
            sa.String(length=3),
            server_default="ZAR",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_jobs_user_id",
        "jobs",
        ["user_id"],
        unique=False,
    )

    op.create_table(
        "job_matches",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("job_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("cv_document_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("match_score", sa.Integer(), nullable=False),
        sa.Column("skills_score", sa.Integer(), nullable=False),
        sa.Column("qualification_score", sa.Integer(), nullable=True),
        sa.Column("experience_score", sa.Integer(), nullable=True),
        sa.Column("matched_skills", sa.JSON(), nullable=False),
        sa.Column("missing_skills", sa.JSON(), nullable=False),
        sa.Column("analysis", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["job_id"],
            ["jobs.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["cv_document_id"],
            ["cv_documents.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "job_id",
            "cv_document_id",
            name="uq_job_match_user_job_cv",
        ),
    )

    op.create_index(
        "ix_job_matches_user_id",
        "job_matches",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        "ix_job_matches_job_id",
        "job_matches",
        ["job_id"],
        unique=False,
    )
    op.create_index(
        "ix_job_matches_cv_document_id",
        "job_matches",
        ["cv_document_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_job_matches_cv_document_id",
        table_name="job_matches",
    )
    op.drop_index(
        "ix_job_matches_job_id",
        table_name="job_matches",
    )
    op.drop_index(
        "ix_job_matches_user_id",
        table_name="job_matches",
    )
    op.drop_table("job_matches")

    op.drop_index(
        "ix_jobs_user_id",
        table_name="jobs",
    )
    op.drop_table("jobs")
