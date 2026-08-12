from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class MessageSource(BaseModel):
    """Represents a row from `message_sources`."""
    id: str
    message_id: str
    document_name: Optional[str] = None
    document_type: Optional[str] = None
    page_number: Optional[int] = None
    similarity_score: Optional[float] = None
    content_preview: Optional[str] = None
    created_at: datetime


class Message(BaseModel):
    """Represents a row from `messages`."""
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: datetime