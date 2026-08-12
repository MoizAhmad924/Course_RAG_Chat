from app.database import conversation_repository, message_repository
from app.schemas.chat import ChatRequest, ChatResponse, SourceOut
from app.services.langchain_history import SupabaseChatMessageHistory

# =========================================
# RAG PIPELINE STARTS HERE
# =========================================
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from langchain_classic.chains import create_history_aware_retriever

embedding_model = HuggingFaceEmbeddings(

    model_name="BAAI/bge-small-en-v1.5"
)
vectorstore = Chroma(

    persist_directory="chroma_db",

    embedding_function=embedding_model
)

llm = ChatOllama(

    model="llama3.2",

    temperature=0
)

qa_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an Object-Oriented Programming Teaching Assistant.

Use ONLY the provided context.

If the answer isn't in the context,
say you don't know.

Context:
{context}
"""
        ),

        MessagesPlaceholder("chat_history"),

        ("human", "{question}")
    ]
)


retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 4,
        "fetch_k": 20
    }
)
def format_docs(docs):

    return "\n\n".join(

        doc.page_content

        for doc in docs
    )

contextualize_q_system_prompt = """
Given a chat history and the latest user question,
rewrite the latest question so that it can be understood
without the chat history.

Do NOT answer the question.

Only rewrite it if necessary.
"""
contextualize_q_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", contextualize_q_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}")
    ]
)

history_aware_retriever = create_history_aware_retriever(
    llm,
    retriever,
    contextualize_q_prompt
)

rag_chain = (
    {
        "context": lambda x: format_docs(
                history_aware_retriever.invoke(
                {
                    "input": x["question"],
                    "chat_history": x["chat_history"]
                }
                )
        ),
        "question": lambda x: x["question"],
        "chat_history": lambda x: x["chat_history"]
    }
    | qa_prompt
    | llm
    | StrOutputParser()
)
# =========================================
# RAG PIPELINE ENDS HERE
# =========================================


def _get_session_history(session_id: str) -> SupabaseChatMessageHistory:
    """
    Factory function RunnableWithMessageHistory calls internally to get
    a history object for a given session_id (we pass conversation_id as this).
    """
    return SupabaseChatMessageHistory(session_id)


def handle_chat_message(request: ChatRequest) -> ChatResponse:
    """
    Core orchestration for a single chat turn:
      1. Get or create the conversation
      2. Invoke the RAG chain (it reads/writes message history itself
         via SupabaseChatMessageHistory)
      3. Attach sources to the assistant's message (stubbed for now)
      4. Return everything the frontend needs to render
    """

    # --- 1. Get or create conversation ---
    if request.conversation_id:
        conversation = conversation_repository.get_conversation(request.conversation_id)
        if conversation is None:
            conversation = conversation_repository.create_conversation(request.session_id)
    else:
        conversation = conversation_repository.create_conversation(request.session_id)

    conversation_id = conversation.id


    chat_chain = RunnableWithMessageHistory(
        rag_chain,
        _get_session_history,
        input_messages_key="question",
        history_messages_key="chat_history",
    )
    result = chat_chain.invoke(
        {
            "question": request.message
        },
        config={
            "configurable": {
                "session_id": conversation_id
            }
        }
    )
    answer_text = result
    # =========================================
    # RAG PIPELINE ENDS HERE
    # =========================================

    # --- Sources: stubbed until your pipeline returns retrieved chunks ---
    # Once your chain returns source documents, build a list of dicts here
    # matching SourceOut's fields, then persist them the same way Phase 5 did:
    #
    #   assistant_row = message_repository.get_messages(conversation_id)[-1]
    #   message_repository.save_message_sources(assistant_row.id, raw_sources)
    #
    raw_sources: list[dict] = []

    # --- Keep conversation's updated_at fresh for sorting/recency ---
    conversation_repository.touch_conversation(conversation_id)

    return ChatResponse(
        answer=answer_text,
        conversation_id=conversation_id,
        sources=[SourceOut(**s) for s in raw_sources],
    )



def get_conversation_history(conversation_id: str):
    conversation = conversation_repository.get_conversation(conversation_id)
    if conversation is None:
        return None

    messages = message_repository.get_messages(conversation_id)
    latest_sources = message_repository.get_latest_message_sources(conversation_id)

    return {
        "conversation_id": conversation_id,
        "messages": [{"role": m.role, "content": m.content} for m in messages],
        "sources": [
            {
                "document_name": s.document_name,
                "document_type": s.document_type,
                "page_number": s.page_number,
                "similarity_score": s.similarity_score,
                "content_preview": s.content_preview,
            }
            for s in latest_sources
        ],
    }