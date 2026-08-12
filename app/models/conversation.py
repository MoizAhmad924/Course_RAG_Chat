from datetime import datetime
from pydantic import BaseModel


class Conversation(BaseModel):
    """
    Represents a single row from the `conversations` table.
    Used internally to give type safety to data coming back from Supabase.
    """
    id: str
    session_id: str
    title: str
    created_at: datetime
    updated_at: datetime