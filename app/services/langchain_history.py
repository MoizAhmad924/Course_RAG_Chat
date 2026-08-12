from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

from app.database import message_repository


class SupabaseChatMessageHistory(BaseChatMessageHistory):
    """
    Adapts our existing `messages` table (Supabase) to LangChain's
    BaseChatMessageHistory interface, so RunnableWithMessageHistory
    can read/write through it instead of its default in-memory store.

    session_id here IS our conversation_id — same identifier, just the
    name LangChain's API expects.
    """

    def __init__(self, session_id: str):
        self.conversation_id = session_id

    @property
    def messages(self) -> list[BaseMessage]:
        """
        Called by RunnableWithMessageHistory before invoking the chain,
        to load prior turns. Converts our stored rows into LangChain's
        message objects (HumanMessage / AIMessage).
        """
        rows = message_repository.get_messages(self.conversation_id)
        result: list[BaseMessage] = []
        for row in rows:
            if row.role == "user":
                result.append(HumanMessage(content=row.content))
            elif row.role == "assistant":
                result.append(AIMessage(content=row.content))
        return result

    def add_message(self, message: BaseMessage) -> None:
        """
        Called by RunnableWithMessageHistory after invoking the chain —
        once for the human input, once for the AI output. We map
        LangChain's message types back to our `role` column values.
        """
        role = "user" if isinstance(message, HumanMessage) else "assistant"
        message_repository.save_message(
            conversation_id=self.conversation_id,
            role=role,
            content=message.content,
        )

    def clear(self) -> None:
        """
        Required by the interface. Not used by our app (we don't expose
        a 'clear conversation' feature yet), but must exist.
        """
        raise NotImplementedError(
            "Clearing history isn't supported — start a new conversation instead."
        )