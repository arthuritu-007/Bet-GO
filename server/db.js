// BetGO — conexión SQLite (node:sqlite), migraciones idempotentes y seed.
import { DatabaseSync } from 'node:sqlite';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { hashPassword } from './auth.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
export const ROOT_DIR = path.resolve(__dirname, '..');
export const DEFAULT_DB_PATH = path.join(ROOT_DIR, 'db', 'betgo.sqlite');

const SCHEMA = `
CREATE TABLE IF NOT EXISTS usuarios (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    rol             TEXT NOT NULL DEFAULT 'usuario' CHECK (rol IN ('usuario','editor','admin')),
    xp              INTEGER NOT NULL DEFAULT 0,
    nivel           INTEGER NOT NULL DEFAULT 1,
    racha_dias      INTEGER NOT NULL DEFAULT 0,
    saldo_virtual   REAL NOT NULL DEFAULT 1000,
    tema            TEXT NOT NULL DEFAULT 'dark' CHECK (tema IN ('dark','light')),
    tour_completado INTEGER NOT NULL DEFAULT 0,
    ultima_actividad TEXT,
    modo_inicio     TEXT NOT NULL DEFAULT 'learn' CHECK (modo_inicio IN ('learn','test')),
    estado          TEXT NOT NULL DEFAULT 'activo' CHECK (estado IN ('activo','suspendido')),
    creado_en       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS cursos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo      TEXT NOT NULL UNIQUE,
    titulo      TEXT NOT NULL,
    descripcion TEXT,
    orden       INTEGER NOT NULL,
    xp_minimo   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS lecciones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    curso_id    INTEGER NOT NULL REFERENCES cursos(id) ON DELETE CASCADE,
    titulo      TEXT NOT NULL,
    resumen     TEXT,
    contenido   TEXT NOT NULL,
    minutos     INTEGER NOT NULL DEFAULT 8,
    orden       INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS progreso_lecciones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    leccion_id  INTEGER NOT NULL REFERENCES lecciones(id) ON DELETE CASCADE,
    completada  INTEGER NOT NULL DEFAULT 0,
    fecha       TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (usuario_id, leccion_id)
);

CREATE TABLE IF NOT EXISTS preguntas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    leccion_id  INTEGER NOT NULL REFERENCES lecciones(id) ON DELETE CASCADE,
    enunciado   TEXT NOT NULL,
    opcion_a    TEXT NOT NULL,
    opcion_b    TEXT NOT NULL,
    opcion_c    TEXT NOT NULL,
    opcion_d    TEXT NOT NULL,
    correcta    INTEGER NOT NULL CHECK (correcta BETWEEN 0 AND 3)
);

CREATE TABLE IF NOT EXISTS respuestas_usuario (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    pregunta_id INTEGER NOT NULL REFERENCES preguntas(id) ON DELETE CASCADE,
    seleccion   INTEGER NOT NULL,
    acertada    INTEGER NOT NULL,
    fecha       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS partidos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    id_externo    TEXT,
    liga          TEXT NOT NULL,
    equipo_local  TEXT NOT NULL,
    equipo_visit  TEXT NOT NULL,
    abrev_local   TEXT,
    abrev_visit   TEXT,
    logo_local    TEXT,
    logo_visit    TEXT,
    color_local   TEXT,
    color_visit   TEXT,
    fecha         TEXT,
    estado        TEXT NOT NULL DEFAULT 'programado'
                  CHECK (estado IN ('programado','en_vivo','finalizado')),
    marcador_local INTEGER,
    marcador_visit INTEGER,
    cuota_local   REAL,
    cuota_empate  REAL,
    cuota_visit   REAL,
    estadisticas  TEXT
);

CREATE TABLE IF NOT EXISTS simulaciones (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id    INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    partido_id    INTEGER NOT NULL REFERENCES partidos(id),
    resultado_elegido TEXT NOT NULL CHECK (resultado_elegido IN ('local','empate','visitante')),
    cuota         REAL NOT NULL,
    probabilidad  REAL NOT NULL,
    stake         REAL NOT NULL,
    motivo        TEXT,
    resultado     TEXT NOT NULL CHECK (resultado IN ('ganada','perdida','pendiente')),
    delta_saldo   REAL NOT NULL DEFAULT 0,
    xp_otorgado   INTEGER NOT NULL DEFAULT 20,
    fecha         TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS misiones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo        TEXT NOT NULL,
    titulo      TEXT NOT NULL,
    descripcion TEXT,
    xp          INTEGER NOT NULL,
    objetivo    INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS usuario_misiones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    mision_id   INTEGER NOT NULL REFERENCES misiones(id) ON DELETE CASCADE,
    progreso    INTEGER NOT NULL DEFAULT 0,
    reclamada   INTEGER NOT NULL DEFAULT 0,
    fecha       TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (usuario_id, mision_id)
);

CREATE TABLE IF NOT EXISTS logros (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo      TEXT NOT NULL UNIQUE,
    titulo      TEXT NOT NULL,
    descripcion TEXT,
    condicion   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS usuario_logros (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    logro_id    INTEGER NOT NULL REFERENCES logros(id) ON DELETE CASCADE,
    fecha       TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (usuario_id, logro_id)
);

CREATE TABLE IF NOT EXISTS chatbot_sesiones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    mensaje     TEXT NOT NULL,
    respuesta   TEXT NOT NULL,
    fecha       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS configuracion (
    clave       TEXT PRIMARY KEY,
    valor       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sesiones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    token_hash  TEXT NOT NULL UNIQUE,
    expira_en   TEXT NOT NULL,
    creada_en   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS jugadores_fantasy (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT NOT NULL,
    equipo      TEXT NOT NULL,
    posicion    TEXT NOT NULL CHECK (posicion IN ('POR','DEF','MED','DEL')),
    precio      REAL NOT NULL,
    forma       REAL NOT NULL DEFAULT 5
);

CREATE TABLE IF NOT EXISTS fantasy_lineups (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    jugador_ids TEXT NOT NULL,
    creada_en   TEXT NOT NULL DEFAULT (datetime('now'))
);
`;

