// BetGO — rutas de autenticación (/auth/*).
import { Router } from 'express';
import {
  hashPassword, verifyPassword, signToken, createSession, destroySession, publicUser, loginRateOk, authRequired,
} from '../auth.js';
import { reqString, reqEmail } from '../validate.js';

export default function authRoutes() {
  const router = Router();

  // POST /auth/register → 201 {token, user}
  router.post('/auth/register', (req, res) => {
    const db = req.app.locals.db;
    const nombre = reqString(req.body, 'nombre', { min: 2, max: 80 });
    const email = reqEmail(req.body);
    const password = reqString(req.body, 'password', { min: 8, max: 128 });

    const exists = db.prepare('SELECT 1 FROM usuarios WHERE email = ?').get(email);
    if (exists) return res.status(409).json({ error: 'El email ya está registrado' });

    const hash = hashPassword(password);
    const result = db
      .prepare("INSERT INTO usuarios (nombre, email, password_hash, rol, xp, nivel, saldo_virtual) VALUES (?,?,?,'usuario',0,1,1000)")
      .run(nombre, email, hash);
    const id = Number(result.lastInsertRowid);
    const token = signToken(id);
    createSession(db, id, token);
    const user = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
    return res.status(201).json({ token, user: publicUser(user) });
  });

  // POST /auth/login → 200 {token, user}
  router.post('/auth/login', (req, res) => {
    const db = req.app.locals.db;
    const email = reqString(req.body, 'email', { min: 3, max: 254 }).toLowerCase();
    const password = reqString(req.body, 'password', { min: 1, max: 128 });

    const ip = req.ip || req.socket?.remoteAddress || 'unknown';
    if (!loginRateOk(`${ip}|${email}`)) {
      return res.status(429).json({ error: 'Demasiados intentos de acceso, inténtalo de nuevo en un minuto' });
    }

    const user = db.prepare('SELECT * FROM usuarios WHERE email = ?').get(email);
    if (!user || !verifyPassword(password, user.password_hash)) {
      return res.status(401).json({ error: 'Credenciales incorrectas' });
    }
    if (user.estado !== 'activo') {
      return res.status(403).json({ error: 'Usuario suspendido' });
    }

    const token = signToken(user.id);
    createSession(db, user.id, token);
    return res.status(200).json({ token, user: publicUser(user) });
  });

  // POST /auth/logout → 204
  router.post('/auth/logout', authRequired, (req, res) => {
    const db = req.app.locals.db;
    destroySession(db, req.token);
    return res.status(204).end();
  });

  return router;
}
