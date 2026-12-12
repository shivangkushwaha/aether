from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.services.customer_service import (
    get_customer_by_email,
    get_customer_tickets,
)
from app.schemas.responses import success_response
from app.core.exceptions import AppException

from app.core.dependencies import get_current_customer
from app.db.models import Customer

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/{email}")
async def read_customer(
    email: str,
    request: Request,
    current_customer: Customer = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db),
):
    if email.lower() != current_customer.email.lower():
        raise AppException(
            message="You cannot access another customer's data",
            code="FORBIDDEN",
            status_code=403,
        )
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


@router.get("/{email}/tickets")
async def read_customer_tickets(
    email: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
):
    if email.lower() != current_customer.email.lower():
        raise AppException(
            message="You cannot access another customer's data",
            code="FORBIDDEN",
            status_code=403,
        )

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