// --- utilidades de migración ---

function tableSql(db, name) {
  const row = db.prepare("SELECT sql FROM sqlite_master WHERE type='table' AND name = ?").get(name);
  return row?.sql || '';
}

function hasColumn(db, table, column) {
  return db.prepare(`PRAGMA table_info(${table})`).all().some((c) => c.name === column);
}

function addColumn(db, table, column, definition) {
  db.exec(`ALTER TABLE ${table} ADD COLUMN ${column} ${definition}`);
}

function rebuildTable(db, name, createSql) {
  const cols = db.prepare(`PRAGMA table_info(${name})`).all().map((c) => c.name);
  const colList = cols.join(', ');
  const newSql = createSql
    .replace(`CREATE TABLE IF NOT EXISTS ${name}`, `CREATE TABLE IF NOT EXISTS ${name}_mig`)
    .replace(`CREATE TABLE ${name}`, `CREATE TABLE ${name}_mig`);
  db.exec('PRAGMA foreign_keys=OFF');
  try {
    db.exec('BEGIN');
    db.exec(`DROP TABLE IF EXISTS ${name}_mig`);
    db.exec(newSql);
    db.exec(`INSERT INTO ${name}_mig (${colList}) SELECT ${colList} FROM ${name}`);
    db.exec(`DROP TABLE ${name}`);
    db.exec(`ALTER TABLE ${name}_mig RENAME TO ${name}`);
    db.exec('COMMIT');
  } catch (err) {
    try { db.exec('ROLLBACK'); } catch { /* noop */ }
    throw err;
  } finally {
    db.exec('PRAGMA foreign_keys=ON');
  }
}

function tableExists(db, name) {
  return !!db.prepare("SELECT 1 FROM sqlite_master WHERE type='table' AND name = ?").get(name);
}

