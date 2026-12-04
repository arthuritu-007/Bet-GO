// BetGO — progreso agregado y ranking (/progress, /ranking).
import { Router } from 'express';
import { authRequired } from '../auth.js';

export default function progressRoutes() {
  const router = Router();

  // GET /progress
  router.get('/progress', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const uid = req.user.id;
    const user = db.prepare('SELECT xp, nivel, racha_dias, saldo_virtual FROM usuarios WHERE id = ?').get(uid);

    const completedLessons = db
      .prepare('SELECT leccion_id AS id, fecha FROM progreso_lecciones WHERE usuario_id = ? AND completada = 1 ORDER BY fecha')
      .all(uid);

    const quizResults = {};
    for (const row of db
      .prepare(
        `SELECT l.id AS leccion_id,
                SUM(CASE WHEN ru.acertada = 1 THEN 1 ELSE 0 END) AS correct,
                COUNT(DISTINCT ru.pregunta_id) AS answered,
                (SELECT COUNT(*) FROM preguntas p WHERE p.leccion_id = l.id) AS total
         FROM lecciones l
         JOIN preguntas p2 ON p2.leccion_id = l.id
         JOIN respuestas_usuario ru ON ru.pregunta_id = p2.id AND ru.usuario_id = ?
         GROUP BY l.id`,
      )
      .all(uid)) {
      quizResults[row.leccion_id] = { correct: row.correct, total: row.total };
    }

    const missions = db
      .prepare(
        `SELECT m.id, m.tipo, m.titulo, m.descripcion, m.xp, m.objetivo,
                COALESCE(um.progreso, 0) AS progreso,
                COALESCE(um.reclamada, 0) AS reclamada
         FROM misiones m
         LEFT JOIN usuario_misiones um ON um.mision_id = m.id AND um.usuario_id = ?
         ORDER BY m.id`,
      )
      .all(uid);

    const achievements = db
      .prepare(
        `SELECT l.id, l.codigo, l.titulo, l.descripcion, l.condicion,
                ul.fecha AS desbloqueado
         FROM logros l
         LEFT JOIN usuario_logros ul ON ul.logro_id = l.id AND ul.usuario_id = ?
         ORDER BY l.id`,
      )
      .all(uid)
      .map((a) => ({ ...a, desbloqueado: a.desbloqueado || null }));

    const simulations = db
      .prepare(
        `SELECT s.id, s.partido_id, s.resultado_elegido, s.cuota, s.probabilidad, s.stake, s.motivo,
                s.resultado, s.delta_saldo, s.xp_otorgado, s.fecha,
                p.equipo_local, p.equipo_visit, p.liga
         FROM simulaciones s JOIN partidos p ON p.id = s.partido_id
         WHERE s.usuario_id = ? ORDER BY s.fecha DESC`,
      )
      .all(uid);

    const fantasyLineups = db
      .prepare('SELECT id, jugador_ids, creada_en FROM fantasy_lineups WHERE usuario_id = ? ORDER BY creada_en DESC')
      .all(uid)
      .map((l) => ({ id: l.id, jugador_ids: JSON.parse(l.jugador_ids), creada_en: l.creada_en }));

    res.json({
      xp: user.xp,
      nivel: user.nivel,
      racha_dias: user.racha_dias,
      saldo_virtual: user.saldo_virtual,
      completedLessons,
      quizResults,
      missions,
      achievements,
      simulations,
      fantasyLineups,
    });
  });

  // GET /ranking → top 20 por XP + posición propia
  router.get('/ranking', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const top = db
      .prepare(
        `SELECT id, nombre, nivel, xp, racha_dias FROM usuarios
         WHERE estado = 'activo'
         ORDER BY xp DESC, id ASC LIMIT 20`,
      )
      .all()
      .map((u) => ({ ...u, es_yo: u.id === req.user.id ? 1 : 0 }));

    const yaIncluido = top.some((u) => u.es_yo === 1);
    if (!yaIncluido) {
      const posicion = db
        .prepare(
          `SELECT COUNT(*) + 1 AS n FROM usuarios
           WHERE estado = 'activo' AND (xp > ? OR (xp = ? AND id < ?))`,
        )
        .get(req.user.xp, req.user.xp, req.user.id).n;
      top.push({
        id: req.user.id,
        nombre: req.user.nombre,
        nivel: req.user.nivel,
        xp: req.user.xp,
        racha_dias: req.user.racha_dias,
        es_yo: 1,
        posicion,
      });
    }
    res.json(top);
  });

  return router;
}
