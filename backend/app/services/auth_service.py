
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    User,
    UserRole,
    Role,
    RolePermission,
)
from app.core.security import (
    verify_password,
    create_access_token,
)


async def authenticate_user(
    db: AsyncSession,
    email: str,
    password: str,
):
    result = await db.execute(
        select(User)
        .where(User.email == email)
        .options(
            selectinload(User.roles)
            .selectinload(UserRole.role)
            .selectinload(Role.role_permissions)
            .selectinload(RolePermission.permission)
        )
    )

    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        return None

    if not user.email_verified_at or not user.password_hash:
        return None

    if not verify_password(password, user.password_hash):
        return None

    active_roles = [
        user_role.role
        for user_role in user.roles
        if user_role.role and user_role.role.is_active
    ]

    role_names = sorted({
        role.name for role in active_roles
    })

    permission_codes = sorted({
        role_permission.permission.code
        for role in active_roles
        for role_permission in role.role_permissions
        if role_permission.permission
    })

    token = create_access_token(
        user_id=str(user.id),
        roles=role_names,
        permissions=permission_codes,
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 1800,
        "roles": role_names,
        "permissions": permission_codes,
    }
