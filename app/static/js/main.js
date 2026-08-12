/* =========================================
   CONFIG
   ========================================= */
const CHAT_ENDPOINT = '/chat';
const CONVERSATION_ENDPOINT = '/conversation';
const SESSION_STORAGE_KEY = 'rag_chat_session_id';
const CONVERSATION_STORAGE_KEY = 'rag_chat_conversation_id';

/* =========================================
   STATE
   ========================================= */
let currentConversationId = localStorage.getItem(CONVERSATION_STORAGE_KEY) || null;

/* =========================================
   DOM REFERENCES
   ========================================= */
const messagesEl = document.getElementById('messages');
const typingIndicatorEl = document.getElementById('typingIndicator');
const messageInputEl = document.getElementById('messageInput');
const sendButtonEl = document.getElementById('sendButton');
const sourcesContainerEl = document.getElementById('sourcesContainer');
const newChatButtonEl = document.getElementById('newChatButton');

/* =========================================
   SESSION MANAGEMENT
   ========================================= */
function getSessionId() {
  // A persistent anonymous ID for this browser — not a login.
  // Lets the backend group conversations per-device (per your schema's session_id column).
  let sessionId = localStorage.getItem(SESSION_STORAGE_KEY);
  if (!sessionId) {
    sessionId = crypto.randomUUID();
    localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
  }
  return sessionId;
}

/* =========================================
   RENDERING: MESSAGES
   ========================================= */
function clearEmptyState() {
  const emptyState = messagesEl.querySelector('.empty-state');
  if (emptyState) emptyState.remove();
}

function appendUserMessage(text) {
  clearEmptyState();
  messagesEl.appendChild(buildMessageElement('user', text, 'YOU'));
  scrollMessagesToBottom();
}

function appendBotMessage(text) {
  clearEmptyState();
  messagesEl.appendChild(buildMessageElement('assistant', text, 'BOT'));
  scrollMessagesToBottom();
}

function buildMessageElement(role, text, avatarLabel) {
  const wrapper = document.createElement('div');
  wrapper.className = `message ${role}`;

  const avatar = document.createElement('div');
  avatar.className = 'message-avatar';
  avatar.textContent = avatarLabel;

  const bubble = document.createElement('div');
  bubble.className = 'message-bubble';
  bubble.textContent = text; // textContent, not innerHTML — prevents XSS from message content

  wrapper.appendChild(avatar);
  wrapper.appendChild(bubble);
  return wrapper;
}