function migrate(db) {
  db.exec(SCHEMA);

  // usuarios: columnas nuevas + CHECK de rol ampliado a 'editor'
  if (tableExists(db, 'usuarios')) {
    if (!hasColumn(db, 'usuarios', 'tema')) addColumn(db, 'usuarios', 'tema', "TEXT NOT NULL DEFAULT 'dark'");
    if (!hasColumn(db, 'usuarios', 'tour_completado')) addColumn(db, 'usuarios', 'tour_completado', 'INTEGER NOT NULL DEFAULT 0');
    if (!hasColumn(db, 'usuarios', 'ultima_actividad')) addColumn(db, 'usuarios', 'ultima_actividad', 'TEXT');
    const sql = tableSql(db, 'usuarios');
    if (sql && !sql.includes("'editor'")) {
      rebuildTable(db, 'usuarios', SCHEMA.match(/CREATE TABLE IF NOT EXISTS usuarios \([\s\S]*?\n\);/)[0]);
    }
  }

  // partidos: columnas de datos ESPN
  if (tableExists(db, 'partidos')) {
    const extras = [
      ['id_externo', 'TEXT'],
      ['abrev_local', 'TEXT'],
      ['abrev_visit', 'TEXT'],
      ['logo_local', 'TEXT'],
      ['logo_visit', 'TEXT'],
      ['color_local', 'TEXT'],
      ['color_visit', 'TEXT'],
      ['estadisticas', 'TEXT'],
    ];
    for (const [col, def] of extras) {
      if (!hasColumn(db, 'partidos', col)) addColumn(db, 'partidos', col, def);
    }
  }

  // simulaciones: resultado 'pendiente' (modo seguimiento)
  if (tableExists(db, 'simulaciones')) {
    const sql = tableSql(db, 'simulaciones');
    if (sql && !sql.includes("'pendiente'")) {
      rebuildTable(db, 'simulaciones', SCHEMA.match(/CREATE TABLE IF NOT EXISTS simulaciones \([\s\S]*?\n\);/)[0]);
    }
    if (!hasColumn(db, 'simulaciones', 'delta_saldo')) {
      addColumn(db, 'simulaciones', 'delta_saldo', 'REAL NOT NULL DEFAULT 0');
    }
  }

  // índices útiles
  db.exec('CREATE UNIQUE INDEX IF NOT EXISTS idx_partidos_id_externo ON partidos(id_externo)');
  db.exec('CREATE INDEX IF NOT EXISTS idx_sim_usuario ON simulaciones(usuario_id)');
  db.exec('CREATE INDEX IF NOT EXISTS idx_sim_partido ON simulaciones(partido_id)');
  db.exec('CREATE INDEX IF NOT EXISTS idx_sesiones_usuario ON sesiones(usuario_id)');
  db.exec('CREATE INDEX IF NOT EXISTS idx_progreso_usuario ON progreso_lecciones(usuario_id)');
  db.exec('CREATE INDEX IF NOT EXISTS idx_partidos_estado ON partidos(estado)');
}

// --- seed idempotente ---

const SEED_CURSOS = [
  ['fundamentos', 'Fundamentos', 'Qué son las apuestas deportivas, las cuotas y la probabilidad básica.', 1, 0],
  ['probabilidad', 'Probabilidad', 'Probabilidad implícita, probabilidad matemática, riesgo y valor esperado.', 2, 0],
  ['estadistica', 'Estadística deportiva', 'Promedios, tendencias, rendimiento de equipos e interpretación de datos.', 3, 800],
  ['analisis', 'Análisis', 'Comparación de equipos, interpretación de datos y análisis de escenarios.', 4, 1500],
  ['simulacion', 'Simulación', 'Aplica lo aprendido con escenarios y saldo virtual BG.', 5, 2500],
];

const SEED_LECCIONES = [
  [1, '¿Qué es una apuesta deportiva?', 'Definición, origen de las cuotas y por qué este curso no usa dinero real.',
    'Una apuesta deportiva es un acuerdo sobre el resultado de un evento deportivo. BetGO estudia únicamente su lógica matemática: no hay depósitos ni dinero real.', 6, 1],
  [1, 'Cuotas decimales', 'Cómo leer una cuota decimal y convertirla en ganancia potencial.',
    'Ganancia neta = stake × (cuota − 1). Con cuota 2.00 y 100 BG el retorno total es 200 BG.', 8, 2],
  [1, 'Probabilidad básica', 'Frecuencia relativa, espacio muestral y eventos simples.',
    'P(A) = casos favorables / casos posibles, con valores entre 0 y 1.', 8, 3],
  [2, 'Probabilidad implícita', 'Convertir cuotas en probabilidades y detectar el margen del mercado.',
    'Probabilidad implícita = 1 / cuota. La suma de todos los resultados supera el 100%: ese exceso es el margen.', 9, 1],
  [2, 'Riesgo y valor esperado', 'EV, volatilidad y por qué aciertos frecuentes no implican beneficio.',
    'EV = P(acierto) × ganancia neta − P(fallo) × stake.', 10, 2],
  [3, 'Promedios y tendencias', 'Media, mediana, rachas y muestras pequeñas.',
    'El promedio resume rendimiento pero esconde la variabilidad.', 9, 1],
  [3, 'Enfrentamientos directos (H2H)', 'Cómo leer el historial sin sobrevalorarlo.',
    'El H2H aporta contexto, pero los equipos cambian: úsalo como una señal más.', 8, 2],
  [4, 'Comparar equipos con datos', 'Métricas clave: xG, posesión, tiros, ritmo y eficiencia.',
    'Comparar equipos es comparar procesos, no solo resultados.', 10, 1],
  [4, 'Análisis de escenarios', 'Trabajar con hipótesis: localía, bajas, ritmo y clima.',
    'Un escenario combina factores; analizar es plantear hipótesis y contrastarlas con datos.', 10, 2],
  [5, 'Del análisis a la decisión', 'Criterios para decidir cuándo practicar un escenario y cuándo abstenerse.',
    'Decidir bien incluye no decidir: si los datos no justifican un escenario, la mejor práctica es abstenerse.', 9, 1],
  [5, 'Gestión de bankroll virtual', 'Unidades, exposición y disciplina con saldo BG.',
    'Trata tu saldo BG como una banca: define unidades y respeta tu exposición máxima.', 8, 2],
];

