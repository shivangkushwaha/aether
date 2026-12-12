from uuid import UUID, uuid4
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    Order,
    Payment,
    ReturnRequest,
    Refund,
    Conversation,
    AgentRun,
    ApprovalRequest,
    AuditLog,
)
from app.core.exceptions import AppException


async def prepare_refund(
    db: AsyncSession,
    order_number: str,
    customer_id: UUID,
):
    # 1. Find order
    result = await db.execute(
        select(Order).where(
            Order.order_number == order_number
        )
    )
    order = result.scalar_one_or_none()

    if not order:
        raise AppException(
            "Order not found",
            "ORDER_NOT_FOUND",
            404,
        )
    if order.customer_id != customer_id:
        raise AppException(
            "You cannot request a refund for another customer's order",
            "FORBIDDEN",
            403,
        )
    if order.status.lower() != "delivered":
        raise AppException(
            "Only delivered orders can be refunded",
            "ORDER_NOT_DELIVERED",
            409,
        )

    # 2. Find an existing return request
    result = await db.execute(
        select(ReturnRequest).where(
            ReturnRequest.order_id == order.id
        ).limit(1)
    )
    return_request = result.scalar_one_or_none()

    if not return_request or return_request.status != "requested":
        raise AppException(
            "No pending return request found",
            "RETURN_REQUEST_NOT_FOUND",
            409,
        )

    # 3. Find successful payment
    result = await db.execute(
        select(Payment).where(
            Payment.order_id == order.id,
            Payment.status == "successful",
        )
    )
    payment = result.scalar_one_or_none()

    if not payment:
        raise AppException(
            "No successful payment found",
            "PAYMENT_NOT_FOUND",
            409,
        )

    # 4. Prevent duplicate refund preparation
    idempotency_key = f"refund:{order.id}"

    result = await db.execute(
        select(Refund).where(
            Refund.idempotency_key == idempotency_key
        )
    )

    if result.scalar_one_or_none():
        raise AppException(
            "Refund has already been prepared",
            "REFUND_ALREADY_EXISTS",
            409,
        )

    if payment.amount < order.total_amount:
        raise AppException(
            "Successful payment is less than order amount",
            "INVALID_REFUND_AMOUNT",
            409,
        )

    refund_amount = order.total_amount
    now = datetime.now(timezone.utc)

    # 5. Create a conversation for the approval workflow
    conversation = Conversation(
        customer_id=order.customer_id,
        session_id=f"refund-approval-{uuid4()}",
        channel="system",
        status="active",
        title=f"Refund approval - {order.order_number}",
    )

    db.add(conversation)
    await db.flush()

    # 6. Create agent run
    agent_run = AgentRun(
        conversation_id=conversation.id,
        agent_name="refund_approval_workflow",
        status="awaiting_approval",
        input_data={
            "order_number": order.order_number,
            "return_request_id": str(return_request.id),
        },
        output_data={
            "refund_amount": str(refund_amount),
            "status": "awaiting_human_approval",
        },
        started_at=now,
    )

    db.add(agent_run)
    await db.flush()

    # 7. Prepare refund (NOT executed)
    refund = Refund(
        order_id=order.id,
        payment_id=payment.id,
        amount=refund_amount,
        reason=return_request.reason,
        status="pending_approval",
        idempotency_key=idempotency_key,
    )

    db.add(refund)
    await db.flush()

    # 8. Create human approval request
    approval = ApprovalRequest(
        agent_run_id=agent_run.id,
        action_type="refund.issue",
        payload={
            "refund_id": str(refund.id),
            "order_number": order.order_number,
            "amount": str(refund_amount),
            "currency": payment.currency,
            "customer_id": str(order.customer_id),
        },
        status="pending",
        idempotency_key=idempotency_key,
    )

    db.add(approval)

    # 9. Audit log
    audit = AuditLog(
        actor_type="agent",
        actor_id="aether",
        action="refund.approval_requested",
        resource_type="refund",
        resource_id=str(refund.id),
        details={
            "order_number": order.order_number,
            "amount": str(refund_amount),
            "approval_id": str(approval.id),
        },
    )

    db.add(audit)

    # All records committed together
    await db.commit()

    return {
        "refund_id": str(refund.id),
        "approval_id": str(approval.id),
        "agent_run_id": str(agent_run.id),
        "order_number": order.order_number,
        "amount": str(refund_amount),
        "currency": payment.currency,
        "refund_status": refund.status,
        "approval_status": approval.status,
    }