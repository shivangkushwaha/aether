from pydantic import BaseModel, Field


class ReturnRequestCreate(BaseModel):
    reason: str = Field(
        min_length=10,
        max_length=1000,
        description="Reason for requesting a return",
    )