
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import User
from app.core.dependencies import (
    get_current_user,
    require_permission,
)
from app.schemas.approvals import ApprovalDecision
from app.services.approval_service import decide_approval
from app.schemas.responses import success_response

router = APIRouter(
    prefix="/approvals",
    tags=["Approvals"],
)


@router.post(
    "/{approval_id}/decision",
    dependencies=[Depends(require_permission("approval.decide"))],
)
async def submit_approval_decision(
    approval_id: UUID,
    payload: ApprovalDecision,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await decide_approval(
        db=db,
        approval_id=approval_id,
        decision=payload.decision,
        decision_reason=payload.decision_reason,
        reviewed_by=str(current_user.id),
    )

    return success_response(
        data=result,
        message="Approval decision recorded successfully",
        request=request,
    )
