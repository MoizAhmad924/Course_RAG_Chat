from datetime import datetime, timezone

from app.database.supabase_client import get_supabase_client
from app.models.conversation import Conversation


def create_conversation(session_id: str, title: str = "New Conversation") -> Conversation:
    """
    Inserts a new conversation row and returns it as a typed Conversation object.
    """
    client = get_supabase_client()
    response = (
        client.table("conversations")
        .insert({"session_id": session_id, "title": title})
        .execute()
    )
    return Conversation(**response.data[0])


def get_conversation(conversation_id: str) -> Conversation | None:
    """
    Fetches a single conversation by id. Returns None if it doesn't exist,
    letting the caller decide how to handle a missing conversation
    (e.g. return 404 in the API layer).
    """
    client = get_supabase_client()
    response = (
        client.table("conversations")
        .select("*")
        .eq("id", conversation_id)
        .execute()
    )
    if not response.data:
        return None
    return Conversation(**response.data[0])


def touch_conversation(conversation_id: str) -> None:
    """
    Updates `updated_at` to now — called every time a new message is added,
    so conversations can be sorted by most-recently-active.
    """
    client = get_supabase_client()
    client.table("conversations").update(
        {"updated_at": datetime.now(timezone.utc).isoformat()}
    ).eq("id", conversation_id).execute()