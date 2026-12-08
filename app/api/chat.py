
from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.agent_runner import run_agent_query


router = APIRouter(prefix="/api", tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = run_agent_query(
        query=request.query,
        session_id=request.session_id
    )

    if not result["success"]:
        raise HTTPException(
            status_code=502,
            detail=result
        )

    return result
