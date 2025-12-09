(async function () {
  const form = document.getElementById('login-form');
  const status = document.getElementById('login-status');

  async function login(username, password) {
    const res = await fetch('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) {
      throw new Error((await res.json()).error || 'Login failed');
    }
    return res.json();
  }

  async function register(username, password, isAdmin) {
    const res = await fetch('/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password, is_admin: isAdmin }),
    });
    if (!res.ok) {
      throw new Error((await res.json()).error || 'Register failed');
    }
    return res.json();
  }

  form?.addEventListener('submit', async (e) => {
    e.preventDefault();
    status.textContent = '';
    const formData = new FormData(form);
    const username = formData.get('username');
    const password = formData.get('password');
    const role = formData.get('role');
    const isAdmin = role === 'admin';

    try {
      let data;
      try {
        data = await login(username, password);
      } catch (err) {
        data = await register(username, password, isAdmin);
      }
      localStorage.setItem('token', data.token);
      localStorage.setItem('user', JSON.stringify(data.user));
      window.location.href = isAdmin ? '/admin' : '/dashboard';
    } catch (err) {
      status.textContent = err.message;
    }
  });
})();
