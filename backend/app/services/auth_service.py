
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Customer
from app.core.security import verify_password, create_access_token


async def authenticate_customer(
    db: AsyncSession,
    email: str,
    password: str,
):
    result = await db.execute(
        select(Customer).where(Customer.email == email)
    )

    customer = result.scalar_one_or_none()

    if not customer:
        return None

    if not customer.is_active:
        return None

    if not customer.email_verified_at:
        return None

    if not customer.password_hash:
        return None

    if not verify_password(password, customer.password_hash):
        return None

    token = create_access_token(str(customer.id))

    return {
        "access_token": token,
        "token_type": "bearer",
    }
