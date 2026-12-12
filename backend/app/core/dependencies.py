
import uuid

import jwt
from fastapi import Depends
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppException
from app.core.security import decode_access_token
from app.db.database import get_db
from app.db.models import (
    User,
    Customer,
    UserRole,
    Role,
    RolePermission,
)


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: AsyncSession = Depends(get_db),
) -> User:

    if credentials is None:
        raise AppException(
            message="Authentication required",
            code="AUTHENTICATION_REQUIRED",
            status_code=401,
        )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = uuid.UUID(payload["sub"])

    except (
        jwt.InvalidTokenError,
        ValueError,
        KeyError,
        TypeError,
    ):
        raise AppException(
            message="Invalid or expired access token",
            code="INVALID_TOKEN",
            status_code=401,
        )

    result = await db.execute(
        select(User)
        .where(User.id == user_id)
        .options(
            selectinload(User.roles)
            .selectinload(UserRole.role)
            .selectinload(Role.role_permissions)
            .selectinload(RolePermission.permission)
        )
    )

    user = result.scalar_one_or_none()

    if (
        not user
        or not user.is_active
        or not user.email_verified_at
    ):
        raise AppException(
            message="User account is unavailable",
            code="USER_UNAVAILABLE",
            status_code=401,
        )

    return user


def require_permission(permission_code: str):

    async def permission_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:

        active_roles = [
            user_role.role
            for user_role in current_user.roles
            if user_role.role and user_role.role.is_active
        ]

        # Admin bypasses individual permission checks.
        if any(
            role.name.casefold() == "admin"
            for role in active_roles
        ):
            return current_user

        # Collect current permissions from active roles.
        user_permissions = {
            role_permission.permission.code
            for role in active_roles
            for role_permission in role.role_permissions
            if role_permission.permission
        }

        if permission_code not in user_permissions:
            raise AppException(
                message="You do not have permission to perform this action",
                code="PERMISSION_DENIED",
                status_code=403,
            )

        return current_user

    return permission_checker


async def get_current_customer(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Customer:

    if current_user.user_type != "customer":
        raise AppException(
            message="Customer account required",
            code="CUSTOMER_ACCESS_REQUIRED",
            status_code=403,
        )

    result = await db.execute(
        select(Customer).where(
            Customer.user_id == current_user.id
        )
    )

    customer = result.scalar_one_or_none()

    if not customer or not customer.is_active:
        raise AppException(
            message="Customer account is unavailable",
            code="CUSTOMER_UNAVAILABLE",
            status_code=401,
        )

    return customer
