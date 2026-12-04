// BetGO — motor de XP, niveles, racha diaria, misiones y logros (siempre en servidor).

export const LEVEL_THRESHOLDS = [0, 300, 800, 1500, 2500, 4000, 6000, 9000, 13000, 18000];

export function levelForXp(xp) {
  let nivel = 1;
  for (let i = 0; i < LEVEL_THRESHOLDS.length; i++) {
    if (xp >= LEVEL_THRESHOLDS[i]) nivel = i + 1;
  }
  return Math.min(nivel, 10);
}

export function addXp(db, userId, amount) {
  const user = db.prepare('SELECT xp FROM usuarios WHERE id = ?').get(userId);
  if (!user) return null;
  const xp = Math.max(0, user.xp + amount);
  const nivel = levelForXp(xp);
  db.prepare('UPDATE usuarios SET xp = ?, nivel = ? WHERE id = ?').run(xp, nivel, userId);
  return { xp, nivel };
}

/** Recalcula y sincroniza `nivel` a partir de `xp` (para imports/ediciones admin). */
export function syncNivel(db, userId) {
  const user = db.prepare('SELECT xp FROM usuarios WHERE id = ?').get(userId);
  if (!user) return null;
  const nivel = levelForXp(user.xp);
  db.prepare('UPDATE usuarios SET nivel = ? WHERE id = ?').run(nivel, userId);
  return { xp: user.xp, nivel };
}

// --- racha diaria ---

function dayKey(date = new Date()) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
}

function dayDiff(a, b) {
  return Math.round((b - a) / 86_400_000);
}

export function hasFormativeActivity(db, userId) {
  const lec = db.prepare('SELECT COUNT(*) AS n FROM progreso_lecciones WHERE usuario_id = ? AND completada = 1').get(userId).n;
  const res = db.prepare('SELECT COUNT(*) AS n FROM respuestas_usuario WHERE usuario_id = ?').get(userId).n;
  const sim = db.prepare('SELECT COUNT(*) AS n FROM simulaciones WHERE usuario_id = ?').get(userId).n;
  const fan = db.prepare('SELECT COUNT(*) AS n FROM fantasy_lineups WHERE usuario_id = ?').get(userId).n;
  return lec + res + sim + fan > 0;
}

/**
 * Se llama en cada petición autenticada.
 * Si es un día nuevo y hay actividad formativa previa: +10 XP de racha (máx. 1/día)
 * e incrementa `racha_dias` (reset a 1 si pasó más de un día).
 */
export function touchActivity(db, userId) {
  const user = db.prepare('SELECT ultima_actividad, racha_dias, xp FROM usuarios WHERE id = ?').get(userId);
  if (!user) return { xp: user?.xp ?? 0, racha_dias: 0, otorgado: 0 };

  const now = new Date();
  const nowIso = now.toISOString();
  let racha = user.racha_dias || 0;
  let otorgado = 0;
  let xp = user.xp;

  if (!user.ultima_actividad) {
    // Primera actividad registrada: deja la marca sin premio (aún no hay actividad formativa previa).
    db.prepare('UPDATE usuarios SET ultima_actividad = ? WHERE id = ?').run(nowIso, userId);
    return { xp, racha_dias: racha, otorgado: 0 };
  }

  const last = new Date(user.ultima_actividad);
  const sameDay = !Number.isNaN(last.getTime()) && dayKey(last) === dayKey(now);
  if (!sameDay && hasFormativeActivity(db, userId)) {
    const gap = Number.isNaN(last.getTime()) ? 2 : dayDiff(last, now);
    racha = gap === 1 ? (user.racha_dias || 0) + 1 : 1;
    otorgado = 10;
    const res = addXp(db, userId, otorgado);
    xp = res.xp;
  }

  db.prepare('UPDATE usuarios SET ultima_actividad = ?, racha_dias = ? WHERE id = ?').run(nowIso, racha, userId);
  return { xp, racha_dias: racha, otorgado };
}

// --- misiones ---

