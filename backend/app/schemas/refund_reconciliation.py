
from typing import Literal

from pydantic import BaseModel, Field


class RefundReconciliationRequest(BaseModel):
    outcome: Literal["succeeded", "failed"]
    transaction_id: str | None = Field(
        default=None,
        min_length=3,
        max_length=150,
    )
    reason: str = Field(
        min_length=3,
        max_length=1000,
    )
    reviewed_by: str = Field(
        min_length=2,
        max_length=150,
    )
