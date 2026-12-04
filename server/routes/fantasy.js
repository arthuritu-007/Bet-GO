// BetGO — fantasy educativo (/fantasy/*).
import { Router } from 'express';
import { authRequired, requireRole } from '../auth.js';
import { addXp, bumpMission, checkAchievements, unlockAchievementByCode } from '../xp.js';
import {
  reqString, reqEnum, reqNumber, reqIntArray,
} from '../validate.js';

const PRESUPUESTO = 60;

function mapJugador(row) {
  return {
    id: row.id,
    nombre: row.nombre,
    equipo: row.equipo,
    posicion: row.posicion,
    precio: row.precio,
    forma: row.forma,
  };
}

export default function fantasyRoutes() {
  const router = Router();

  // GET /fantasy/players
  router.get('/fantasy/players', authRequired, (req, res) => {
    const db = req.app.locals.db;
    res.json(db.prepare('SELECT * FROM jugadores_fantasy ORDER BY precio DESC, id').all().map(mapJugador));
  });

  // CRUD jugadores (editor/admin)
  router.post('/fantasy/players', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const nombre = reqString(req.body, 'nombre', { min: 2, max: 80 });
    const equipo = reqString(req.body, 'equipo', { min: 1, max: 60 });
    const posicion = reqEnum(req.body, 'posicion', ['POR', 'DEF', 'MED', 'DEL']);
    const precio = reqNumber(req.body, 'precio', { min: 0.5, max: 30 });
    const forma = reqNumber(req.body, 'forma', { min: 0, max: 10 });
    const r = db
      .prepare('INSERT INTO jugadores_fantasy (nombre, equipo, posicion, precio, forma) VALUES (?,?,?,?,?)')
      .run(nombre, equipo, posicion, precio, forma);
    res.status(201).json(mapJugador(db.prepare('SELECT * FROM jugadores_fantasy WHERE id = ?').get(Number(r.lastInsertRowid))));
  });

  router.patch('/fantasy/players/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const jugador = db.prepare('SELECT * FROM jugadores_fantasy WHERE id = ?').get(id);
    if (!jugador) return res.status(404).json({ error: 'Jugador no encontrado' });
    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.nombre !== undefined) { sets.push('nombre = ?'); params.push(reqString(body, 'nombre', { min: 2, max: 80 })); }
    if (body.equipo !== undefined) { sets.push('equipo = ?'); params.push(reqString(body, 'equipo', { min: 1, max: 60 })); }
    if (body.posicion !== undefined) { sets.push('posicion = ?'); params.push(reqEnum(body, 'posicion', ['POR', 'DEF', 'MED', 'DEL'])); }
    if (body.precio !== undefined) { sets.push('precio = ?'); params.push(reqNumber(body, 'precio', { min: 0.5, max: 30 })); }
    if (body.forma !== undefined) { sets.push('forma = ?'); params.push(reqNumber(body, 'forma', { min: 0, max: 10 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    params.push(id);
    db.prepare(`UPDATE jugadores_fantasy SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    res.json(mapJugador(db.prepare('SELECT * FROM jugadores_fantasy WHERE id = ?').get(id)));
  });

  router.delete('/fantasy/players/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const r = db.prepare('DELETE FROM jugadores_fantasy WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Jugador no encontrado' });
    res.status(204).end();
  });

  // GET /fantasy/lineups — plantillas propias
  router.get('/fantasy/lineups', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const rows = db
      .prepare('SELECT id, jugador_ids, creada_en FROM fantasy_lineups WHERE usuario_id = ? ORDER BY creada_en DESC')
      .all(req.user.id)
      .map((l) => ({ id: l.id, jugador_ids: JSON.parse(l.jugador_ids), creada_en: l.creada_en }));
    res.json(rows);
  });

  // POST /fantasy/lineups {jugador_ids:[int]} (1–11, presupuesto 60M) → +12 XP
  router.post('/fantasy/lineups', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const jugadorIds = reqIntArray(req.body, 'jugador_ids', { min: 1, max: 11, itemMin: 1, itemMax: 1_000_000 });
    const unicos = new Set(jugadorIds);
    if (unicos.size !== jugadorIds.length) {
      return res.status(400).json({ error: 'Los jugadores no pueden repetirse' });
    }
    const placeholders = jugadorIds.map(() => '?').join(', ');
    const jugadores = db.prepare(`SELECT * FROM jugadores_fantasy WHERE id IN (${placeholders})`).all(...jugadorIds);
    if (jugadores.length !== jugadorIds.length) {
      return res.status(400).json({ error: 'Algún jugador no existe' });
    }
    const coste = jugadores.reduce((acc, j) => acc + j.precio, 0);
    if (coste > PRESUPUESTO) {
      return res.status(400).json({ error: `La plantilla supera el presupuesto de ${PRESUPUESTO}M` });
    }

    const r = db
      .prepare('INSERT INTO fantasy_lineups (usuario_id, jugador_ids) VALUES (?,?)')
      .run(req.user.id, JSON.stringify(jugadorIds));
    const gained = addXp(db, req.user.id, 12);
    unlockAchievementByCode(db, req.user.id, 'ach-12');
    checkAchievements(db, req.user.id);

    return res.status(201).json({
      id: Number(r.lastInsertRowid),
      jugador_ids: jugadorIds,
      coste,
      xp: gained.xp,
      nivel: gained.nivel,
    });
  });

  return router;
}