/** Incrementa el progreso de las misiones de un tipo ('Lección','Quiz','Simulación','Análisis'). */
export function bumpMission(db, userId, tipo, amount = 1) {
  const misiones = db.prepare('SELECT id FROM misiones WHERE tipo = ?').all(tipo);
  for (const m of misiones) {
    const row = db.prepare('SELECT id, progreso FROM usuario_misiones WHERE usuario_id = ? AND mision_id = ?').get(userId, m.id);
    if (row) {
      db.prepare('UPDATE usuario_misiones SET progreso = progreso + ? WHERE id = ?').run(amount, row.id);
    } else {
      db.prepare('INSERT INTO usuario_misiones (usuario_id, mision_id, progreso, reclamada) VALUES (?,?,?,0)').run(
        userId,
        m.id,
        amount,
      );
    }
  }
}

// --- logros ---

function unlockAchievement(db, userId, codigo) {
  const logro = db.prepare('SELECT id FROM logros WHERE codigo = ?').get(codigo);
  if (!logro) return false;
  const exists = db.prepare('SELECT 1 FROM usuario_logros WHERE usuario_id = ? AND logro_id = ?').get(userId, logro.id);
  if (exists) return false;
  db.prepare('INSERT INTO usuario_logros (usuario_id, logro_id) VALUES (?,?)').run(userId, logro.id);
  return true;
}

export function unlockAchievementByCode(db, userId, codigo) {
  return unlockAchievement(db, userId, codigo);
}

function countCompletedLessons(db, userId) {
  return db.prepare('SELECT COUNT(*) AS n FROM progreso_lecciones WHERE usuario_id = ? AND completada = 1').get(userId).n;
}

function countSimulations(db, userId) {
  return db.prepare('SELECT COUNT(*) AS n FROM simulaciones WHERE usuario_id = ?').get(userId).n;
}

function countLineups(db, userId) {
  return db.prepare('SELECT COUNT(*) AS n FROM fantasy_lineups WHERE usuario_id = ?').get(userId).n;
}

function courseCompleted(db, userId, cursoCodigo) {
  const curso = db.prepare('SELECT id FROM cursos WHERE codigo = ?').get(cursoCodigo);
  if (!curso) return false;
  const total = db.prepare('SELECT COUNT(*) AS n FROM lecciones WHERE curso_id = ?').get(curso.id).n;
  if (total === 0) return false;
  const done = db
    .prepare(
      `SELECT COUNT(*) AS n FROM progreso_lecciones pl
       JOIN lecciones l ON l.id = pl.leccion_id
       WHERE pl.usuario_id = ? AND pl.completada = 1 AND l.curso_id = ?`,
    )
    .get(userId, curso.id).n;
  return done >= total;
}

function anyCourseCompleted(db, userId) {
  const cursos = db.prepare('SELECT id FROM cursos').all();
  return cursos.some((c) => {
    const total = db.prepare('SELECT COUNT(*) AS n FROM lecciones WHERE curso_id = ?').get(c.id).n;
    if (total === 0) return false;
    const done = db
      .prepare(
        `SELECT COUNT(*) AS n FROM progreso_lecciones pl
         JOIN lecciones l ON l.id = pl.leccion_id
         WHERE pl.usuario_id = ? AND pl.completada = 1 AND l.curso_id = ?`,
      )
      .get(userId, c.id).n;
    return done >= total;
  });
}

/** Evalúa condiciones de logros y los desbloquea automáticamente. */
export function checkAchievements(db, userId) {
  const unlocked = [];
  const user = db.prepare('SELECT nivel, racha_dias FROM usuarios WHERE id = ?').get(userId);
  if (!user) return unlocked;

  const lecciones = countCompletedLessons(db, userId);
  const sims = countSimulations(db, userId);

  const tryUnlock = (codigo, ok) => {
    if (ok && unlockAchievement(db, userId, codigo)) unlocked.push(codigo);
  };

  tryUnlock('ach-1', lecciones >= 1);
  tryUnlock('ach-2', lecciones >= 5);
  tryUnlock('ach-3', anyCourseCompleted(db, userId));
  tryUnlock('ach-5', courseCompleted(db, userId, 'probabilidad'));
  tryUnlock('ach-6', courseCompleted(db, userId, 'estadistica'));
  tryUnlock('ach-7', sims >= 1);
  tryUnlock('ach-8', sims >= 10);
  tryUnlock('ach-9', (user.racha_dias || 0) >= 3);
  tryUnlock('ach-10', (user.racha_dias || 0) >= 7);
  tryUnlock('ach-11', (user.nivel || 1) >= 5);
  tryUnlock('ach-12', countLineups(db, userId) >= 1);
  return unlocked;
}
