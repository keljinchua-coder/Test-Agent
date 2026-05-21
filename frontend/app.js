let selectedPhone = null;
let agentActive = true;
let allContacts = [];
let chatPollTimer = null;

// ── Contacts ─────────────────────────────────────────────────────────────────

async function loadContacts() {
  try {
    const res = await fetch('/api/contacts');
    allContacts = await res.json();
    renderContacts(allContacts);
  } catch (e) {
    console.error('Failed to load contacts', e);
  }
}

function renderContacts(list) {
  const el = document.getElementById('contacts-list');
  if (!list.length) {
    el.innerHTML = '<p class="p-4 text-center text-sm text-gray-400">No conversations yet</p>';
    return;
  }
  el.innerHTML = list.map(c => `
    <div onclick="selectContact('${esc(c.phone_number)}', '${esc(c.name)}', ${c.agent_active})"
      class="px-4 py-3 border-b border-gray-50 cursor-pointer hover:bg-green-50 transition-colors
             ${c.phone_number === selectedPhone ? 'bg-green-50 border-l-4 border-l-green-500' : 'border-l-4 border-l-transparent'}">
      <div class="flex items-center justify-between mb-0.5">
        <span class="font-medium text-sm text-gray-800 truncate">${esc(c.name)}</span>
        <span class="text-xs text-gray-400 shrink-0 ml-2">${fmtTime(c.last_seen)}</span>
      </div>
      <div class="flex items-center justify-between gap-2">
        <span class="text-xs text-gray-500 truncate">${esc(c.last_message || '')}</span>
        <span class="shrink-0 text-xs px-2 py-0.5 rounded-full
          ${c.agent_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'}">
          ${c.agent_active ? 'AI on' : 'paused'}
        </span>
      </div>
    </div>
  `).join('');
}

// ── Chat ──────────────────────────────────────────────────────────────────────

async function selectContact(phone, name, active) {
  selectedPhone = phone;
  agentActive = active;

  document.getElementById('no-chat').classList.add('hidden');
  document.getElementById('chat-area').classList.remove('hidden');
  document.getElementById('chat-name').textContent = name !== phone ? name : phone;
  document.getElementById('chat-phone').textContent = phone;

  updateToggleBtn();
  renderContacts(allContacts);   // re-render to apply highlight
  await loadMessages();

  clearInterval(chatPollTimer);
  chatPollTimer = setInterval(loadMessages, 3000);
}

async function loadMessages() {
  if (!selectedPhone) return;
  try {
    const res = await fetch(`/api/messages/${encodeURIComponent(selectedPhone)}`);
    const msgs = await res.json();
    const el = document.getElementById('chat-messages');
    const atBottom = el.scrollHeight - el.scrollTop <= el.clientHeight + 60;

    el.innerHTML = msgs.map(m => `
      <div class="flex ${m.role === 'assistant' ? 'justify-end' : 'justify-start'}">
        <div class="max-w-sm px-4 py-2 rounded-2xl text-sm shadow-sm
          ${m.role === 'assistant'
            ? 'bg-green-500 text-white rounded-br-none'
            : 'bg-white text-gray-800 rounded-bl-none'}">
          <p class="whitespace-pre-wrap">${escHtml(m.content)}</p>
          <p class="text-xs mt-1 opacity-60 text-right">${fmtTime(m.timestamp)}</p>
        </div>
      </div>
    `).join('');

    if (atBottom) el.scrollTop = el.scrollHeight;
  } catch (e) {
    console.error('Failed to load messages', e);
  }
}

async function sendManual() {
  const input = document.getElementById('msg-input');
  const text = input.value.trim();
  if (!text || !selectedPhone) return;
  input.value = '';
  try {
    await fetch('/api/send', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone_number: selectedPhone, text }),
    });
    await loadMessages();
    await loadContacts();
  } catch (e) {
    console.error('Send failed', e);
  }
}

async function toggleAgent() {
  try {
    const res = await fetch(`/api/toggle-agent/${encodeURIComponent(selectedPhone)}`, { method: 'POST' });
    const data = await res.json();
    agentActive = data.agent_active;
    updateToggleBtn();
    await loadContacts();
  } catch (e) {
    console.error('Toggle failed', e);
  }
}

function updateToggleBtn() {
  const btn = document.getElementById('toggle-btn');
  if (agentActive) {
    btn.textContent = 'Pause AI';
    btn.className = 'px-4 py-1.5 rounded-full text-sm font-medium bg-yellow-100 text-yellow-700 hover:bg-yellow-200 transition-colors';
  } else {
    btn.textContent = 'Resume AI';
    btn.className = 'px-4 py-1.5 rounded-full text-sm font-medium bg-green-100 text-green-700 hover:bg-green-200 transition-colors';
  }
}

// ── Search ────────────────────────────────────────────────────────────────────

document.getElementById('search').addEventListener('input', e => {
  const q = e.target.value.toLowerCase();
  renderContacts(allContacts.filter(c =>
    c.phone_number.includes(q) || (c.name || '').toLowerCase().includes(q)
  ));
});

// ── Helpers ───────────────────────────────────────────────────────────────────

function fmtTime(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  const now = new Date();
  if (d.toDateString() === now.toDateString())
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  return d.toLocaleDateString([], { month: 'short', day: 'numeric' });
}

function escHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function esc(s) { return String(s || '').replace(/'/g, "\\'"); }

// ── Boot ──────────────────────────────────────────────────────────────────────

loadContacts();
setInterval(loadContacts, 5000);
