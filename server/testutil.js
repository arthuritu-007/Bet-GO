// Utilidades comunes para los tests del backend (no es un archivo de tests).
import { createApp } from './index.js';

export async function startTestServer() {
  const app = createApp({ dbPath: ':memory:' });
  const server = app.listen(0);
  await new Promise((resolve) => server.once('listening', resolve));
  const { port } = server.address();
  const base = `http://127.0.0.1:${port}/api`;
  const db = app.locals.db;

  async function req(path, { method = 'GET', body, token, headers } = {}) {
    const h = { 'Content-Type': 'application/json', ...(headers || {}) };
    if (token) h.Authorization = `Bearer ${token}`;
    const res = await fetch(base + path, {
      method,
      headers: h,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
    let data = null;
    if (res.status !== 204) {
      data = await res.json().catch(() => null);
    }
    return { status: res.status, data, res };
  }

  async function register(overrides = {}) {
    const nombre = overrides.nombre || `User ${Math.random().toString(36).slice(2, 8)}`;
    const email = overrides.email || `u${Date.now()}-${Math.random().toString(36).slice(2, 8)}@betgo.test`;
    const password = overrides.password || 'Password123!';
    const r = await req('/auth/register', { method: 'POST', body: { nombre, email, password } });
    return { ...r, email, password, nombre };
  }

  async function login(email, password) {
    return req('/auth/login', { method: 'POST', body: { email, password } });
  }

  return {
    app,
    server,
    db,
    base,
    req,
    register,
    login,
    close: () => new Promise((resolve) => server.close(resolve)),
  };
}

export function espnEvent({ id, state = 'post', name = 'STATUS_FINAL', home = 'Real Madrid', away = 'Barcelona', hs = '2', as = '1', date } = {}) {
  // Fecha coherente con el estado: los programados deben estar en el futuro,
  // los finalizados en el pasado (la lógica de estados reclasifica los caducados).
  const auto =
    state === 'pre'
      ? new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString()
      : state === 'in'
        ? new Date(Date.now() - 30 * 60 * 1000).toISOString()
        : new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString()
  return {
    id,
    date: date || auto,
    status: { type: { state, name } },
    competitions: [
      {
        competitors: [
          {
            homeAway: 'home',
            score: hs,
            team: { displayName: home, abbreviation: 'HOM', logo: 'https://a.espncdn.com/i/teamlogos/soccer/500/home.png', color: '112233' },
          },
          {
            homeAway: 'away',
            score: as,
            team: { displayName: away, abbreviation: 'AWY', logo: 'https://a.espncdn.com/i/teamlogos/soccer/500/away.png', color: '445566' },
          },
        ],
        odds: [
          {
            moneyline: {
              home: { odds: '-105' },
              draw: { odds: '+220' },
              away: { odds: '+260' },
            },
          },
        ],
      },
    ],
  };
}

/** Intercepta las peticiones a ESPN dejando pasar el resto (fetch del propio test). */
export function mockEspnFetch(eventsBySlug = {}) {
  const realFetch = globalThis.fetch;
  globalThis.fetch = async (url, opts) => {
    const u = String(url);
    if (u.includes('site.api.espn.com')) {
      const slug = Object.keys(eventsBySlug).find((s) => u.includes(`/sports/${s}/scoreboard`));
      const events = slug ? eventsBySlug[slug] : [];
      return {
        ok: true,
        status: 200,
        json: async () => ({ events }),
      };
    }
    return realFetch(url, opts);
  };
  return () => {
    globalThis.fetch = realFetch;
  };
}
