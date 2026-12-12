# from fastapi import APIRouter, Request

# from app.schemas.chat import ChatRequest
# from app.schemas.responses import success_response
# from app.services.chat_service import process_chat

# router = APIRouter(
#     prefix="/api/v1/chat",
#     tags=["AI Support Agent"],
# )


# @router.post("/")
# async def chat(
#     payload: ChatRequest,
#     request: Request,
# ):
#     result = await process_chat(
#     message=payload.message,
#     session_id=payload.session_id,
#     )

#     return success_response(
#         data=result,
#         message="AI response generated successfully",
#         request=request,
#     )

from fastapi import APIRouter, Request

from app.schemas.chat import ChatRequest
from app.schemas.responses import success_response
from app.services.chat_service import process_chat

router = APIRouter(
    prefix="/api/v1/chat",
    tags=["AI Support Agent"],
)


@router.post("/")
async def chat(payload: ChatRequest, request: Request):
    result = await process_chat(
        message=payload.message,
        session_id=payload.session_id,
    )

    return success_response(
        data=result,
        message="AI response generated successfully",
        request=request,
    )
