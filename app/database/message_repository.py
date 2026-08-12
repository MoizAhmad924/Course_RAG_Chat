from app.database.supabase_client import get_supabase_client
from app.models.message import Message, MessageSource


def save_message(conversation_id: str, role: str, content: str) -> Message:
    """
    Inserts a message (user or assistant) into the `messages` table.
    """
    client = get_supabase_client()
    response = (
        client.table("messages")
        .insert({
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
        })
        .execute()
    )
    return Message(**response.data[0])


def get_messages(conversation_id: str) -> list[Message]:
    """
    Retrieves the full message history for a conversation, ordered chronologically.
    This is what gets passed into the LangChain chain in Phase 6.
    """
    client = get_supabase_client()
    response = (
        client.table("messages")
        .select("*")
        .eq("conversation_id", conversation_id)
        .order("created_at", desc=False)
        .execute()
    )
    return [Message(**row) for row in response.data]


def save_message_sources(message_id: str, sources: list[dict]) -> list[MessageSource]:
    """
    Bulk-inserts retrieved RAG sources tied to a specific assistant message.
    `sources` is a list of dicts matching the message_sources schema —
    this is what Phase 6 will populate from the RAG pipeline's retrieved chunks.
    """
    if not sources:
        return []

    client = get_supabase_client()
    rows = [{**s, "message_id": message_id} for s in sources]
    response = client.table("message_sources").insert(rows).execute()
    return [MessageSource(**row) for row in response.data]


def get_latest_message_sources(conversation_id: str) -> list[MessageSource]:
    """
    Fetches sources for the most recent assistant message in a conversation —
    used to populate the sources panel on page load / conversation switch.
    """
    client = get_supabase_client()

    latest_assistant_msg = (
        client.table("messages")
        .select("id")
        .eq("conversation_id", conversation_id)
        .eq("role", "assistant")
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )
    if not latest_assistant_msg.data:
        return []

    message_id = latest_assistant_msg.data[0]["id"]
    response = (
        client.table("message_sources")
        .select("*")
        .eq("message_id", message_id)
        .execute()
    )
    return [MessageSource(**row) for row in response.data]