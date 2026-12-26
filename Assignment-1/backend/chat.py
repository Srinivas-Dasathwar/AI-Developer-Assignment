
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.database import (
    save_message,
    get_recent_messages,
    get_chat_history
)

from backend.llm_service import generate_response

router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000
    )

    session_id: str | None = None


@router.post("/chat")
def chat(request: ChatRequest):

    session_id = request.session_id or str(uuid.uuid4())

    # Validate session ID
    if len(session_id) > 100:
        raise HTTPException(
            status_code=400,
            detail="Invalid session ID"
        )

    # Retrieve previous conversation
    history = get_recent_messages(session_id)

    # Add current user message
    history.append({
        "role": "user",
        "content": request.message
    })

    try:
        # Generate AI response
        answer = generate_response(history)

        # Save both messages after successful generation
        save_message(
            session_id,
            "user",
            request.message
        )

        save_message(
            session_id,
            "assistant",
            answer
        )

        return {
            "success": True,
            "session_id": session_id,
            "message": answer,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service is currently unavailable."
        )


@router.get("/chat/history/{session_id}")
def chat_history(session_id: str):

    history = get_chat_history(session_id)

    return {
        "success": True,
        "session_id": session_id,
        "history": history
    }
