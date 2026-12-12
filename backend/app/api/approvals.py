from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.approvals import ApprovalDecision
from app.services.approval_service import decide_approval
from app.schemas.responses import success_response

router = APIRouter(
    prefix="/approvals",
    tags=["Approvals"],
)


@router.post("/{approval_id}/decision")
async def submit_approval_decision(
    approval_id: UUID,
    payload: ApprovalDecision,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    result = await decide_approval(
        db=db,
        approval_id=approval_id,
        decision=payload.decision,
        decision_reason=payload.decision_reason,
        reviewed_by=payload.reviewed_by,
    )

    return success_response(
        data=result,
        message="Approval decision recorded successfully",
        request=request,
    )