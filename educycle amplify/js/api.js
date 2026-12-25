/* EduCycle same-origin Flask API client. Catalogue reads and account auth use the backend. */
const API_BASE_URL =
  ['localhost', '127.0.0.1'].includes(window.location.hostname)
    ? ''
    : 'https://YOUR-BACKEND-DOMAIN';
const API = {
  state: { ready: false, mode: 'demo', books: [], impact: null, user: null },
  token: () => sessionStorage.getItem('educycle_token'),
  setToken(token) {
    if (token) sessionStorage.setItem('educycle_token', token);
    else sessionStorage.removeItem('educycle_token');
  },
  async req(method, path, body) {
    const headers = {};
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    const token = API.token();
    if (token) headers.Authorization = 'Bearer ' + token;
    let response;
    try {
      response = await fetch(API_BASE_URL + '/api' + path, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body)
      });
    } catch (error) {
      const networkError = new Error('Cannot reach the EduCycle backend. Check that Flask is running.');
      networkError.network = true;
      throw networkError;
    }
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const error = new Error(data.error || `Request failed (${response.status})`);
      error.status = response.status;
      error.fields = data.fields || {};
      if (response.status === 401) {
        API.setToken(null);
        API.state.user = null;
      }
      throw error;
    }
    return data;
  },
  get(path) { return API.req('GET', path); },
  post(path, body) { return API.req('POST', path, body || {}); },
  put(path, body) { return API.req('PUT', path, body); },
  del(path) { return API.req('DELETE', path); },
  async bootstrap() {
    const [mode, catalogue, impact] = await Promise.all([
      API.get('/mode'),
      API.get('/books?per_page=50'),
      API.get('/impact')
    ]);
    API.state.mode = mode.mode === 'live' ? 'live' : 'demo';
    API.state.books = (catalogue.items || []).map(book => ({
      ...book,
      added: book.added ? (Date.parse(book.added) || 0) : 0,
      col: '#14532D'
    }));
    API.state.impact = impact;
    API.state.user = null;
    if (API.token()) {
      try {
        const result = await API.get('/auth/me');
        API.state.user = result.user || null;
      } catch (error) {
        // A missing/expired token should not prevent public pages from loading.
        if (error.status !== 401) console.warn('Could not restore EduCycle session:', error);
        API.setToken(null);
        API.state.user = null;
      }
    }
    API.state.ready = true;
    return API.state;
  }
};
