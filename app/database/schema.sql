-- =========================================
-- CONVERSATIONS TABLE
-- =========================================
create table if not exists conversations (
    id uuid primary key default gen_random_uuid(),
    session_id text not null,
    title text default 'New Conversation',
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists idx_conversations_session_id
    on conversations (session_id);

-- =========================================
-- MESSAGES TABLE
-- =========================================
create table if not exists messages (
    id uuid primary key default gen_random_uuid(),
    conversation_id uuid not null references conversations (id) on delete cascade,
    role text not null check (role in ('user', 'assistant')),
    content text not null,
    created_at timestamptz not null default now()
);

create index if not exists idx_messages_conversation_id
    on messages (conversation_id);

-- =========================================
-- MESSAGE SOURCES TABLE
-- (retrieved RAG chunks tied to a specific assistant message)
-- =========================================
create table if not exists message_sources (
    id uuid primary key default gen_random_uuid(),
    message_id uuid not null references messages (id) on delete cascade,
    document_name text,
    document_type text,
    page_number integer,
    similarity_score float,
    content_preview text,
    created_at timestamptz not null default now()
);

create index if not exists idx_message_sources_message_id
    on message_sources (message_id);