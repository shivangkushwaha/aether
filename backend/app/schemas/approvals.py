from typing import Literal

from pydantic import BaseModel, Field


class ApprovalDecision(BaseModel):
    decision: Literal["approve", "reject"]
    decision_reason: str = Field(
        min_length=3,
        max_length=1000,
    )
    reviewed_by: str = Field(
        min_length=2,
        max_length=150,
    )