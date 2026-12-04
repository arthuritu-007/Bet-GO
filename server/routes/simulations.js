// BetGO — simulaciones con saldo virtual BG (/simulations).
import { Router } from 'express';
import { authRequired, requireRole } from '../auth.js';
import { addXp, bumpMission, checkAchievements } from '../xp.js';
import { reqString, optString, reqEnum, reqNumber } from '../validate.js';

function round2(n) {
  return Math.round(n * 100) / 100;
}

/** Sorteo ponderado por probabilidad implícita (modelo de práctica). */
function resultadoEstimado(partido) {
  const opciones = [
    ['local', partido.cuota_local],
    ['empate', partido.cuota_empate],
    ['visitante', partido.cuota_visit],
  ];
  let pesos = opciones.map(([, cuota]) => (cuota && cuota > 0 ? 1 / cuota : 1 / 3));
  const total = pesos.reduce((a, b) => a + b, 0) || 1;
  pesos = pesos.map((p) => p / total);
  let r = Math.random();
  for (let i = 0; i < opciones.length; i++) {
    r -= pesos[i];
    if (r <= 0) return opciones[i][0];
  }
  return opciones[opciones.length - 1][0];
}

function mapSimulacion(row) {
  return {
    id: row.id,
    usuario_id: row.usuario_id,
    partido_id: row.partido_id,
    resultado_elegido: row.resultado_elegido,
    cuota: row.cuota,
    probabilidad: row.probabilidad,
    stake: row.stake,
    motivo: row.motivo,
    resultado: row.resultado,
    delta_saldo: row.delta_saldo,
    xp_otorgado: row.xp_otorgado,
    fecha: row.fecha,
    equipo_local: row.equipo_local ?? undefined,
    equipo_visit: row.equipo_visit ?? undefined,
    liga: row.liga ?? undefined,
  };
}

export default function simulationsRoutes() {
  const router = Router();

  // GET /simulations — propias (admin puede ?todas=1)
  router.get('/simulations', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const todas = req.query.todas === '1' || req.query.todas === 'true';
    const isAdmin = req.user.rol === 'admin';
    const sql = `SELECT s.*, p.equipo_local, p.equipo_visit, p.liga
                 FROM simulaciones s JOIN partidos p ON p.id = s.partido_id
                 ${todas && isAdmin ? '' : 'WHERE s.usuario_id = ?'}
                 ORDER BY s.fecha DESC`;
    const rows = todas && isAdmin ? db.prepare(sql).all() : db.prepare(sql).all(req.user.id);
    res.json(rows.map(mapSimulacion));
  });

  // POST /simulations
  router.post('/simulations', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const partidoId = reqNumber(req.body, 'partido_id', { min: 1, max: 1_000_000 });
    if (!Number.isInteger(partidoId)) return res.status(400).json({ error: "'partido_id' debe ser un entero" });
    const resultadoElegido = reqEnum(req.body, 'resultado_elegido', ['local', 'empate', 'visitante']);
    const stake = reqNumber(req.body, 'stake', { min: 10, max: 500 });
    const motivo = optString(req.body, 'motivo', { max: 500 }) ?? null;
    const modo = reqEnum(req.body, 'modo', ['instantanea', 'seguimiento']);

    const partido = db.prepare('SELECT * FROM partidos WHERE id = ?').get(partidoId);
    if (!partido) return res.status(404).json({ error: 'Partido no encontrado' });

    const usuario = db.prepare('SELECT saldo_virtual FROM usuarios WHERE id = ?').get(req.user.id);
    if (stake > usuario.saldo_virtual) {
      return res.status(400).json({ error: 'La stake supera el saldo virtual disponible' });
    }

    const cuotaBase = resultadoElegido === 'local'
      ? partido.cuota_local
      : resultadoElegido === 'empate'
        ? partido.cuota_empate
        : partido.cuota_visit;
    // Sin cuotas publicadas se usa una cuota de referencia para poder practicar.
    const cuota = typeof cuotaBase === 'number' && cuotaBase > 1 ? round2(cuotaBase) : 2.0;
    const probabilidad = round2((100 / cuota) * 10) / 10;

    let resultado = 'pendiente';
    let delta = 0;
    if (modo === 'instantanea') {
      const estimado = resultadoEstimado(partido);
      const ganada = estimado === resultadoElegido;
      resultado = ganada ? 'ganada' : 'perdida';
      delta = round2(ganada ? stake * (cuota - 1) : -stake);
      db.prepare('UPDATE usuarios SET saldo_virtual = saldo_virtual + ? WHERE id = ?').run(delta, req.user.id);
    }

    const r = db
      .prepare(
        `INSERT INTO simulaciones (usuario_id, partido_id, resultado_elegido, cuota, probabilidad, stake, motivo, resultado, delta_saldo, xp_otorgado)
         VALUES (?,?,?,?,?,?,?,?,?,20)`,
      )
      .run(req.user.id, partidoId, resultadoElegido, cuota, probabilidad, stake, motivo, resultado, delta);

    const gained = addXp(db, req.user.id, 20);
    bumpMission(db, req.user.id, 'Simulación', 1);
    checkAchievements(db, req.user.id);

    const row = db
      .prepare('SELECT s.*, p.equipo_local, p.equipo_visit, p.liga FROM simulaciones s JOIN partidos p ON p.id = s.partido_id WHERE s.id = ?')
      .get(Number(r.lastInsertRowid));
    return res.status(201).json({ ...mapSimulacion(row), xp: gained.xp, nivel: gained.nivel });
  });

  // DELETE /simulations/:id — propia o admin
  router.delete('/simulations/:id', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    const sim = db.prepare('SELECT * FROM simulaciones WHERE id = ?').get(id);
    if (!sim) return res.status(404).json({ error: 'Simulación no encontrada' });
    if (sim.usuario_id !== req.user.id && req.user.rol !== 'admin') {
      return res.status(403).json({ error: 'Permisos insuficientes' });
    }
    db.prepare('DELETE FROM simulaciones WHERE id = ?').run(id);
    res.status(204).end();
  });

  return router;
}
