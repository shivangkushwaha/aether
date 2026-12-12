
import uuid

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.core.security import decode_access_token
from app.db.database import get_db
from app.db.models import Customer


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_customer(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: AsyncSession = Depends(get_db),
) -> Customer:

    if credentials is None:
        raise AppException(
            message="Authentication required",
            code="AUTHENTICATION_REQUIRED",
            status_code=401,
        )

    try:
        payload = decode_access_token(credentials.credentials)
        customer_id = uuid.UUID(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise AppException(
            message="Invalid or expired access token",
            code="INVALID_TOKEN",
            status_code=401,
        )

    result = await db.execute(
        select(Customer).where(Customer.id == customer_id)
    )

    customer = result.scalar_one_or_none()

    if (
        not customer
        or not customer.is_active
        or not customer.email_verified_at
    ):
        raise AppException(
            message="Customer account is unavailable",
            code="CUSTOMER_UNAVAILABLE",
            status_code=401,
        )

    return customer
