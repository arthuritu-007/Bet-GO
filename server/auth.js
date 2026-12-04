// BetGO — autenticación: scrypt + tokens HMAC-SHA256 revocables + middlewares.
import { createHmac, randomBytes, scryptSync, timingSafeEqual, createHash } from 'node:crypto';

export const DEFAULT_TOKEN_SECRET = 'betgo-demo-secret-2026';
const TOKEN_SECRET = process.env.TOKEN_SECRET || DEFAULT_TOKEN_SECRET;
export const TOKEN_TTL_MS = 12 * 60 * 60 * 1000; // 12 h (según docs/API.md)

// --- contraseñas ---

export function hashPassword(password) {
  const salt = randomBytes(16).toString('hex');
  const hash = scryptSync(String(password), salt, 64).toString('hex');
  return `scrypt:${salt}:${hash}`;
}

export function verifyPassword(password, stored) {
  try {
    const parts = String(stored || '').split(':');
    if (parts.length !== 3 || parts[0] !== 'scrypt') return false;
    const [, salt, hashHex] = parts;
    const expected = Buffer.from(hashHex, 'hex');
    if (expected.length === 0) return false;
    const actual = scryptSync(String(password), salt, expected.length);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

// --- tokens ---

export function signToken(userId) {
  const payload = { uid: userId, exp: Date.now() + TOKEN_TTL_MS };
  const body = Buffer.from(JSON.stringify(payload)).toString('base64url');
  const sig = createHmac('sha256', TOKEN_SECRET).update(body).digest('base64url');
  return `${body}.${sig}`;
}

export function verifyToken(token) {
  try {
    const [body, sig] = String(token || '').split('.');
    if (!body || !sig) return null;
    const expected = createHmac('sha256', TOKEN_SECRET).update(body).digest('base64url');
    const a = Buffer.from(sig);
    const b = Buffer.from(expected);
    if (a.length !== b.length || !timingSafeEqual(a, b)) return null;
    const payload = JSON.parse(Buffer.from(body, 'base64url').toString('utf8'));
    if (!payload || typeof payload.uid !== 'number' || typeof payload.exp !== 'number') return null;
    if (payload.exp < Date.now()) return null;
    return payload;
  } catch {
    return null;
  }
}

export function tokenHash(token) {
  return createHash('sha256').update(String(token)).digest('hex');
}

export function createSession(db, userId, token) {
  const exp = new Date(Date.now() + TOKEN_TTL_MS).toISOString();
  db.prepare('INSERT INTO sesiones (usuario_id, token_hash, expira_en) VALUES (?,?,?)').run(
    userId,
    tokenHash(token),
    exp,
  );
}

export function destroySession(db, token) {
  db.prepare('DELETE FROM sesiones WHERE token_hash = ?').run(tokenHash(token));
}

export function publicUser(row) {
  if (!row) return null;
  return {
    id: row.id,
    nombre: row.nombre,
    email: row.email,
    rol: row.rol,
    xp: row.xp,
    nivel: row.nivel,
    racha_dias: row.racha_dias,
    saldo_virtual: row.saldo_virtual,
    tema: row.tema ?? 'dark',
    tour_completado: row.tour_completado ?? 0,
    modo_inicio: row.modo_inicio,
    estado: row.estado,
    ultima_actividad: row.ultima_actividad ?? null,
    creado_en: row.creado_en,
  };
}

// --- rate-limit en memoria (login) ---

const loginAttempts = new Map();

export function loginRateOk(key, max = 10, windowMs = 60_000) {
  const now = Date.now();
  const arr = (loginAttempts.get(key) || []).filter((t) => now - t < windowMs);
  if (arr.length >= max) {
    loginAttempts.set(key, arr);
    return false;
  }
  arr.push(now);
  loginAttempts.set(key, arr);
  return true;
}

// --- middlewares ---

/** Exigencia de autenticación: token válido + sesión existente + usuario activo. */
export function authRequired(req, res, next) {
  const db = req.app.locals.db;
  const header = req.headers.authorization || '';
  const token = header.startsWith('Bearer ') ? header.slice(7).trim() : '';
  if (!token) return res.status(401).json({ error: 'No autenticado' });
  const payload = verifyToken(token);
  if (!payload) return res.status(401).json({ error: 'Token inválido o expirado' });
  const sesion = db.prepare('SELECT id FROM sesiones WHERE token_hash = ?').get(tokenHash(token));
  if (!sesion) return res.status(401).json({ error: 'Sesión revocada' });
  const user = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(payload.uid);
  if (!user) return res.status(401).json({ error: 'Usuario no encontrado' });
  if (user.estado !== 'activo') return res.status(403).json({ error: 'Usuario suspendido' });
  req.user = user;
  req.token = token;
  const touch = req.app.locals.touchActivity;
  if (typeof touch === 'function') touch(user);
  next();
}

/** Autorización por rol. Uso: requireRole('admin','editor') */
export function requireRole(...roles) {
  return (req, res, next) => {
    if (!req.user) return res.status(401).json({ error: 'No autenticado' });
    if (!roles.includes(req.user.rol)) {
      return res.status(403).json({ error: 'Permisos insuficientes' });
    }
    next();
  };
}
