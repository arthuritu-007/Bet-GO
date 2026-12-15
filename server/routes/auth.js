// BetGO — rutas de autenticación (/auth/*).
import { Router } from 'express';
import {
  hashPassword, verifyPassword, signToken, createSession, destroySession, publicUser, loginRateOk, authRequired,
} from '../auth.js';
import { reqString, reqEmail, optString, badRequest } from '../validate.js';
import { enviarCodigoSms, verificarCodigo, codigoPrueba, telefonoPrueba, normalizePhone } from '../sms.js';

export default function authRoutes() {
  const router = Router();

  // POST /auth/sms/send {telefono} → envía (o simula) el código SMS de verificación
  router.post('/auth/sms/send', async (req, res) => {
    const db = req.app.locals.db;
    const telefono = optString(req.body, 'telefono', { max: 24 }) || telefonoPrueba();
    const r = await enviarCodigoSms(db, telefono);
    if (!r.ok) return res.status(400).json({ error: r.error });
    return res.json(r);
  });

  // POST /auth/sms/verify {codigo} → comprueba el código de verificación
  router.post('/auth/sms/verify', (req, res) => {
    const codigo = reqString(req.body, 'codigo', { min: 1, max: 12 });
    if (!verificarCodigo(codigo)) {
      return res.status(400).json({ error: 'Código de verificación incorrecto' });
    }
    return res.json({ ok: true });
  });

  // POST /auth/register → 201 {token, user}
  // Si se envía telefono, exige codigo_sms correcto (verificación SMS por pruebas).
  router.post('/auth/register', (req, res) => {
    const db = req.app.locals.db;
    const nombre = reqString(req.body, 'nombre', { min: 2, max: 80 });
    const email = reqEmail(req.body);
    const password = reqString(req.body, 'password', { min: 8, max: 128 });
    const telefono = optString(req.body, 'telefono', { max: 24 });
    const codigoSms = optString(req.body, 'codigo_sms', { max: 12 });

    if (telefono !== undefined && telefono !== '') {
      if (!normalizePhone(telefono)) badRequest('Teléfono inválido');
      if (!codigoSms) badRequest('Debes indicar el código de verificación SMS');
      if (!verificarCodigo(codigoSms)) {
        return res.status(400).json({ error: 'Código de verificación SMS incorrecto' });
      }
    }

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

  // POST /auth/recover {email, telefono, codigo_sms, password_nueva}
  // Recuperación de contraseña verificada por SMS (mismo código de pruebas).
  router.post('/auth/recover', (req, res) => {
    const db = req.app.locals.db;
    const email = reqEmail(req.body);
    const telefono = reqString(req.body, 'telefono', { min: 1, max: 24 });
    const codigoSms = reqString(req.body, 'codigo_sms', { min: 1, max: 12 });
    const password = reqString(req.body, 'password_nueva', { min: 8, max: 128 });

    if (!normalizePhone(telefono)) badRequest('Teléfono inválido');
    if (!verificarCodigo(codigoSms)) {
      return res.status(400).json({ error: 'Código de verificación SMS incorrecto' });
    }

    const user = db.prepare('SELECT * FROM usuarios WHERE email = ?').get(email);
    if (!user) return res.status(404).json({ error: 'No existe una cuenta con ese correo' });

    const hash = hashPassword(password);
    db.prepare('UPDATE usuarios SET password_hash = ? WHERE id = ?').run(hash, user.id);
    // Cambio de credenciales: invalida sesiones abiertas del usuario.
    db.prepare('DELETE FROM sesiones WHERE usuario_id = ?').run(user.id);
    return res.json({ ok: true, codigo_prueba: codigoPrueba() });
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
