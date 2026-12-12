
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.services.customer_service import (
    get_customer_by_email,
    get_customer_tickets,
)
from app.schemas.responses import success_response
from app.core.exceptions import AppException
from app.core.dependencies import get_current_user, require_permission
from app.db.models import User, Customer

router = APIRouter(prefix="/customers", tags=["Customers"])


async def enforce_customer_access(
    db: AsyncSession,
    current_user: User,
    requested_email: str,
):
    """Restrict customer accounts to their own customer record."""
    if current_user.user_type != "customer":
        return

    result = await db.execute(
        select(Customer).where(Customer.user_id == current_user.id)
    )
    own_customer = result.scalar_one_or_none()

    if (
        not own_customer
        or own_customer.email.lower() != requested_email.lower()
    ):
        raise AppException(
            message="You cannot access another customer's data",
            code="FORBIDDEN",
            status_code=403,
        )


@router.get(
    "/{email}",
    dependencies=[Depends(require_permission("customer.read"))],
)
async def read_customer(
    email: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await enforce_customer_access(db, current_user, email)

    customer = await get_customer_by_email(db, email)

    if not customer:
        raise AppException(
            message="Customer not found",
            code="CUSTOMER_NOT_FOUND",
            status_code=404,
        )

    data = {
        "id": str(customer.id),
        "full_name": customer.full_name,
        "email": customer.email,
        "phone": customer.phone,
        "is_active": customer.is_active,
        "orders": [
            {
                "order_number": order.order_number,
                "status": order.status,
                "total_amount": order.total_amount,
            }
            for order in customer.orders
        ],
    }

    return success_response(
        data=data,
        message="Customer retrieved successfully",
        request=request,
    )


@router.get(
    "/{email}/tickets",
    dependencies=[Depends(require_permission("ticket.read"))],
)
async def read_customer_tickets(
    email: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await enforce_customer_access(db, current_user, email)

    customer = await get_customer_by_email(db, email)

    if not customer:
        raise AppException(
            message="Customer not found",
            code="CUSTOMER_NOT_FOUND",
            status_code=404,
        )

    tickets = await get_customer_tickets(db, customer.id)

    data = [
        {
            "id": str(ticket.id),
            "subject": ticket.subject,
            "description": ticket.description,
            "status": ticket.status,
            "priority": ticket.priority,
            "created_at": ticket.created_at,
        }
        for ticket in tickets
    ]

    return success_response(
        data=data,
        message="Customer tickets retrieved successfully",
        request=request,
    )
