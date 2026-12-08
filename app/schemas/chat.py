
from typing import Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(
        min_length=1,
        description="The student's message."
    )

    session_id: str = Field(
        min_length=1,
        description="Unique conversation identifier."
    )


class ChatResponse(BaseModel):
    success: bool
    session_id: str
    response: str | None = None
    trace: dict[str, Any]
    duration_ms: float
