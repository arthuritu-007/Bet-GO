// BetGO — perfil del usuario (/me).
import { Router } from 'express';
import { authRequired, hashPassword, publicUser, tokenHash, verifyPassword } from '../auth.js';
import { reqString, optEnum, reqBool01 } from '../validate.js';

export default function meRoutes() {
  const router = Router();

  // GET /me → usuario actual
  router.get('/me', authRequired, (req, res) => {
    res.json(publicUser(req.user));
  });

  // PATCH /me {nombre?, tema?, tour_completado?, modo_inicio?}
  router.patch('/me', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const body = req.body || {};
    const sets = [];
    const params = [];

    if (body.nombre !== undefined) {
      const nombre = reqString(body, 'nombre', { min: 2, max: 80 });
      sets.push('nombre = ?');
      params.push(nombre);
    }
    if (body.tema !== undefined) {
      const tema = optEnum(body, 'tema', ['dark', 'light']);
      sets.push('tema = ?');
      params.push(tema);
    }
    if (body.tour_completado !== undefined) {
      const tour = reqBool01(body, 'tour_completado');
      sets.push('tour_completado = ?');
      params.push(tour);
    }
    if (body.modo_inicio !== undefined) {
      const modo = optEnum(body, 'modo_inicio', ['learn', 'test']);
      sets.push('modo_inicio = ?');
      params.push(modo);
    }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });

    params.push(req.user.id);
    db.prepare(`UPDATE usuarios SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    const user = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(req.user.id);
    return res.json(publicUser(user));
  });

  // PATCH /me/password {actual, nueva} → 204
  router.patch('/me/password', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const actual = reqString(req.body, 'actual', { min: 1, max: 128 });
    const nueva = reqString(req.body, 'nueva', { min: 8, max: 128 });
    if (!verifyPassword(actual, req.user.password_hash)) {
      return res.status(401).json({ error: 'La contraseña actual no es correcta' });
    }
    db.prepare('UPDATE usuarios SET password_hash = ? WHERE id = ?').run(hashPassword(nueva), req.user.id);
    // La sesión actual se mantiene; las demás caducan al cambiar la contraseña.
    db.prepare('DELETE FROM sesiones WHERE usuario_id = ? AND token_hash != ?').run(req.user.id, tokenHash(req.token));
    return res.status(204).end();
  });

  return router;
}
