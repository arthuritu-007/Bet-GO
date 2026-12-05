// BetGO — partidos, sync ESPN y ligas (/matches, /sports/leagues).
import { Router } from 'express';
import { authRequired, requireRole } from '../auth.js';
import { syncAllLeagues, leaguesStatus, LEAGUES } from '../sports/espn.js';
import { syncOpenLigaDB } from '../sports/openligadb.js';
import { refreshMatchStates } from '../sports/states.js';
import { bumpMission } from '../xp.js';
import {
  reqString, optString, optEnum, optInt, optNumber, queryEnum, queryText,
} from '../validate.js';

function mapPartido(row) {
  return {
    id: row.id,
    id_externo: row.id_externo,
    liga: row.liga,
    equipo_local: row.equipo_local,
    equipo_visit: row.equipo_visit,
    abrev_local: row.abrev_local,
    abrev_visit: row.abrev_visit,
    logo_local: row.logo_local,
    logo_visit: row.logo_visit,
    color_local: row.color_local,
    color_visit: row.color_visit,
    fecha: row.fecha,
    estado: row.estado,
    marcador_local: row.marcador_local,
    marcador_visit: row.marcador_visit,
    cuota_local: row.cuota_local,
    cuota_empate: row.cuota_empate,
    cuota_visit: row.cuota_visit,
    estadisticas: row.estadisticas ? JSON.parse(row.estadisticas) : null,
  };
}

