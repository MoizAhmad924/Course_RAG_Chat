# Course RAG Chat

A chatbot that actually read the course material — and won't pretend it did.

It's an Object-Oriented Programming teaching assistant built on RAG: your course documents are embedded into a vector store, and every answer is grounded in what it retrieves. If the answer isn't in the material, it says "I don't know" instead of inventing one.

## What's inside

- **FastAPI** backend with a small chat UI (Jinja templates + vanilla JS)
- **LangChain** RAG pipeline — history-aware retriever so follow-up questions like *"and why is that?"* still work
- **Chroma** vector store with `BAAI/bge-small-en-v1.5` embeddings
- **Ollama** (`llama3.2`) for local, private inference — no API keys, no per-token bill
- **Supabase** for persisted conversations and message history
- Answers come with **sources**, so you can check its homework

## Quick start

You'll need Python 3.11+, [Ollama](https://ollama.com) running locally, and a Supabase project.

```bash
pip install -r requirements.txt
```

```bash
ollama pull llama3.2
```

Copy `.env.example` to `.env` and fill in your Supabase URL and key, then run the schema in `app/database/schema.sql` against your project.

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/chat` | Send a message, get an answer + sources |
| `GET` | `/conversation/{id}` | Full message history for a conversation |
| `GET` | `/health` | Liveness check |

## Layout

```
app/
├── api/         # HTTP routes only
├── services/    # RAG pipeline + chat logic
├── database/    # Supabase repositories
├── models/      # Domain models
├── schemas/     # Request/response contracts
└── templates/   # Chat UI
```

The routes stay thin on purpose — all the interesting work happens in `services/`.
