/* ═══════════════════════════════════════════════════════════
   Falconix — mentor.js
   AI Mentor chat interface
═══════════════════════════════════════════════════════════ */

let chatHistory = [];

// ── Send Message ──────────────────────────────────────────
async function sendMessage() {
  const input = document.getElementById('chatInput');
  const msg   = input.value.trim();
  if (!msg) return;

  input.value = '';
  hideSuggestions();
  appendMessage('user', msg);

  const typingId = showTyping();
  const btn = document.getElementById('sendBtn');
  btn.disabled = true;

  try {
    const res  = await apiFetch('/api/mentor/chat', {
      method: 'POST',
      body  : JSON.stringify({ message: msg, history: chatHistory })
    });
    removeTyping(typingId);

    if (!res) return;
    const data = await res.json();

    if (data.success) {
      appendMessage('assistant', data.response);
      chatHistory.push({ role: 'user',      content: msg });
      chatHistory.push({ role: 'assistant', content: data.response });
      // Keep last 20 turns in memory
      if (chatHistory.length > 20) chatHistory = chatHistory.slice(-20);
    } else {
      appendMessage('assistant', 'Sorry, I had trouble responding. Please try again.');
    }
  } catch (e) {
    removeTyping(typingId);
    appendMessage('assistant', 'Connection error. Please check your network and try again.');
  }

  btn.disabled = false;
  input.focus();
}

function sendSuggestion(btn) {
  document.getElementById('chatInput').value = btn.textContent;
  sendMessage();
}

function hideSuggestions() {
  const pills = document.getElementById('suggestionPills');
  if (pills) pills.style.display = 'none';
}

// ── Append Chat Bubble ────────────────────────────────────
function appendMessage(role, content) {
  const container = document.getElementById('chatContainer');
  const div       = document.createElement('div');
  div.className   = `chat-msg ${role}`;

  const avatar = role === 'assistant' ? '🦅' : '👤';
  // Sanitise line breaks in content
  const formatted = content.replace(/\n/g, '<br>');

  div.innerHTML = `
    <div class="msg-avatar">${avatar}</div>
    <div class="msg-bubble">
      ${role === 'assistant' ? '<strong>Falconix AI</strong>' : ''}
      <p>${formatted}</p>
    </div>`;

  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

// ── Typing Indicator ──────────────────────────────────────
function showTyping() {
  const container = document.getElementById('chatContainer');
  const id        = 'typing-' + Date.now();
  const div       = document.createElement('div');
  div.id          = id;
  div.className   = 'chat-msg assistant';
  div.innerHTML   = `
    <div class="msg-avatar">🦅</div>
    <div class="msg-bubble">
      <div class="typing-indicator">
        <span></span><span></span><span></span>
      </div>
    </div>`;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  return id;
}

function removeTyping(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

// ── Clear Chat ────────────────────────────────────────────
function clearChat() {
  chatHistory = [];
  const container = document.getElementById('chatContainer');
  container.innerHTML = `
    <div class="chat-msg assistant">
      <div class="msg-avatar">🦅</div>
      <div class="msg-bubble">
        <strong>Falconix AI Mentor</strong>
        <p>Chat cleared! I'm ready to help you study. What would you like to explore?</p>
      </div>
    </div>`;
  const pills = document.getElementById('suggestionPills');
  if (pills) pills.style.display = '';
}