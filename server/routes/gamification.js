// BetGO — misiones y logros (/missions, /achievements) + CRUD editor/admin.
import { Router } from 'express';
import { authRequired, requireRole } from '../auth.js';
import { addXp, checkAchievements } from '../xp.js';
import { reqString, optString, reqInt } from '../validate.js';

export default function gamificationRoutes() {
  const router = Router();

  // GET /missions — misiones con progreso y reclamada del usuario
  router.get('/missions', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const rows = db
      .prepare(
        `SELECT m.id, m.tipo, m.titulo, m.descripcion, m.xp, m.objetivo,
                COALESCE(um.progreso, 0) AS progreso,
                COALESCE(um.reclamada, 0) AS reclamada
         FROM misiones m
         LEFT JOIN usuario_misiones um ON um.mision_id = m.id AND um.usuario_id = ?
         ORDER BY m.id`,
      )
      .all(req.user.id);
    res.json(rows);
  });

  // POST /missions/:id/claim — reclama XP si progreso >= objetivo
  router.post('/missions/:id/claim', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    const mision = db.prepare('SELECT * FROM misiones WHERE id = ?').get(id);
    if (!mision) return res.status(404).json({ error: 'Misión no encontrada' });

    const um = db
      .prepare('SELECT * FROM usuario_misiones WHERE usuario_id = ? AND mision_id = ?')
      .get(req.user.id, id);
    const progreso = um?.progreso || 0;
    if (um?.reclamada) return res.status(409).json({ error: 'La misión ya fue reclamada' });
    if (progreso < mision.objetivo) return res.status(409).json({ error: 'La misión aún no está completa' });

    if (um) {
      db.prepare('UPDATE usuario_misiones SET reclamada = 1 WHERE id = ?').run(um.id);
    } else {
      db.prepare('INSERT INTO usuario_misiones (usuario_id, mision_id, progreso, reclamada) VALUES (?,?,?,1)').run(
        req.user.id, id, progreso,
      );
    }
    const gained = addXp(db, req.user.id, mision.xp);
    checkAchievements(db, req.user.id);
    res.json({ xp: gained.xp, nivel: gained.nivel });
  });

  // CRUD misiones (admin/editor)
  router.post('/missions', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const tipo = reqString(req.body, 'tipo', { min: 1, max: 40 });
    const titulo = reqString(req.body, 'titulo', { min: 2, max: 120 });
    const descripcion = optString(req.body, 'descripcion', { max: 500 }) ?? null;
    const xp = reqInt(req.body, 'xp', { min: 0, max: 10000 });
    const objetivo = reqInt(req.body, 'objetivo', { min: 1, max: 10000 });
    const r = db
      .prepare('INSERT INTO misiones (tipo, titulo, descripcion, xp, objetivo) VALUES (?,?,?,?,?)')
      .run(tipo, titulo, descripcion, xp, objetivo);
    const row = db.prepare('SELECT * FROM misiones WHERE id = ?').get(Number(r.lastInsertRowid));
    res.status(201).json(row);
  });

  router.patch('/missions/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const mision = db.prepare('SELECT * FROM misiones WHERE id = ?').get(id);
    if (!mision) return res.status(404).json({ error: 'Misión no encontrada' });
    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.tipo !== undefined) { sets.push('tipo = ?'); params.push(reqString(body, 'tipo', { min: 1, max: 40 })); }
    if (body.titulo !== undefined) { sets.push('titulo = ?'); params.push(reqString(body, 'titulo', { min: 2, max: 120 })); }
    if (body.descripcion !== undefined) { sets.push('descripcion = ?'); params.push(optString(body, 'descripcion', { max: 500 }) ?? null); }
    if (body.xp !== undefined) { sets.push('xp = ?'); params.push(reqInt(body, 'xp', { min: 0, max: 10000 })); }
    if (body.objetivo !== undefined) { sets.push('objetivo = ?'); params.push(reqInt(body, 'objetivo', { min: 1, max: 10000 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    params.push(id);
    db.prepare(`UPDATE misiones SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    res.json(db.prepare('SELECT * FROM misiones WHERE id = ?').get(id));
  });

  router.delete('/missions/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const r = db.prepare('DELETE FROM misiones WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Misión no encontrada' });
    res.status(204).end();
  });

  // GET /achievements — logros con desbloqueado (fecha o null)
  router.get('/achievements', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const rows = db
      .prepare(
        `SELECT l.id, l.codigo, l.titulo, l.descripcion, l.condicion, ul.fecha AS desbloqueado
         FROM logros l
         LEFT JOIN usuario_logros ul ON ul.logro_id = l.id AND ul.usuario_id = ?
         ORDER BY l.id`,
      )
      .all(req.user.id)
      .map((a) => ({ ...a, desbloqueado: a.desbloqueado || null }));
    res.json(rows);
  });

  // CRUD logros (admin/editor)
  router.post('/achievements', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const codigo = reqString(req.body, 'codigo', { min: 1, max: 40 });
    const titulo = reqString(req.body, 'titulo', { min: 2, max: 120 });
    const descripcion = optString(req.body, 'descripcion', { max: 500 }) ?? null;
    const condicion = reqString(req.body, 'condicion', { min: 1, max: 200 });
    if (db.prepare('SELECT 1 FROM logros WHERE codigo = ?').get(codigo)) {
      return res.status(409).json({ error: 'Ya existe un logro con ese código' });
    }
    const r = db
      .prepare('INSERT INTO logros (codigo, titulo, descripcion, condicion) VALUES (?,?,?,?)')
      .run(codigo, titulo, descripcion, condicion);
    res.status(201).json(db.prepare('SELECT * FROM logros WHERE id = ?').get(Number(r.lastInsertRowid)));
  });

  router.patch('/achievements/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const logro = db.prepare('SELECT * FROM logros WHERE id = ?').get(id);
    if (!logro) return res.status(404).json({ error: 'Logro no encontrado' });
    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.codigo !== undefined) { sets.push('codigo = ?'); params.push(reqString(body, 'codigo', { min: 1, max: 40 })); }
    if (body.titulo !== undefined) { sets.push('titulo = ?'); params.push(reqString(body, 'titulo', { min: 2, max: 120 })); }
    if (body.descripcion !== undefined) { sets.push('descripcion = ?'); params.push(optString(body, 'descripcion', { max: 500 }) ?? null); }
    if (body.condicion !== undefined) { sets.push('condicion = ?'); params.push(reqString(body, 'condicion', { min: 1, max: 200 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    params.push(id);
    db.prepare(`UPDATE logros SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    res.json(db.prepare('SELECT * FROM logros WHERE id = ?').get(id));
  });

  router.delete('/achievements/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const r = db.prepare('DELETE FROM logros WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Logro no encontrado' });
    res.status(204).end();
  });

  return router;
}
