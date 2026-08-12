from pydantic import BaseModel

from app.schemas.chat import SourceOut


class MessageOut(BaseModel):
    """A single message as returned by GET /conversation/{id}."""
    role: str
    content: str


class ConversationHistoryResponse(BaseModel):
    """
    Shape returned by GET /conversation/{id}.
    `sources` holds only the sources for the latest assistant message,
    matching the "only display sources for the latest answer" requirement.
    """
    conversation_id: str
    messages: list[MessageOut]
    sources: list[SourceOut]