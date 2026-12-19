"""Create persistent AI career coach conversations and messages."""

import sqlalchemy as sa
from alembic import op

revision = "0005_create_ai_coach_chat"
down_revision = "0004_create_applications"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ai_coach_conversations",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("cv_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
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
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["cv_id"], ["cv_documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_ai_coach_conversations_user_id",
        "ai_coach_conversations",
        ["user_id"],
    )
    op.create_index(
        "ix_ai_coach_conversations_cv_id",
        "ai_coach_conversations",
        ["cv_id"],
    )

    op.create_table(
        "ai_coach_messages",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("conversation_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["ai_coach_conversations.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_ai_coach_messages_conversation_id",
        "ai_coach_messages",
        ["conversation_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_ai_coach_messages_conversation_id",
        table_name="ai_coach_messages",
    )
    op.drop_table("ai_coach_messages")
    op.drop_index(
        "ix_ai_coach_conversations_cv_id",
        table_name="ai_coach_conversations",
    )
    op.drop_index(
        "ix_ai_coach_conversations_user_id",
        table_name="ai_coach_conversations",
    )
    op.drop_table("ai_coach_conversations")
