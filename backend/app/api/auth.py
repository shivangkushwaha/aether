
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.auth_service import authenticate_user
from app.db.database import get_db
from app.schemas.auth import LoginRequest
from app.schemas.responses import success_response
from app.core.exceptions import AppException
from app.core.dependencies import (
    get_current_user,
    require_permission,
)
from app.db.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get(
    "/rbac-test",
    dependencies=[
        Depends(require_permission("audit.read"))
    ],
)
async def rbac_test():
    return {
        "message": "RBAC authorization successful"
    }
    
@router.post("/login")
async def login(
    payload: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    result = await authenticate_user(
        db=db,
        email=payload.email,
        password=payload.password,
    )

    if not result:
        raise AppException(
            message="Invalid email or password, or account not verified",
            code="AUTHENTICATION_FAILED",
            status_code=401,
        )

    return success_response(
        data=result,
        message="Login successful",
        request=request,
    )