const SEED_PREGUNTAS = [
  [1, '¿Cuál es el propósito principal de BetGO?', 'Apostar dinero real', 'Aprender probabilidad y análisis con saldo virtual', 'Vender pronósticos', 'Retirar ganancias', 1],
  [1, 'La cuota publicada por un libro de apuestas representa:', 'El resultado garantizado', 'El pago potencial y la probabilidad implícita del mercado', 'La estadística del equipo', 'El número de goles', 1],
  [2, '¿Qué retorno total da una cuota decimal de 2.00 con 100 BG?', '100 BG', '150 BG', '200 BG', '2.00 BG', 2],
  [2, 'La ganancia neta con cuota 3.50 y stake 40 BG es:', '40 BG', '100 BG', '140 BG', '35 BG', 1],
  [4, 'La probabilidad implícita de una cuota de 2.00 es:', '25%', '40%', '50%', '100%', 2],
  [4, 'El exceso sobre el 100% en la suma de implícitas se llama:', 'Valor esperado', 'Margen u overround', 'Varianza', 'Cuota justa', 1],
  [5, 'El valor esperado negativo indica que:', 'Ganarás seguro', 'A largo plazo el escenario pierde', 'La cuota es alta', 'No hay riesgo', 1],
  [10, 'La abstención (no simular) es:', 'Un error', 'Una decisión válida cuando los datos no justifican el escenario', 'Una pérdida de XP', 'Solo para expertos', 1],
];

const SEED_MISIONES = [
  ['Lección', 'Completa una lección', 'Termina cualquier lección de una ruta de aprendizaje.', 15, 1],
  ['Quiz', 'Responde 3 preguntas correctamente', 'Acierta al menos 3 preguntas en los cuestionarios de hoy.', 20, 3],
  ['Simulación', 'Ejecuta una simulación', 'Practica un escenario deportivo con saldo virtual BG.', 25, 1],
  ['Análisis', 'Revisa un partido en vivo', 'Consulta las estadísticas de un partido en vivo y su posesión.', 10, 1],
];

const SEED_LOGROS = [
  ['ach-1', 'Primeros pasos', 'Completa tu primera lección.', '1 lección completada'],
  ['ach-2', 'Mente curiosa', 'Completa 5 lecciones.', '5 lecciones'],
  ['ach-3', 'Ruta iniciada', 'Completa todas las lecciones de una ruta.', '1 ruta completa'],
  ['ach-4', 'Sin errores', 'Obtén 100% en un cuestionario.', 'Quiz perfecto'],
  ['ach-5', 'Probabilidad clara', 'Completa la ruta de Probabilidad.', 'Ruta 2 completa'],
  ['ach-6', 'Analista de datos', 'Completa la ruta de Estadística deportiva.', 'Ruta 3 completa'],
  ['ach-7', 'Primera simulación', 'Ejecuta tu primera simulación virtual.', '1 simulación'],
  ['ach-8', 'Banca disciplinada', 'Ejecuta 10 simulaciones registradas.', '10 simulaciones'],
  ['ach-9', 'Racha de 3', 'Mantén una racha de 3 días.', 'Racha 3 días'],
  ['ach-10', 'Racha de 7', 'Mantén una racha de 7 días.', 'Racha 7 días'],
  ['ach-11', 'Nivel 5', 'Alcanza el nivel 5 por XP.', '2.500 XP'],
  ['ach-12', 'Estratega fantasy', 'Publica tu primer once fantasy.', '1 plantilla fantasy'],
];

