(async function () {
  const token = localStorage.getItem('token');
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const headers = { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` };
  const userList = document.getElementById('user-list');
  const chatLog = document.getElementById('chat-log');
  const chatInput = document.getElementById('chat-input');
  const sendBtn = document.getElementById('send-btn');
  const broadcastBtn = document.getElementById('broadcast-btn');
  const chatStatus = document.getElementById('chat-status');
  const notification = document.getElementById('notification');
  let activeUserId = null;

  if (!token || !user.is_admin) {
    window.location.href = '/login';
  }

  const socket = io({ query: { token } });

  socket.on('new_message', (msg) => {
    if (msg.sender_id === activeUserId || msg.receiver_id === activeUserId) {
      appendMessage(msg);
    }
    showNotification('New message received');
  });

  socket.on('status_update', refreshUsers);

  function showNotification(text) {
    notification.textContent = text;
    notification.classList.remove('hidden');
    setTimeout(() => notification.classList.add('hidden'), 2500);
  }

  function appendMessage(msg) {
    const entry = document.createElement('div');
    entry.className = 'text-sm border-b border-gray-800 py-1';
    entry.textContent = `${msg.sender_id === user.id ? 'You' : 'User'}: ${msg.payload}`;
    chatLog?.appendChild(entry);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  async function refreshUsers() {
    const res = await fetch('/users', { headers });
    const users = await res.json();
    userList.innerHTML = '';
    users
      .filter((u) => u.id !== user.id)
      .forEach((u) => {
        const li = document.createElement('li');
        li.className = 'flex items-center justify-between bg-gray-900 p-2 rounded';
        li.innerHTML = `<span>${u.username}</span><span class="text-xs ${u.status === 'online' ? 'text-green-400' : 'text-red-400'}">${u.status}</span>`;
        li.onclick = () => selectUser(u.id);
        userList.appendChild(li);
      });
  }

  async function loadConversation(id) {
    const res = await fetch(`/messages/conversation/${id}`, { headers });
    const messages = await res.json();
    chatLog.innerHTML = '';
    messages.forEach(appendMessage);
  }

  async function selectUser(id) {
    activeUserId = id;
    await loadConversation(id);
  }

  sendBtn?.addEventListener('click', async () => {
    if (!activeUserId) return;
    const payload = chatInput.value;
    const res = await fetch('/messages/send', {
      method: 'POST',
      headers,
      body: JSON.stringify({ receiver_id: activeUserId, payload, message_type: 'command' }),
    });
    const msg = await res.json();
    appendMessage(msg);
    chatInput.value = '';
    chatStatus.textContent = 'Command sent';
  });

  broadcastBtn?.addEventListener('click', async () => {
    const payload = prompt('Broadcast message');
    if (!payload) return;
    await fetch('/messages/send', {
      method: 'POST',
      headers,
      body: JSON.stringify({ payload, broadcast: true }),
    });
    showNotification('Broadcast dispatched');
  });

  refreshUsers();
})();
