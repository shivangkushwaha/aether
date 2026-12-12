
from typing import Literal

from pydantic import BaseModel, Field


class SupportTicketCreate(BaseModel):
    subject: str = Field(min_length=5, max_length=255)
    description: str = Field(min_length=10, max_length=5000)
    priority: Literal["low", "medium", "high"] = "medium"


class SupportTicketResponse(BaseModel):
    id: str
    subject: str
    description: str
    status: str
    priority: str