const SEED_PARTIDOS = [
  ['LaLiga', 'Rayo Vallecano', 'Girona', '2026-04-10 23:00', 'en_vivo', 1, 1, 2.15, 3.30, 3.45],
  ['LaLiga', 'Real Madrid', 'Barcelona', '2026-04-10 22:00', 'en_vivo', 2, 1, 1.85, 3.60, 4.20],
  ['Premier League', 'Liverpool', 'Arsenal', '2026-04-10 21:00', 'en_vivo', 1, 0, 1.70, 3.80, 4.60],
  ['Serie A', 'Milan', 'Inter', '2026-04-10 20:45', 'en_vivo', 0, 0, 2.40, 3.20, 2.95],
  ['LaLiga', 'Sevilla', 'Betis', '2026-04-11 14:00', 'programado', null, null, 2.30, 3.25, 3.10],
  ['LaLiga', 'Atlético', 'Valencia', '2026-04-11 17:15', 'programado', null, null, 1.60, 3.90, 5.50],
];

const SEED_CONFIG = [
  ['modo_mantenimiento', 'desactivado'],
  ['registro_abierto', 'true'],
  ['api_deportiva', 'espn'],
  ['servicio_chatbot', 'local'],
  ['umbral_edad', '18'],
  ['dinero_real', 'deshabilitado'],
  ['clave_localstorage', 'betgo-progress-v1'],
];

const SEED_JUGADORES = [
  ['Thibaut Courtois', 'Real Madrid', 'POR', 8.5, 7.2],
  ['Antonio Rüdiger', 'Real Madrid', 'DEF', 7.8, 6.9],
  ['Federico Valverde', 'Real Madrid', 'MED', 9.6, 7.8],
  ['Vinícius Júnior', 'Real Madrid', 'DEL', 12.4, 8.4],
  ['Marc-André ter Stegen', 'Barcelona', 'POR', 8.2, 6.8],
  ['Pau Cubarsí', 'Barcelona', 'DEF', 7.1, 7.5],
  ['Pedri', 'Barcelona', 'MED', 10.2, 8.1],
  ['Robert Lewandowski', 'Barcelona', 'DEL', 11.8, 7.9],
  ['Jan Oblak', 'Atlético', 'POR', 7.9, 7.0],
  ['José María Giménez', 'Atlético', 'DEF', 6.8, 6.4],
  ['Koke', 'Atlético', 'MED', 6.5, 6.2],
  ['Antoine Griezmann', 'Atlético', 'DEL', 9.4, 7.3],
  ['Unai Simón', 'Athletic', 'POR', 6.9, 6.7],
  ['Nico Williams', 'Athletic', 'DEL', 8.8, 8.0],
  ['Alisson Becker', 'Liverpool', 'POR', 8.7, 7.4],
  ['Virgil van Dijk', 'Liverpool', 'DEF', 8.9, 7.6],
  ['Mohamed Salah', 'Liverpool', 'DEL', 12.0, 8.6],
  ['David Raya', 'Arsenal', 'POR', 7.2, 7.1],
  ['William Saliba', 'Arsenal', 'DEF', 8.1, 7.7],
  ['Bukayo Saka', 'Arsenal', 'DEL', 11.2, 8.2],
  ['Mike Maignan', 'Milan', 'POR', 7.4, 7.0],
  ['Rafael Leão', 'Milan', 'DEL', 9.1, 7.4],
  ['Yann Sommer', 'Inter', 'POR', 7.0, 6.9],
  ['Nicolò Barella', 'Inter', 'MED', 8.6, 7.5],
];

const SEED_USUARIOS = [
  ['Admin BetGO', 'admin@betgo.local', 'Admin123!', 'admin'],
  ['Editor BetGO', 'editor@betgo.local', 'Editor123!', 'editor'],
  ['Alumno BetGO', 'alumno@betgo.local', 'Alumno123!', 'usuario'],
];

