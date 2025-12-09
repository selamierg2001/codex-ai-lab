(async function () {
  const token = localStorage.getItem('token');
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const headers = { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` };
  const chatLog = document.getElementById('chat-log');
  const chatInput = document.getElementById('chat-input');
  const sendBtn = document.getElementById('send-btn');
  const chatStatus = document.getElementById('chat-status');
  const profileForm = document.getElementById('profile-form');
  const usernameInput = document.getElementById('username');
  const photoInput = document.getElementById('photo');
  const profileStatus = document.getElementById('profile-status');
  const notification = document.getElementById('notification');

  if (!token) {
    window.location.href = '/login';
  }

  usernameInput.value = user.username || '';
  photoInput.value = user.profile_photo || '';

  const socket = io({ query: { token } });

  socket.on('new_message', (msg) => {
    if (msg.sender_id === user.id || msg.receiver_id === user.id) {
      appendMessage(msg);
      showNotification('New message');
    }
  });

  function showNotification(text) {
    notification.textContent = text;
    notification.classList.remove('hidden');
    setTimeout(() => notification.classList.add('hidden'), 2500);
  }

  function appendMessage(msg) {
    const entry = document.createElement('div');
    entry.className = 'text-sm border-b border-gray-800 py-1';
    const prefix = msg.sender_id === user.id ? 'You' : 'Admin';
    entry.textContent = `${prefix}: ${msg.payload}`;
    chatLog?.appendChild(entry);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  async function loadMessages() {
    const res = await fetch('/messages/inbox', { headers });
    const messages = await res.json();
    chatLog.innerHTML = '';
    messages.reverse().forEach(appendMessage);
  }

  sendBtn?.addEventListener('click', async () => {
    const payload = chatInput.value;
    const res = await fetch('/messages/send', {
      method: 'POST',
      headers,
      body: JSON.stringify({ receiver_id: 1, payload, message_type: 'text' }),
    });
    const msg = await res.json();
    appendMessage(msg);
    chatInput.value = '';
    chatStatus.textContent = 'Message sent';
  });

  profileForm?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const res = await fetch(`/users/${user.id}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify({ username: usernameInput.value, profile_photo: photoInput.value }),
    });
    const updated = await res.json();
    localStorage.setItem('user', JSON.stringify(updated));
    profileStatus.textContent = 'Profile updated';
  });

  loadMessages();
})();
