// BetGO — administración (/admin/*) y configuración (/config).
import { Router } from 'express';
import { authRequired, requireRole, publicUser } from '../auth.js';
import { syncNivel } from '../xp.js';
import {
  reqString, optString, reqEnum, reqNumber, optEnum, queryEnum, queryText,
} from '../validate.js';

const CONFIG_KEY_RE = /^[a-z0-9_.:]{1,60}$/;

export default function adminRoutes() {
  const router = Router();

  // GET /admin/metrics (admin)
  router.get('/admin/metrics', authRequired, requireRole('admin'), (req, res) => {
    const db = req.app.locals.db;
    const usuarios = db.prepare('SELECT COUNT(*) AS n FROM usuarios').get().n;
    const activos = db.prepare("SELECT COUNT(*) AS n FROM usuarios WHERE estado = 'activo'").get().n;
    const xpMedio = db.prepare('SELECT COALESCE(AVG(xp), 0) AS v FROM usuarios').get().v;
    const lecciones = db.prepare('SELECT COUNT(*) AS n FROM lecciones').get().n;
    const simulaciones = db.prepare('SELECT COUNT(*) AS n FROM simulaciones').get().n;
    res.json({
      usuarios,
      activos,
      xp_medio: Math.round(xpMedio * 10) / 10,
      lecciones,
      simulaciones,
    });
  });

  // GET /admin/users (admin) — sin hashes, con filtros rol/estado/q
  router.get('/admin/users', authRequired, requireRole('admin'), (req, res) => {
    const db = req.app.locals.db;
    const rol = queryEnum(req.query.rol, 'rol', ['usuario', 'editor', 'admin']);
    const estado = queryEnum(req.query.estado, 'estado', ['activo', 'suspendido']);
    const q = queryText(req.query.q, 'q', { max: 120 });

    const where = [];
    const params = [];
    if (rol) { where.push('rol = ?'); params.push(rol); }
    if (estado) { where.push('estado = ?'); params.push(estado); }
    if (q) {
      where.push('(nombre LIKE ? OR email LIKE ?)');
      params.push(`%${q}%`, `%${q}%`);
    }
    const sql = `SELECT * FROM usuarios ${where.length ? `WHERE ${where.join(' AND ')}` : ''} ORDER BY id`;
    res.json(db.prepare(sql).all(...params).map(publicUser));
  });

  // PATCH /admin/users/:id {nombre?, rol?, estado?, saldo_virtual?, xp?}
  router.patch('/admin/users/:id', authRequired, requireRole('admin'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    const user = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
    if (!user) return res.status(404).json({ error: 'Usuario no encontrado' });

    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.nombre !== undefined) { sets.push('nombre = ?'); params.push(reqString(body, 'nombre', { min: 2, max: 80 })); }
    if (body.rol !== undefined) { sets.push('rol = ?'); params.push(reqEnum(body, 'rol', ['usuario', 'editor', 'admin'])); }
    if (body.estado !== undefined) { sets.push('estado = ?'); params.push(reqEnum(body, 'estado', ['activo', 'suspendido'])); }
    if (body.saldo_virtual !== undefined) { sets.push('saldo_virtual = ?'); params.push(reqNumber(body, 'saldo_virtual', { min: 0, max: 10_000_000 })); }
    if (body.xp !== undefined) { sets.push('xp = ?'); params.push(reqNumber(body, 'xp', { min: 0, max: 10_000_000 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });

    params.push(id);
    db.prepare(`UPDATE usuarios SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    if (body.xp !== undefined) syncNivel(db, id);
    res.json(publicUser(db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id)));
  });

  // DELETE /admin/users/:id — baja física (con cascade de datos propios)
  router.delete('/admin/users/:id', authRequired, requireRole('admin'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    if (id === req.user.id) return res.status(409).json({ error: 'No puedes eliminar tu propia cuenta' });
    const r = db.prepare('DELETE FROM usuarios WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Usuario no encontrado' });
    res.status(204).end();
  });

  // GET /admin/simulations (admin) — todas las simulaciones
  router.get('/admin/simulations', authRequired, requireRole('admin'), (req, res) => {
    const db = req.app.locals.db;
    const rows = db
      .prepare(
        `SELECT s.*, u.email AS usuario_email, u.nombre AS usuario_nombre,
                p.equipo_local, p.equipo_visit, p.liga
         FROM simulaciones s
         JOIN usuarios u ON u.id = s.usuario_id
         JOIN partidos p ON p.id = s.partido_id
         ORDER BY s.fecha DESC`,
      )
      .all();
    res.json(rows);
  });

  // GET /config (auth) — configuración del sistema
  router.get('/config', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const out = {};
    for (const row of db.prepare('SELECT clave, valor FROM configuracion ORDER BY clave').all()) {
      out[row.clave] = row.valor;
    }
    res.json(out);
  });

  // PATCH /config (admin) — pares clave/valor validados
  router.patch('/config', authRequired, requireRole('admin'), (req, res) => {
    const db = req.app.locals.db;
    const body = req.body || {};
    const entries = Object.entries(body);
    if (entries.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    const upsert = db.prepare(
      'INSERT INTO configuracion (clave, valor) VALUES (?,?) ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor',
    );
    for (const [clave, valor] of entries) {
      if (typeof clave !== 'string' || !CONFIG_KEY_RE.test(clave)) {
        return res.status(400).json({ error: `Clave inválida: ${String(clave).slice(0, 40)}` });
      }
      if (typeof valor !== 'string' || valor.length > 200) {
        return res.status(400).json({ error: `Valor inválido para '${clave}'` });
      }
      upsert.run(clave, valor);
    }
    const out = {};
    for (const row of db.prepare('SELECT clave, valor FROM configuracion ORDER BY clave').all()) {
      out[row.clave] = row.valor;
    }
    res.json(out);
  });

  return router;
}
