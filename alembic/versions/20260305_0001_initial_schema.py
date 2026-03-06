"""initial schema

Revision ID: 20260305_0001
Revises:
Create Date: 2026-03-05
"""

from alembic import op
import sqlalchemy as sa


revision = "20260305_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("discord_id", sa.String(length=64), nullable=False),
        sa.Column("username", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
    )
    op.create_index("ix_users_discord_id", "users", ["discord_id"], unique=True)
    op.create_index("ix_users_role", "users", ["role"], unique=False)

    op.create_table(
        "items",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False, unique=True),
        sa.Column("price", sa.Integer(), nullable=False),
    )

    op.create_table(
        "characters",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("xp", sa.Integer(), nullable=False),
        sa.Column("gold", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    op.create_index("ix_characters_user_id", "characters", ["user_id"], unique=False)

    op.create_table(
        "adventures",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("master_user_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.ForeignKeyConstraint(["master_user_id"], ["users.id"]),
    )
    op.create_index(
        "ix_adventures_master_user_id", "adventures", ["master_user_id"], unique=False
    )
    op.create_index("ix_adventures_status", "adventures", ["status"], unique=False)

    op.create_table(
        "adventure_participants",
        sa.Column("adventure_id", sa.String(length=36), nullable=False),
        sa.Column("character_id", sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(["adventure_id"], ["adventures.id"]),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"]),
        sa.PrimaryKeyConstraint("adventure_id", "character_id"),
    )

    op.create_table(
        "loot_entries",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("adventure_id", sa.String(length=36), nullable=False),
        sa.Column("character_id", sa.String(length=36), nullable=False),
        sa.Column("xp", sa.Integer(), nullable=False),
        sa.Column("gold", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["adventure_id"], ["adventures.id"]),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"]),
    )
    op.create_index(
        "ix_loot_entries_adventure_id", "loot_entries", ["adventure_id"], unique=False
    )
    op.create_index(
        "ix_loot_entries_character_id", "loot_entries", ["character_id"], unique=False
    )

    op.create_table(
        "adventure_reports",
        sa.Column("adventure_id", sa.String(length=36), primary_key=True),
        sa.Column("author_user_id", sa.String(length=36), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["adventure_id"], ["adventures.id"]),
        sa.ForeignKeyConstraint(["author_user_id"], ["users.id"]),
    )
    op.create_index(
        "ix_adventure_reports_author_user_id",
        "adventure_reports",
        ["author_user_id"],
        unique=False,
    )

    op.create_table(
        "character_items",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("character_id", sa.String(length=36), nullable=False),
        sa.Column("item_id", sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"]),
        sa.ForeignKeyConstraint(["item_id"], ["items.id"]),
        sa.UniqueConstraint("character_id", "item_id"),
    )
    op.create_index(
        "ix_character_items_character_id",
        "character_items",
        ["character_id"],
        unique=False,
    )
    op.create_index("ix_character_items_item_id", "character_items", ["item_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_character_items_item_id", table_name="character_items")
    op.drop_index("ix_character_items_character_id", table_name="character_items")
    op.drop_table("character_items")

    op.drop_index("ix_adventure_reports_author_user_id", table_name="adventure_reports")
    op.drop_table("adventure_reports")

    op.drop_index("ix_loot_entries_character_id", table_name="loot_entries")
    op.drop_index("ix_loot_entries_adventure_id", table_name="loot_entries")
    op.drop_table("loot_entries")

    op.drop_table("adventure_participants")

    op.drop_index("ix_adventures_status", table_name="adventures")
    op.drop_index("ix_adventures_master_user_id", table_name="adventures")
    op.drop_table("adventures")

    op.drop_index("ix_characters_user_id", table_name="characters")
    op.drop_table("characters")

    op.drop_table("items")

    op.drop_index("ix_users_role", table_name="users")
    op.drop_index("ix_users_discord_id", table_name="users")
    op.drop_table("users")
