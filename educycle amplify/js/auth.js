/* Account authentication is handled by the Flask API; localStorage is not used for sessions. */
const me = () => API.state.user || null;
const requireLogin = () => {
  if (me()) return true;
  toast('Log in to continue', 'err');
  setTimeout(() => location.href = R + 'login.html', 900);
  return false;
};
const logout = async () => {
  try {
    if (API.token()) await API.post('/auth/logout');
  } catch (error) {
    console.warn('Server logout could not be confirmed:', error);
  } finally {
    API.setToken(null);
    API.state.user = null;
    location.href = R + 'index.html';
  }
};
const V = {
  req: v => v ? '' : 'This field is required',
  email: v => /^\S+@\S+\.\S+$/.test(v) ? '' : 'Enter a valid email address',
  min: n => v => !v || v.length >= n ? '' : `Use at least ${n} characters`,
  match: f => (v, fd) => v === fd[f] ? '' : 'Passwords do not match'
};
const F = (n, l, t = 'text', x = '') => `<div class="fg"><label for="${n}">${l}</label><input id="${n}" name="${n}" type="${t}" ${x}><small class="err" data-for="${n}"></small></div>`;
const SEL = (n, l, o) => `<div class="fg"><label for="${n}">${l}</label><select id="${n}" name="${n}"><option value="">Select…</option>${o.map(v => `<option>${v}</option>`).join('')}</select><small class="err" data-for="${n}"></small></div>`;
function check(form, rules) {
  let ok = true;
  const fd = Object.fromEntries(new FormData(form));
  $$('.err', form).forEach(e => {
    const n = e.dataset.for, v = fd[n]?.trim?.() ?? '';
    const message = (rules[n] || []).map(f => f(v, fd)).find(Boolean);
    e.textContent = message || '';
    if (message) ok = false;
  });
  if (ok) Object.keys(fd).forEach(k => { if (typeof fd[k] === 'string') fd[k] = fd[k].trim(); });
  return ok && fd;
}
function showApiError(error, form) {
  let shown = false;
  Object.entries(error.fields || {}).forEach(([field, message]) => {
    const target = form.querySelector(`[data-for="${field}"]`);
    if (target) { target.textContent = message; shown = true; }
  });
  if (!shown) toast(error.message || 'The request could not be completed.', 'err');
}
function setBusy(form, busy, label) {
  const button = form.querySelector('button[type="submit"]');
  if (!button) return;
  if (busy) {
    button.dataset.originalText = button.textContent;
    button.disabled = true;
    button.textContent = label;
  } else {
    button.disabled = false;
    button.textContent = button.dataset.originalText || button.textContent;
  }
}
const demoNote = () => MODE() === 'live'
  ? '<p class="muted">Live Mode: account access is verified by the EduCycle server. New registrations may be paused by the platform administrator.</p>'
  : '<p class="muted">Demo Mode: accounts are created and checked by Flask using the MySQL database. Demo listings and transactions are sample data.</p>';

PAGES.login = () => {
  $('#app').innerHTML = `<div class="auth card"><h1>Welcome back</h1><p class="muted">Log in to borrow, lend and donate books.</p><form id="f" novalidate>${F('email', 'Email', 'email', 'autocomplete="email"')}${F('password', 'Password', 'password', 'autocomplete="current-password"')}<button class="btn" type="submit">Log in</button></form><p><a href="forgot-password.html">Forgot password?</a> · <a href="register.html">Create an account</a></p>${demoNote()}</div>`;
  $('#f').onsubmit = async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const data = check(form, { email: [V.req, V.email], password: [V.req] });
    if (!data) return;
    setBusy(form, true, 'Logging in…');
    try {
      const result = await API.post('/auth/login', { email: data.email.toLowerCase(), password: data.password });
      API.setToken(result.token);
      API.state.user = result.user;
      toast('Login successful');
      location.href = result.user?.role === 'admin' ? 'admin/admin-dashboard.html' : 'dashboard.html';
    } catch (error) {
      showApiError(error, form);
      setBusy(form, false);
    }
  };
};

PAGES.register = () => {
  $('#app').innerHTML = `<div class="auth card"><h1>Join EduCycle</h1><p class="muted">Share a Book, Shape a Future.</p><form id="f" novalidate>${F('name', 'Full name', 'text', 'autocomplete="name"')}${F('email', 'Email', 'email', 'autocomplete="email"')}${F('password', 'Password', 'password', 'autocomplete="new-password"')}${F('confirm', 'Confirm password', 'password', 'autocomplete="new-password"')}${SEL('type', 'I am a', ['Student', 'Lender', 'Donor'])}${F('loc', 'Location (city)', 'text', 'autocomplete="address-level2"')}<button class="btn" type="submit">Create account</button></form><p>Already registered? <a href="login.html">Log in</a></p>${demoNote()}</div>`;
  $('#f').onsubmit = async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const data = check(form, {
      name: [V.req, V.min(3)],
      email: [V.req, V.email],
      password: [V.req, V.min(8)],
      confirm: [V.req, V.match('password')],
      type: [V.req],
      loc: [V.req]
    });
    if (!data) return;
    setBusy(form, true, 'Creating account…');
    try {
      const result = await API.post('/auth/register', {
        name: data.name,
        email: data.email.toLowerCase(),
        password: data.password,
        confirm: data.confirm,
        type: data.type,
        loc: data.loc
      });
      API.setToken(result.token);
      API.state.user = result.user;
      toast('Account created successfully');
      location.href = 'dashboard.html';
    } catch (error) {
      showApiError(error, form);
      setBusy(form, false);
    }
  };
};

PAGES.forgot = () => {
  $('#app').innerHTML = `<div class="auth card"><h1>Reset password</h1><p class="muted">Password reset by email is not connected yet. Contact the platform administrator for account help.</p><p><a href="login.html">Back to log in</a></p></div>`;
};
