// BetGO — aprendizaje: cursos, lecciones, preguntas y completado con XP.
import { Router } from 'express';
import { authRequired, requireRole } from '../auth.js';
import {
  addXp, bumpMission, checkAchievements, unlockAchievementByCode,
} from '../xp.js';
import {
  reqString, optString, reqInt, optInt, reqIntArray,
} from '../validate.js';

function getLesson(db, id) {
  return db.prepare('SELECT * FROM lecciones WHERE id = ?').get(id);
}

export default function learningRoutes() {
  const router = Router();

  // GET /courses — rutas con nº de lecciones y completadas por el usuario
  router.get('/courses', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const rows = db
      .prepare(
        `SELECT c.id, c.codigo, c.titulo, c.descripcion, c.orden, c.xp_minimo,
                (SELECT COUNT(*) FROM lecciones l WHERE l.curso_id = c.id) AS total_lecciones,
                (SELECT COUNT(*) FROM progreso_lecciones pl
                  JOIN lecciones l2 ON l2.id = pl.leccion_id
                  WHERE pl.usuario_id = ? AND pl.completada = 1 AND l2.curso_id = c.id) AS completadas
         FROM cursos c ORDER BY c.orden`,
      )
      .all(req.user.id);
    res.json(rows);
  });

  // GET /courses/:id — ruta + lecciones con progreso del usuario
  router.get('/courses/:id', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    const curso = db.prepare('SELECT * FROM cursos WHERE id = ?').get(id);
    if (!curso) return res.status(404).json({ error: 'Ruta no encontrada' });

    const lecciones = db
      .prepare(
        `SELECT l.id, l.titulo, l.resumen, l.minutos, l.orden,
                COALESCE(pl.completada, 0) AS completada,
                (SELECT COUNT(*) FROM preguntas p WHERE p.leccion_id = l.id) AS quiz_total,
                (SELECT COUNT(*) FROM respuestas_usuario ru
                  JOIN preguntas p2 ON p2.id = ru.pregunta_id
                  WHERE ru.usuario_id = ? AND ru.acertada = 1 AND p2.leccion_id = l.id) AS quiz_correct
         FROM lecciones l
         LEFT JOIN progreso_lecciones pl ON pl.leccion_id = l.id AND pl.usuario_id = ?
         WHERE l.curso_id = ?
         ORDER BY l.orden`,
      )
      .all(req.user.id, req.user.id, id);

    res.json({ ...curso, lecciones });
  });

  // GET /lessons/:id — lección + preguntas SIN correcta + resultado previo
  router.get('/lessons/:id', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    const leccion = getLesson(db, id);
    if (!leccion) return res.status(404).json({ error: 'Lección no encontrada' });

    const preguntas = db
      .prepare('SELECT id, enunciado, opcion_a, opcion_b, opcion_c, opcion_d FROM preguntas WHERE leccion_id = ? ORDER BY id')
      .all(id);

    const progreso = db
      .prepare('SELECT completada, fecha FROM progreso_lecciones WHERE usuario_id = ? AND leccion_id = ?')
      .get(req.user.id, id);

    const total = preguntas.length;
    const correct = db
      .prepare(
        `SELECT COUNT(DISTINCT ru.pregunta_id) AS n FROM respuestas_usuario ru
         JOIN preguntas p ON p.id = ru.pregunta_id
         WHERE ru.usuario_id = ? AND p.leccion_id = ? AND ru.acertada = 1`,
      )
      .get(req.user.id, id).n;

    res.json({
      ...leccion,
      preguntas,
      completada: progreso?.completada ? 1 : 0,
      resultado_previo: progreso?.completada ? { correct, total } : null,
    });
  });

  // POST /lessons/:id/complete {respuestas:[int]} → {correct, total, xpGained, xp, nivel}
  router.post('/lessons/:id/complete', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'id inválido' });
    const leccion = getLesson(db, id);
    if (!leccion) return res.status(404).json({ error: 'Lección no encontrada' });

    const preguntas = db.prepare('SELECT * FROM preguntas WHERE leccion_id = ? ORDER BY id').all(id);
    const respuestas = reqIntArray(req.body, 'respuestas', {
      min: preguntas.length, max: preguntas.length, itemMin: 0, itemMax: 3,
    });

    const uid = req.user.id;
    const previa = db
      .prepare('SELECT * FROM progreso_lecciones WHERE usuario_id = ? AND leccion_id = ?')
      .get(uid, id);
    const primeraVez = !previa || !previa.completada;

    let correct = 0;
    let primerEnvioTotal = true;
    const primerasCorrectas = [];

    db.exec('BEGIN');
    try {
      preguntas.forEach((p, i) => {
        const seleccion = respuestas[i];
        const acertada = seleccion === p.correcta ? 1 : 0;
        const yaRespondida = db
          .prepare('SELECT 1 FROM respuestas_usuario WHERE usuario_id = ? AND pregunta_id = ?')
          .get(uid, p.id);
        if (yaRespondida) primerEnvioTotal = false;
        if (acertada) correct += 1;
        if (!yaRespondida) {
          db.prepare(
            'INSERT INTO respuestas_usuario (usuario_id, pregunta_id, seleccion, acertada) VALUES (?,?,?,?)',
          ).run(uid, p.id, seleccion, acertada);
          if (acertada) primerasCorrectas.push(p.id);
        }
      });

      if (previa) {
        if (!previa.completada) {
          db.prepare('UPDATE progreso_lecciones SET completada = 1, fecha = datetime(\'now\') WHERE id = ?').run(previa.id);
        }
      } else {
        db.prepare('INSERT INTO progreso_lecciones (usuario_id, leccion_id, completada) VALUES (?,?,1)').run(uid, id);
      }

      const total = preguntas.length;
      const perfecto = total > 0 && correct === total;
      let xpGained = 0;

      if (primeraVez) {
        xpGained += 10;
        bumpMission(db, uid, 'Lección', 1);
      }
      if (primerasCorrectas.length > 0) {
        xpGained += primerasCorrectas.length * 5;
        bumpMission(db, uid, 'Quiz', primerasCorrectas.length);
      }
      if (perfecto && primerEnvioTotal && total > 0) {
        xpGained += 15;
        unlockAchievementByCode(db, uid, 'ach-4');
      }

      const gained = xpGained > 0 ? addXp(db, uid, xpGained) : db.prepare('SELECT xp, nivel FROM usuarios WHERE id = ?').get(uid);
      checkAchievements(db, uid);
      db.exec('COMMIT');

      return res.json({ correct, total, xpGained, xp: gained.xp, nivel: gained.nivel });
    } catch (err) {
      try { db.exec('ROLLBACK'); } catch { /* noop */ }
      throw err;
    }
  });

  // --- CRUD cursos (editor/admin) ---

  router.post('/courses', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const codigo = reqString(req.body, 'codigo', { min: 1, max: 40 });
    const titulo = reqString(req.body, 'titulo', { min: 2, max: 120 });
    const descripcion = optString(req.body, 'descripcion', { max: 500 }) ?? null;
    const orden = reqInt(req.body, 'orden', { min: 0, max: 1000 });
    const xpMinimo = reqInt(req.body, 'xp_minimo', { min: 0, max: 100000 });
    if (db.prepare('SELECT 1 FROM cursos WHERE codigo = ?').get(codigo)) {
      return res.status(409).json({ error: 'Ya existe una ruta con ese código' });
    }
    const r = db
      .prepare('INSERT INTO cursos (codigo, titulo, descripcion, orden, xp_minimo) VALUES (?,?,?,?,?)')
      .run(codigo, titulo, descripcion, orden, xpMinimo);
    res.status(201).json(db.prepare('SELECT * FROM cursos WHERE id = ?').get(Number(r.lastInsertRowid)));
  });

  router.patch('/courses/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const curso = db.prepare('SELECT * FROM cursos WHERE id = ?').get(id);
    if (!curso) return res.status(404).json({ error: 'Ruta no encontrada' });
    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.codigo !== undefined) { sets.push('codigo = ?'); params.push(reqString(body, 'codigo', { min: 1, max: 40 })); }
    if (body.titulo !== undefined) { sets.push('titulo = ?'); params.push(reqString(body, 'titulo', { min: 2, max: 120 })); }
    if (body.descripcion !== undefined) { sets.push('descripcion = ?'); params.push(optString(body, 'descripcion', { max: 500 }) ?? null); }
    if (body.orden !== undefined) { sets.push('orden = ?'); params.push(reqInt(body, 'orden', { min: 0, max: 1000 })); }
    if (body.xp_minimo !== undefined) { sets.push('xp_minimo = ?'); params.push(reqInt(body, 'xp_minimo', { min: 0, max: 100000 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    params.push(id);
    db.prepare(`UPDATE cursos SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    res.json(db.prepare('SELECT * FROM cursos WHERE id = ?').get(id));
  });

  router.delete('/courses/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const r = db.prepare('DELETE FROM cursos WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Ruta no encontrada' });
    res.status(204).end();
  });

  // --- CRUD lecciones (editor/admin) ---

  router.post('/courses/:id/lessons', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const cursoId = Number(req.params.id);
    const curso = db.prepare('SELECT * FROM cursos WHERE id = ?').get(cursoId);
    if (!curso) return res.status(404).json({ error: 'Ruta no encontrada' });
    const titulo = reqString(req.body, 'titulo', { min: 2, max: 160 });
    const contenido = reqString(req.body, 'contenido', { min: 1, max: 20000 });
    const resumen = optString(req.body, 'resumen', { max: 500 }) ?? null;
    const minutos = optInt(req.body, 'minutos', { min: 1, max: 240 }) ?? 8;
    const orden = optInt(req.body, 'orden', { min: 0, max: 1000 }) ?? 1;
    const r = db
      .prepare('INSERT INTO lecciones (curso_id, titulo, resumen, contenido, minutos, orden) VALUES (?,?,?,?,?,?)')
      .run(cursoId, titulo, resumen, contenido, minutos, orden);
    res.status(201).json(db.prepare('SELECT * FROM lecciones WHERE id = ?').get(Number(r.lastInsertRowid)));
  });

  router.patch('/lessons/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const leccion = getLesson(db, id);
    if (!leccion) return res.status(404).json({ error: 'Lección no encontrada' });
    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.titulo !== undefined) { sets.push('titulo = ?'); params.push(reqString(body, 'titulo', { min: 2, max: 160 })); }
    if (body.resumen !== undefined) { sets.push('resumen = ?'); params.push(optString(body, 'resumen', { max: 500 }) ?? null); }
    if (body.contenido !== undefined) { sets.push('contenido = ?'); params.push(reqString(body, 'contenido', { min: 1, max: 20000 })); }
    if (body.minutos !== undefined) { sets.push('minutos = ?'); params.push(reqInt(body, 'minutos', { min: 1, max: 240 })); }
    if (body.orden !== undefined) { sets.push('orden = ?'); params.push(reqInt(body, 'orden', { min: 0, max: 1000 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    params.push(id);
    db.prepare(`UPDATE lecciones SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    res.json(getLesson(db, id));
  });

  router.delete('/lessons/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const r = db.prepare('DELETE FROM lecciones WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Lección no encontrada' });
    res.status(204).end();
  });

  // --- CRUD preguntas (editor/admin) ---

  router.get('/lessons/:id/questions', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    if (!getLesson(db, id)) return res.status(404).json({ error: 'Lección no encontrada' });
    const rows = db.prepare('SELECT * FROM preguntas WHERE leccion_id = ? ORDER BY id').all(id);
    res.json(rows);
  });

  router.post('/lessons/:id/questions', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const leccionId = Number(req.params.id);
    if (!getLesson(db, leccionId)) return res.status(404).json({ error: 'Lección no encontrada' });
    const enunciado = reqString(req.body, 'enunciado', { min: 2, max: 500 });
    const opcionA = reqString(req.body, 'opcion_a', { min: 1, max: 300 });
    const opcionB = reqString(req.body, 'opcion_b', { min: 1, max: 300 });
    const opcionC = reqString(req.body, 'opcion_c', { min: 1, max: 300 });
    const opcionD = reqString(req.body, 'opcion_d', { min: 1, max: 300 });
    const correcta = reqInt(req.body, 'correcta', { min: 0, max: 3 });
    const r = db
      .prepare(
        'INSERT INTO preguntas (leccion_id, enunciado, opcion_a, opcion_b, opcion_c, opcion_d, correcta) VALUES (?,?,?,?,?,?,?)',
      )
      .run(leccionId, enunciado, opcionA, opcionB, opcionC, opcionD, correcta);
    res.status(201).json(db.prepare('SELECT * FROM preguntas WHERE id = ?').get(Number(r.lastInsertRowid)));
  });

  router.patch('/questions/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const pregunta = db.prepare('SELECT * FROM preguntas WHERE id = ?').get(id);
    if (!pregunta) return res.status(404).json({ error: 'Pregunta no encontrada' });
    const body = req.body || {};
    const sets = [];
    const params = [];
    if (body.enunciado !== undefined) { sets.push('enunciado = ?'); params.push(reqString(body, 'enunciado', { min: 2, max: 500 })); }
    if (body.opcion_a !== undefined) { sets.push('opcion_a = ?'); params.push(reqString(body, 'opcion_a', { min: 1, max: 300 })); }
    if (body.opcion_b !== undefined) { sets.push('opcion_b = ?'); params.push(reqString(body, 'opcion_b', { min: 1, max: 300 })); }
    if (body.opcion_c !== undefined) { sets.push('opcion_c = ?'); params.push(reqString(body, 'opcion_c', { min: 1, max: 300 })); }
    if (body.opcion_d !== undefined) { sets.push('opcion_d = ?'); params.push(reqString(body, 'opcion_d', { min: 1, max: 300 })); }
    if (body.correcta !== undefined) { sets.push('correcta = ?'); params.push(reqInt(body, 'correcta', { min: 0, max: 3 })); }
    if (sets.length === 0) return res.status(400).json({ error: 'Nada que actualizar' });
    params.push(id);
    db.prepare(`UPDATE preguntas SET ${sets.join(', ')} WHERE id = ?`).run(...params);
    res.json(db.prepare('SELECT * FROM preguntas WHERE id = ?').get(id));
  });

  router.delete('/questions/:id', authRequired, requireRole('admin', 'editor'), (req, res) => {
    const db = req.app.locals.db;
    const id = Number(req.params.id);
    const r = db.prepare('DELETE FROM preguntas WHERE id = ?').run(id);
    if (r.changes === 0) return res.status(404).json({ error: 'Pregunta no encontrada' });
    res.status(204).end();
  });

  return router;
}