function scrollMessagesToBottom() {
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

/* =========================================
   TYPING INDICATOR
   ========================================= */
function showTyping() {
  typingIndicatorEl.classList.add('visible');
  scrollMessagesToBottom();
}

function hideTyping() {
  typingIndicatorEl.classList.remove('visible');
}

/* =========================================
   SOURCES PANEL
   ========================================= */
function updateSources(sources) {
  sourcesContainerEl.innerHTML = '';

  if (!sources || sources.length === 0) {
    sourcesContainerEl.innerHTML = '<p class="sources-empty">No sources available.</p>';
    return;
  }

  sources.forEach(source => sourcesContainerEl.appendChild(buildSourceCard(source)));
}

function buildSourceCard(source) {
  const card = document.createElement('div');
  card.className = 'source-card';

  const score = typeof source.similarity_score === 'number' ? source.similarity_score : 0;
  const litSegments = Math.round(score * 10); // score expected 0.0–1.0 → maps to 10 bars

  card.innerHTML = `
    <div class="source-card-header">
      <span class="source-doc-name">${escapeHtml(source.document_name || 'Unknown document')}</span>
      <span class="source-doc-type">${escapeHtml(source.document_type || 'DOC')}</span>
    </div>
    <div class="source-meta">page ${source.page_number ?? '—'} &middot; score ${score.toFixed(2)}</div>
    <div class="signal-meter">${buildSignalSegments(litSegments)}</div>
    <p class="source-preview">${escapeHtml(source.content_preview || '')}</p>
  `;

  return card;
}

function buildSignalSegments(litCount) {
  let html = '';
  for (let i = 0; i < 10; i++) {
    html += `<span class="segment ${i < litCount ? 'lit' : ''}"></span>`;
  }
  return html;
}

function escapeHtml(str) {
  // Since source content comes from retrieved documents (not typed by the user),
  // we still escape it before injecting via innerHTML, same principle as above.
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

/* =========================================
   CONVERSATION MANAGEMENT
   ========================================= */
function createConversation() {
  // Resets client state for a brand-new conversation.
  // The actual Supabase row is created lazily by the backend the moment
  // the first message is sent with conversation_id = null (see Phase 5).
  currentConversationId = null;
  localStorage.removeItem(CONVERSATION_STORAGE_KEY);

  messagesEl.innerHTML = `
    <div class="empty-state">
      <h2>CHAT.EXE READY</h2>
      <p>Ask a question and I'll search the knowledge base to help answer it.</p>
    </div>
  `;
  updateSources([]);
  messageInputEl.focus();
}

async function loadConversation(conversationId) {
  try {
    const response = await fetch(`${CONVERSATION_ENDPOINT}/${conversationId}`);
    if (!response.ok) throw new Error(`Failed to load conversation: ${response.status}`);

    const data = await response.json();

    currentConversationId = conversationId;
    localStorage.setItem(CONVERSATION_STORAGE_KEY, conversationId);

    messagesEl.innerHTML = '';
    (data.messages || []).forEach(msg => {
      msg.role === 'user' ? appendUserMessage(msg.content) : appendBotMessage(msg.content);
    });

    updateSources(data.sources || []);
  } catch (err) {
    console.error('loadConversation error:', err);
    createConversation(); // fall back to a clean state rather than a broken UI
  }
}

/* =========================================
   SENDING MESSAGES
   ========================================= */
async function sendMessage() {
  const text = messageInputEl.value.trim();
  if (!text) return;

  appendUserMessage(text);
  messageInputEl.value = '';
  autoResizeInput();
  setSendingState(true);
  showTyping();

  try {
    const response = await fetch(CHAT_ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: text,
        conversation_id: currentConversationId,
        session_id: getSessionId(),
      }),
    });

    if (!response.ok) throw new Error(`Chat request failed: ${response.status}`);

    const data = await response.json();

    // Backend creates the conversation on the first message — capture the returned id.
    if (data.conversation_id) {
      currentConversationId = data.conversation_id;
      localStorage.setItem(CONVERSATION_STORAGE_KEY, currentConversationId);
    }

    hideTyping();
    appendBotMessage(data.answer);
    updateSources(data.sources);
  } catch (err) {
    console.error('sendMessage error:', err);
    hideTyping();
    appendBotMessage('Something went wrong reaching the server. Please try again.');
  } finally {
    setSendingState(false);
  }
}

function setSendingState(isSending) {
  sendButtonEl.disabled = isSending;
  messageInputEl.disabled = isSending;
}

/* =========================================
   INPUT BEHAVIOR
   ========================================= */
function autoResizeInput() {
  messageInputEl.style.height = 'auto';
  messageInputEl.style.height = `${messageInputEl.scrollHeight}px`;
}

messageInputEl.addEventListener('input', autoResizeInput);

messageInputEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
  // Shift+Enter is left alone — the browser inserts a newline naturally
});

sendButtonEl.addEventListener('click', sendMessage);

if (newChatButtonEl) {
  newChatButtonEl.addEventListener('click', createConversation);
}

/* =========================================
   INITIALIZATION
   ========================================= */
document.addEventListener('DOMContentLoaded', () => {
  getSessionId(); // ensure an anonymous session id exists from the very first visit

  if (currentConversationId) {
    loadConversation(currentConversationId);
  }
});