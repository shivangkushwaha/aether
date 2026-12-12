from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=5000)
    session_id: str | None = Field(
        default=None,
        min_length=10,
        max_length=150,
    )