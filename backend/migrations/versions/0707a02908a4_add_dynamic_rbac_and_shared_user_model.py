
"""add dynamic RBAC and shared user model

Revision ID: 0707a02908a4
Revises: aa54a0fd460b
Create Date: 2026-12-12 11:47:59.800778
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0707a02908a4"
down_revision: Union[str, Sequence[str], None] = "aa54a0fd460b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # 1. Permissions
    op.create_table(
        "permissions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("code", sa.String(120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    # 2. Roles
    op.create_table(
        "roles",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    # 3. Shared users
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("full_name", sa.String(150), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=True),
        sa.Column("user_type", sa.String(30), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("email_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_users_email",
        "users",
        ["email"],
        unique=True,
    )

    # 4. Role permissions
    op.create_table(
        "role_permissions",
        sa.Column("role_id", sa.UUID(), nullable=False),
        sa.Column("permission_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"]),
        sa.ForeignKeyConstraint(["permission_id"], ["permissions.id"]),
        sa.PrimaryKeyConstraint("role_id", "permission_id"),
    )

    # 5. User roles
    op.create_table(
        "user_roles",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("role_id", sa.UUID(), nullable=False),
        sa.Column(
            "assigned_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"]),
        sa.PrimaryKeyConstraint("user_id", "role_id"),
    )

    # 6. Link customers to shared users
    op.add_column(
        "customers",
        sa.Column("user_id", sa.UUID(), nullable=True),
    )

    op.create_unique_constraint(
        "uq_customers_user_id",
        "customers",
        ["user_id"],
    )

    op.create_foreign_key(
        "fk_customers_user_id_users",
        "customers",
        "users",
        ["user_id"],
        ["id"],
    )

    # 7. Backfill all existing customers into users
    op.execute(
        sa.text("""
            INSERT INTO users (
                id,
                full_name,
                email,
                password_hash,
                user_type,
                is_active,
                email_verified_at,
                created_at
            )
            SELECT
                id,
                full_name,
                email,
                password_hash,
                'customer',
                is_active,
                email_verified_at,
                created_at
            FROM customers
        """)
    )

    # 8. Link customer profiles to their users
    op.execute(
        sa.text("""
            UPDATE customers
            SET user_id = id
        """)
    )


def downgrade() -> None:

    # Remove customer-user relationship
    op.drop_constraint(
        "fk_customers_user_id_users",
        "customers",
        type_="foreignkey",
    )

    op.drop_constraint(
        "uq_customers_user_id",
        "customers",
        type_="unique",
    )

    op.drop_column("customers", "user_id")

    # Remove RBAC tables
    op.drop_table("user_roles")
    op.drop_table("role_permissions")

    # Remove shared users
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    # Remove roles and permissions
    op.drop_table("roles")
    op.drop_table("permissions")