export default function matchesRoutes() {
  const router = Router();

  // GET /matches?estado=&liga=&q=
  router.get('/matches', authRequired, (req, res) => {
    const db = req.app.locals.db;
    // Reclasifica partidos caducados antes de responder: los "en vivo" de fechas
    // pasadas y los "programados" vencidos se marcan como finalizados.
    refreshMatchStates(db);
    const estado = queryEnum(req.query.estado, 'estado', ['programado', 'en_vivo', 'finalizado']);
    const liga = queryText(req.query.liga, 'liga', { max: 60 });
    const q = queryText(req.query.q, 'q', { max: 120 });

    const where = [];
    const params = [];
    if (estado) { where.push('estado = ?'); params.push(estado); }
    if (liga) { where.push('liga = ?'); params.push(liga); }
    if (q) {
      where.push('(equipo_local LIKE ? OR equipo_visit LIKE ?)');
      params.push(`%${q}%`, `%${q}%`);
    }
    const sql = `SELECT * FROM partidos ${where.length ? `WHERE ${where.join(' AND ')}` : ''} ORDER BY fecha, id`;
    res.json(db.prepare(sql).all(...params).map(mapPartido));
  });

  // GET /matches/:id — detalle + estadísticas
  router.get('/matches/:id', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    const row = db.prepare('SELECT * FROM partidos WHERE id = ?').get(id);
    if (!row) return res.status(404).json({ error: 'Partido no encontrado' });
    const stats = row.estadisticas ? JSON.parse(row.estadisticas) : {};
    bumpMission(db, req.user.id, 'Análisis', 1);
    res.json({ ...mapPartido(row), estadisticas: stats });
  });

  // POST /matches/sync (editor) → {sincronizados, liquidadas}
  router.post('/matches/sync', authRequired, requireRole('admin', 'editor'), async (req, res) => {
    const db = req.app.locals.db;
    // Cadena de proveedores: ESPN (principal) → OpenLigaDB (respaldo/adicional).
    // Nunca se bloquea: si un proveedor falla se continúa con el siguiente y,
    // en el peor caso, se sirven los datos ya cacheados en la base de datos.
    const errores = [];
    let sincronizados = 0;
    let liquidadas = 0;

    try {
      const espn = await syncAllLeagues(db, { timeoutMs: 8000 });
      sincronizados += espn.sincronizados;
      liquidadas += espn.liquidadas;
    } catch {
      errores.push('ESPN');
    }

    try {
      const olb = await syncOpenLigaDB(db, { timeoutMs: 8000 });
      sincronizados += olb.sincronizados;
    } catch {
      errores.push('OpenLigaDB');
    }

    const cache = db.prepare('SELECT COUNT(*) AS n FROM partidos').get().n;
    const estados = refreshMatchStates(db);
    if (errores.length >= 2) {
      return res.json({
        sincronizados: 0,
        liquidadas: 0,
        cache,
        errores,
        aviso: 'Sin conexión con los proveedores de datos; se muestran los partidos en caché.',
      });
    }
    res.json({ sincronizados, liquidadas, cache, errores, estadosActualizados: estados.actualizados });
  });

  // CRUD manual de partidos (editor/admin)
  router.post('/matches', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const liga = reqString(req.body, 'liga', { min: 1, max: 60 });
    const equipoLocal = reqString(req.body, 'equipo_local', { min: 1, max: 80 });
    const equipoVisit = reqString(req.body, 'equipo_visit', { min: 1, max: 80 });
    const fecha = optString(req.body, 'fecha', { max: 40 }) ?? null;
    const estado = optEnum(req.body, 'estado', ['programado', 'en_vivo', 'finalizado']) ?? 'programado';
    const marcadorLocal = optInt(req.body, 'marcador_local', { min: 0, max: 500 });
    const marcadorVisit = optInt(req.body, 'marcador_visit', { min: 0, max: 500 });
    const cuotaLocal = optNumber(req.body, 'cuota_local', { min: 1.01, max: 1000 });
    const cuotaEmpate = optNumber(req.body, 'cuota_empate', { min: 1.01, max: 1000 });
    const cuotaVisit = optNumber(req.body, 'cuota_visit', { min: 1.01, max: 1000 });
    const idExterno = optString(req.body, 'id_externo', { max: 80 }) ?? null;

    if (idExterno && db.prepare('SELECT 1 FROM partidos WHERE id_externo = ?').get(idExterno)) {
      return res.status(409).json({ error: 'Ya existe un partido con ese id externo' });
    }
    const r = db
      .prepare(
        `INSERT INTO partidos (id_externo, liga, equipo_local, equipo_visit, fecha, estado,
         marcador_local, marcador_visit, cuota_local, cuota_empate, cuota_visit)
         VALUES (?,?,?,?,?,?,?,?,?,?,?)`,
      )
      .run(idExterno, liga, equipoLocal, equipoVisit, fecha, estado, marcadorLocal, marcadorVisit, cuotaLocal, cuotaEmpate, cuotaVisit);
    const row = db.prepare('SELECT * FROM partidos WHERE id = ?').get(Number(r.lastInsertRowid));
    res.status(201).json(mapPartido(row));
  });

  router.patch('/matches/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const row = db.prepare('SELECT * FROM partidos WHERE id = ?').get(id);
    if (!row) return res.status(404).json({ error: 'Partido no encontrado' });
    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.liga !== undefined) { sets.push('liga = ?'); params.push(reqString(body, 'liga', { min: 1, max: 60 })); }
    if (body.equipo_local !== undefined) { sets.push('equipo_local = ?'); params.push(reqString(body, 'equipo_local', { min: 1, max: 80 })); }
    if (body.equipo_visit !== undefined) { sets.push('equipo_visit = ?'); params.push(reqString(body, 'equipo_visit', { min: 1, max: 80 })); }
    if (body.fecha !== undefined) { sets.push('fecha = ?'); params.push(optString(body, 'fecha', { max: 40 }) ?? null); }
    if (body.estado !== undefined) { sets.push('estado = ?'); params.push(optEnum(body, 'estado', ['programado', 'en_vivo', 'finalizado'])); }
    if (body.marcador_local !== undefined) { sets.push('marcador_local = ?'); params.push(optInt(body, 'marcador_local', { min: 0, max: 500 })); }
    if (body.marcador_visit !== undefined) { sets.push('marcador_visit = ?'); params.push(optInt(body, 'marcador_visit', { min: 0, max: 500 })); }
    if (body.cuota_local !== undefined) { sets.push('cuota_local = ?'); params.push(optNumber(body, 'cuota_local', { min: 1.01, max: 1000 })); }
    if (body.cuota_empate !== undefined) { sets.push('cuota_empate = ?'); params.push(optNumber(body, 'cuota_empate', { min: 1.01, max: 1000 })); }
    if (body.cuota_visit !== undefined) { sets.push('cuota_visit = ?'); params.push(optNumber(body, 'cuota_visit', { min: 1.01, max: 1000 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    params.push(id);
    db.prepare(`UPDATE partidos SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    res.json(mapPartido(db.prepare('SELECT * FROM partidos WHERE id = ?').get(id)));
  });

  router.delete('/matches/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const r = db.prepare('DELETE FROM partidos WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Partido no encontrado' });
    res.status(204).end();
  });

  // GET /sports/leagues — ligas con nº de partidos y última sincronización
  router.get('/sports/leagues', authRequired, (req, res) => {
    const db = req.app.locals.db;
    res.json(leaguesStatus(db));
  });

  return router;
}
