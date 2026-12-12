from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.db.models import (
    ApprovalRequest,
    Refund,
    AgentRun,
    AuditLog,
)


async def decide_approval(
    db: AsyncSession,
    approval_id: UUID,
    decision: str,
    decision_reason: str,
    reviewed_by: str,
):
    # Lock the approval row to prevent concurrent decisions.
    result = await db.execute(
        select(ApprovalRequest)
        .where(ApprovalRequest.id == approval_id)
        .with_for_update()
    )
    approval = result.scalar_one_or_none()

    if not approval:
        raise AppException(
            "Approval request not found",
            "APPROVAL_NOT_FOUND",
            404,
        )

    if approval.status != "pending":
        raise AppException(
            "This approval request has already been decided",
            "APPROVAL_ALREADY_DECIDED",
            409,
        )

    refund_id = approval.payload.get("refund_id")

    if not refund_id:
        raise AppException(
            "Refund reference missing from approval",
            "REFUND_REFERENCE_MISSING",
            409,
        )

    result = await db.execute(
        select(Refund)
        .where(Refund.id == UUID(refund_id))
        .with_for_update()
    )
    refund = result.scalar_one_or_none()

    if not refund or refund.status != "pending_approval":
        raise AppException(
            "Refund is not awaiting approval",
            "REFUND_NOT_PENDING_APPROVAL",
            409,
        )

    result = await db.execute(
        select(AgentRun)
        .where(AgentRun.id == approval.agent_run_id)
        .with_for_update()
    )
    agent_run = result.scalar_one_or_none()

    if not agent_run:
        raise AppException(
            "Associated agent run not found",
            "AGENT_RUN_NOT_FOUND",
            409,
        )

    now = datetime.now(timezone.utc)

    if decision == "approve":
        approval.status = "approved"
        refund.status = "approved"
        agent_run.status = "approved"
    else:
        approval.status = "rejected"
        refund.status = "rejected"
        agent_run.status = "rejected"

    approval.decision_reason = decision_reason
    approval.reviewed_by = reviewed_by
    approval.decided_at = now
    agent_run.completed_at = now

    db.add(
        AuditLog(
            actor_type="human",
            actor_id=reviewed_by,
            action=f"refund.{approval.status}",
            resource_type="refund",
            resource_id=str(refund.id),
            details={
                "approval_id": str(approval.id),
                "decision_reason": decision_reason,
                "amount": str(refund.amount),
            },
        )
    )

    await db.commit()

    return {
        "approval_id": str(approval.id),
        "refund_id": str(refund.id),
        "decision": approval.status,
        "refund_status": refund.status,
        "reviewed_by": approval.reviewed_by,
        "decided_at": approval.decided_at,
    }