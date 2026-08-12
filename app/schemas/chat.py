from typing import Optional
from pydantic import BaseModel


class ChatRequest(BaseModel):
    """
    Shape of the JSON body the frontend sends to POST /chat.
    conversation_id is Optional because the very first message
    of a new chat has no conversation yet — the backend creates one.
    """
    message: str
    conversation_id: Optional[str] = None
    session_id: str


class SourceOut(BaseModel):
    """
    Shape of a single retrieved source, matching the `message_sources`
    table columns (minus internal ids) and exactly what the frontend's
    buildSourceCard() expects.
    """
    document_name: Optional[str] = None
    document_type: Optional[str] = None
    page_number: Optional[int] = None
    similarity_score: Optional[float] = None
    content_preview: Optional[str] = None


class ChatResponse(BaseModel):
    """Shape of the JSON returned by POST /chat."""
    answer: str
    conversation_id: str
    sources: list[SourceOut]