function seed(db) {
  const count = (t) => db.prepare(`SELECT COUNT(*) AS n FROM ${t}`).get().n;

  if (count('cursos') === 0) {
    db.exec('BEGIN');
    try {
      const insCurso = db.prepare('INSERT INTO cursos (codigo,titulo,descripcion,orden,xp_minimo) VALUES (?,?,?,?,?)');
      for (const c of SEED_CURSOS) insCurso.run(...c);
      // lecciones referencian curso por id de inserción en orden (1..5)
      const cursoId = {};
      for (const row of db.prepare('SELECT id, codigo FROM cursos').all()) cursoId[row.codigo] = row.id;
      const codigos = ['fundamentos', 'probabilidad', 'estadistica', 'analisis', 'simulacion'];
      const insLec = db.prepare('INSERT INTO lecciones (curso_id,titulo,resumen,contenido,minutos,orden) VALUES (?,?,?,?,?,?)');
      // SEED_LECCIONES usa curso_id 1..5 = índice de codigos
      const leccionRows = [];
      for (const l of SEED_LECCIONES) {
        const cid = cursoId[codigos[l[0] - 1]];
        insLec.run(cid, l[1], l[2], l[3], l[4], l[5]);
        leccionRows.push(db.prepare('SELECT id FROM lecciones WHERE titulo = ?').get(l[1]));
      }
      const insPre = db.prepare('INSERT INTO preguntas (leccion_id,enunciado,opcion_a,opcion_b,opcion_c,opcion_d,correcta) VALUES (?,?,?,?,?,?,?)');
      // SEED_PREGUNTAS usa leccion_id del seed original (1..11 en orden de inserción)
      for (const p of SEED_PREGUNTAS) {
        const lec = leccionRows[p[0] - 1];
        insPre.run(lec.id, p[1], p[2], p[3], p[4], p[5], p[6]);
      }
      const insMis = db.prepare('INSERT INTO misiones (tipo,titulo,descripcion,xp,objetivo) VALUES (?,?,?,?,?)');
      for (const m of SEED_MISIONES) insMis.run(...m);
      const insLog = db.prepare('INSERT INTO logros (codigo,titulo,descripcion,condicion) VALUES (?,?,?,?)');
      for (const l of SEED_LOGROS) insLog.run(...l);
      const insPar = db.prepare('INSERT INTO partidos (liga,equipo_local,equipo_visit,fecha,estado,marcador_local,marcador_visit,cuota_local,cuota_empate,cuota_visit) VALUES (?,?,?,?,?,?,?,?,?,?)');
      for (const p of SEED_PARTIDOS) insPar.run(...p);
      const insConf = db.prepare('INSERT INTO configuracion (clave,valor) VALUES (?,?)');
      for (const c of SEED_CONFIG) insConf.run(...c);
      db.exec('COMMIT');
    } catch (err) {
      db.exec('ROLLBACK');
      throw err;
    }
  } else {
    // Asegura config por si la BD existía sin ella
    const insConf = db.prepare('INSERT OR IGNORE INTO configuracion (clave,valor) VALUES (?,?)');
    for (const c of SEED_CONFIG) insConf.run(...c);
  }

  if (count('jugadores_fantasy') === 0) {
    const ins = db.prepare('INSERT INTO jugadores_fantasy (nombre,equipo,posicion,precio,forma) VALUES (?,?,?,?,?)');
    for (const j of SEED_JUGADORES) ins.run(...j);
  }

  // Usuarios del contrato: solo se insertan si el email no existe (no se borra nada).
  const insUser = db.prepare(
    'INSERT INTO usuarios (nombre,email,password_hash,rol,xp,nivel,saldo_virtual) VALUES (?,?,?,?,0,1,1000)',
  );
  for (const [nombre, email, password, rol] of SEED_USUARIOS) {
    const exists = db.prepare('SELECT 1 FROM usuarios WHERE email = ?').get(email);
    if (!exists) insUser.run(nombre, email, hashPassword(password), rol);
  }
}

export function openDb(dbPath = DEFAULT_DB_PATH) {
  if (dbPath !== ':memory:') {
    fs.mkdirSync(path.dirname(dbPath), { recursive: true });
  }
  const db = new DatabaseSync(dbPath);
  db.exec('PRAGMA foreign_keys = ON');
  migrate(db);
  seed(db);
  return db;
}
