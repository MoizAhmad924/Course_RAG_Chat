from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.conversation import ConversationHistoryResponse
from app.services import chat_service

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def post_chat(request: ChatRequest):
    """
    Receives a user message, returns the assistant's answer + sources.
    All actual logic lives in chat_service — this function only
    translates HTTP <-> service call.
    """
    return chat_service.handle_chat_message(request)


@router.get("/conversation/{conversation_id}", response_model=ConversationHistoryResponse)
def get_conversation(conversation_id: str):
    """
    Returns full message history + latest sources for a conversation.
    404s if the conversation doesn't exist — matches standard REST semantics.
    """
    result = chat_service.get_conversation_history(conversation_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return result