"""Crea la base de datos SQLite de BetGO con el esquema documentado y datos demo.

Uso:  python tools/init_db.py
Salida: db/betgo.sqlite
"""
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, 'db', 'betgo.sqlite')

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS usuarios (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    rol             TEXT NOT NULL DEFAULT 'usuario' CHECK (rol IN ('usuario','admin')),
    xp              INTEGER NOT NULL DEFAULT 0,
    nivel           INTEGER NOT NULL DEFAULT 1,
    racha_dias      INTEGER NOT NULL DEFAULT 0,
    saldo_virtual   REAL NOT NULL DEFAULT 1000,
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
    liga          TEXT NOT NULL,
    equipo_local  TEXT NOT NULL,
    equipo_visit  TEXT NOT NULL,
    fecha         TEXT,
    estado        TEXT NOT NULL DEFAULT 'programado'
                  CHECK (estado IN ('programado','en_vivo','finalizado')),
    marcador_local INTEGER,
    marcador_visit INTEGER,
    cuota_local   REAL,
    cuota_empate  REAL,
    cuota_visit   REAL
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
    resultado     TEXT NOT NULL CHECK (resultado IN ('ganada','perdida')),
    delta_saldo   REAL NOT NULL,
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
"""


def seed(conn):
    cur = conn.cursor()
    if cur.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0]:
        print('La base de datos ya contiene datos; se conservan.')
        return

    usuarios = [
        ('Valeria Sandoval', 'valeria@betgo.demo', 'pbkdf2:demo', 'usuario', 14250, 9, 21, 1840.0, 'learn', 'activo'),
        ('Marcos Trujillo', 'marcos@betgo.demo', 'pbkdf2:demo', 'usuario', 11080, 8, 14, 1210.5, 'learn', 'activo'),
        ('Lucía Ramírez', 'lucia@betgo.demo', 'pbkdf2:demo', 'usuario', 9640, 8, 12, 990.0, 'test', 'activo'),
        ('Andrés Paredes', 'andres@betgo.demo', 'pbkdf2:demo', 'usuario', 7210, 7, 9, 760.0, 'learn', 'suspendido'),
        ('Camila Vera', 'camila@betgo.demo', 'pbkdf2:demo', 'usuario', 6480, 7, 8, 1420.0, 'learn', 'activo'),
        ('Diego Morales', 'diego@betgo.demo', 'pbkdf2:demo', 'usuario', 4920, 6, 6, 1105.0, 'test', 'activo'),
        ('Sofía Lara', 'sofia@betgo.demo', 'pbkdf2:demo', 'usuario', 4310, 6, 5, 880.0, 'learn', 'activo'),
        ('Pengü Demo', 'alumno@betgo.demo', 'pbkdf2:demo', 'usuario', 2450, 4, 7, 1000.0, 'learn', 'activo'),
        ('Admin BetGO', 'admin@betgo.demo', 'pbkdf2:demo', 'admin', 0, 1, 0, 0.0, 'learn', 'activo'),
    ]
    cur.executemany(
        'INSERT INTO usuarios (nombre,email,password_hash,rol,xp,nivel,racha_dias,saldo_virtual,modo_inicio,estado) '
        'VALUES (?,?,?,?,?,?,?,?,?,?)',
        usuarios,
    )

    cursos = [
        ('fundamentos', 'Fundamentos', 'Qué son las apuestas deportivas, las cuotas y la probabilidad básica.', 1, 0),
        ('probabilidad', 'Probabilidad', 'Probabilidad implícita, probabilidad matemática, riesgo y valor esperado.', 2, 0),
        ('estadistica', 'Estadística deportiva', 'Promedios, tendencias, rendimiento de equipos e interpretación de datos.', 3, 800),
        ('analisis', 'Análisis', 'Comparación de equipos, interpretación de datos y análisis de escenarios.', 4, 1500),
        ('simulacion', 'Simulación', 'Aplica lo aprendido con escenarios y saldo virtual BG.', 5, 2500),
    ]
    cur.executemany('INSERT INTO cursos (codigo,titulo,descripcion,orden,xp_minimo) VALUES (?,?,?,?,?)', cursos)

    lecciones = [
        (1, '¿Qué es una apuesta deportiva?', 'Definición, origen de las cuotas y por qué este curso no usa dinero real.',
         'Una apuesta deportiva es un acuerdo sobre el resultado de un evento deportivo. BetGO estudia únicamente su lógica matemática: no hay depósitos ni dinero real.', 6, 1),
        (1, 'Cuotas decimales', 'Cómo leer una cuota decimal y convertirla en ganancia potencial.',
         'Ganancia neta = stake × (cuota − 1). Con cuota 2.00 y 100 BG el retorno total es 200 BG.', 8, 2),
        (1, 'Probabilidad básica', 'Frecuencia relativa, espacio muestral y eventos simples.',
         'P(A) = casos favorables / casos posibles, con valores entre 0 y 1.', 8, 3),
        (2, 'Probabilidad implícita', 'Convertir cuotas en probabilidades y detectar el margen del mercado.',
         'Probabilidad implícita = 1 / cuota. La suma de todos los resultados supera el 100%: ese exceso es el margen.', 9, 1),
        (2, 'Riesgo y valor esperado', 'EV, volatilidad y por qué aciertos frecuentes no implican beneficio.',
         'EV = P(acierto) × ganancia neta − P(fallo) × stake.', 10, 2),
        (3, 'Promedios y tendencias', 'Media, mediana, rachas y muestras pequeñas.',
         'El promedio resume rendimiento pero esconde la variabilidad.', 9, 1),
        (3, 'Enfrentamientos directos (H2H)', 'Cómo leer el historial sin sobrevalorarlo.',
         'El H2H aporta contexto, pero los equipos cambian: úsalo como una señal más.', 8, 2),
        (4, 'Comparar equipos con datos', 'Métricas clave: xG, posesión, tiros, ritmo y eficiencia.',
         'Comparar equipos es comparar procesos, no solo resultados.', 10, 1),
        (4, 'Análisis de escenarios', 'Trabajar con hipótesis: localía, bajas, ritmo y clima.',
         'Un escenario combina factores; analizar es plantear hipótesis y contrastarlas con datos.', 10, 2),
        (5, 'Del análisis a la decisión', 'Criterios para decidir cuándo practicar un escenario y cuándo abstenerse.',
         'Decidir bien incluye no decidir: si los datos no justifican un escenario, la mejor práctica es abstenerse.', 9, 1),
        (5, 'Gestión de bankroll virtual', 'Unidades, exposición y disciplina con saldo BG.',
         'Trata tu saldo BG como una banca: define unidades y respeta tu exposición máxima.', 8, 2),
    ]
    cur.executemany(
        'INSERT INTO lecciones (curso_id,titulo,resumen,contenido,minutos,orden) VALUES (?,?,?,?,?,?)',
        lecciones,
    )

    preguntas = [
        (1, '¿Cuál es el propósito principal de BetGO?', 'Apostar dinero real', 'Aprender probabilidad y análisis con saldo virtual', 'Vender pronósticos', 'Retirar ganancias', 1),
        (1, 'La cuota publicada por un libro de apuestas representa:', 'El resultado garantizado', 'El pago potencial y la probabilidad implícita del mercado', 'La estadística del equipo', 'El número de goles', 1),
        (2, '¿Qué retorno total da una cuota decimal de 2.00 con 100 BG?', '100 BG', '150 BG', '200 BG', '2.00 BG', 2),
        (2, 'La ganancia neta con cuota 3.50 y stake 40 BG es:', '40 BG', '100 BG', '140 BG', '35 BG', 1),
        (4, 'La probabilidad implícita de una cuota de 2.00 es:', '25%', '40%', '50%', '100%', 2),
        (4, 'El exceso sobre el 100% en la suma de implícitas se llama:', 'Valor esperado', 'Margen u overround', 'Varianza', 'Cuota justa', 1),
        (5, 'El valor esperado negativo indica que:', 'Ganarás seguro', 'A largo plazo el escenario pierde', 'La cuota es alta', 'No hay riesgo', 1),
        (10, 'La abstención (no simular) es:', 'Un error', 'Una decisión válida cuando los datos no justifican el escenario', 'Una pérdida de XP', 'Solo para expertos', 1),
    ]
    cur.executemany(
        'INSERT INTO preguntas (leccion_id,enunciado,opcion_a,opcion_b,opcion_c,opcion_d,correcta) VALUES (?,?,?,?,?,?,?)',
        preguntas,
    )

    partidos = [
        ('LaLiga', 'Rayo Vallecano', 'Girona', '2026-04-10 23:00', 'en_vivo', 1, 1, 2.15, 3.30, 3.45),
        ('LaLiga', 'Real Madrid', 'Barcelona', '2026-04-10 22:00', 'en_vivo', 2, 1, 1.85, 3.60, 4.20),
        ('Premier League', 'Liverpool', 'Arsenal', '2026-04-10 21:00', 'en_vivo', 1, 0, 1.70, 3.80, 4.60),
        ('Serie A', 'Milan', 'Inter', '2026-04-10 20:45', 'en_vivo', 0, 0, 2.40, 3.20, 2.95),
        ('LaLiga', 'Sevilla', 'Betis', '2026-04-11 14:00', 'programado', None, None, 2.30, 3.25, 3.10),
        ('LaLiga', 'Atlético', 'Valencia', '2026-04-11 17:15', 'programado', None, None, 1.60, 3.90, 5.50),
    ]
    cur.executemany(
        'INSERT INTO partidos (liga,equipo_local,equipo_visit,fecha,estado,marcador_local,marcador_visit,cuota_local,cuota_empate,cuota_visit) '
        'VALUES (?,?,?,?,?,?,?,?,?,?)',
        partidos,
    )

    simulaciones = [
        (8, 2, 'local', 1.85, 54.1, 50.0, 'Mejor forma reciente y localía', 'ganada', 42.5, 20, '2026-04-01 18:20'),
        (8, 3, 'visitante', 4.60, 21.7, 30.0, 'Valor alto en cuota visitante', 'perdida', -30.0, 20, '2026-04-02 19:05'),
        (1, 1, 'empate', 3.30, 30.3, 40.0, 'Equipos parejos en xG', 'ganada', 92.0, 20, '2026-04-03 20:11'),
        (2, 4, 'local', 2.40, 41.7, 25.0, 'Inter con bajas defensivas', 'perdida', -25.0, 20, '2026-04-04 17:40'),
        (3, 2, 'visitante', 4.20, 23.8, 20.0, 'Racha visitante en el Bernabéu', 'perdida', -20.0, 20, '2026-04-05 21:30'),
    ]
    cur.executemany(
        'INSERT INTO simulaciones (usuario_id,partido_id,resultado_elegido,cuota,probabilidad,stake,motivo,resultado,delta_saldo,xp_otorgado,fecha) '
        'VALUES (?,?,?,?,?,?,?,?,?,?,?)',
        simulaciones,
    )

    misiones = [
        ('Lección', 'Completa una lección', 'Termina cualquier lección de una ruta de aprendizaje.', 15, 1),
        ('Quiz', 'Responde 3 preguntas correctamente', 'Acierta al menos 3 preguntas en los cuestionarios de hoy.', 20, 3),
        ('Simulación', 'Ejecuta una simulación', 'Practica un escenario deportivo con saldo virtual BG.', 25, 1),
        ('Análisis', 'Revisa un partido en vivo', 'Consulta las estadísticas de un partido en vivo y su posesión.', 10, 1),
    ]
    cur.executemany('INSERT INTO misiones (tipo,titulo,descripcion,xp,objetivo) VALUES (?,?,?,?,?)', misiones)

    usuario_misiones = [
        (8, 1, 1, 0), (8, 2, 2, 0), (8, 4, 1, 1),
        (1, 1, 1, 1), (1, 2, 3, 1), (1, 3, 1, 1),
    ]
    cur.executemany(
        'INSERT INTO usuario_misiones (usuario_id,mision_id,progreso,reclamada) VALUES (?,?,?,?)',
        usuario_misiones,
    )

    logros = [
        ('ach-1', 'Primeros pasos', 'Completa tu primera lección.', '1 lección completada'),
        ('ach-2', 'Mente curiosa', 'Completa 5 lecciones.', '5 lecciones'),
        ('ach-3', 'Ruta iniciada', 'Completa todas las lecciones de una ruta.', '1 ruta completa'),
        ('ach-4', 'Sin errores', 'Obtén 100% en un cuestionario.', 'Quiz perfecto'),
        ('ach-5', 'Probabilidad clara', 'Completa la ruta de Probabilidad.', 'Ruta 2 completa'),
        ('ach-6', 'Analista de datos', 'Completa la ruta de Estadística deportiva.', 'Ruta 3 completa'),
        ('ach-7', 'Primera simulación', 'Ejecuta tu primera simulación virtual.', '1 simulación'),
        ('ach-8', 'Banca disciplinada', 'Ejecuta 10 simulaciones registradas.', '10 simulaciones'),
        ('ach-9', 'Racha de 3', 'Mantén una racha de 3 días.', 'Racha 3 días'),
        ('ach-10', 'Racha de 7', 'Mantén una racha de 7 días.', 'Racha 7 días'),
        ('ach-11', 'Nivel 5', 'Alcanza el nivel 5 por XP.', '2.500 XP'),
        ('ach-12', 'Estratega fantasy', 'Publica tu primer once fantasy.', '1 plantilla fantasy'),
    ]
    cur.executemany('INSERT INTO logros (codigo,titulo,descripcion,condicion) VALUES (?,?,?,?)', logros)

    usuario_logros = [
        (8, 1), (8, 2), (8, 7), (8, 9), (8, 10),
        (1, 1), (1, 2), (1, 3), (1, 4), (1, 7), (1, 8), (1, 10), (1, 11),
        (2, 1), (2, 2), (2, 7), (2, 11),
    ]
    cur.executemany('INSERT INTO usuario_logros (usuario_id,logro_id) VALUES (?,?)', usuario_logros)

    progreso = [
        (8, 1, 1), (8, 2, 1),
        (1, 1, 1), (1, 2, 1), (1, 3, 1), (1, 4, 1), (1, 5, 1), (1, 6, 1),
        (2, 1, 1), (2, 2, 1), (2, 3, 1), (2, 4, 1),
        (3, 1, 1), (3, 2, 1),
    ]
    cur.executemany('INSERT INTO progreso_lecciones (usuario_id,leccion_id,completada) VALUES (?,?,?)', progreso)

    respuestas = [
        (8, 1, 1, 1), (8, 2, 1, 1), (8, 3, 2, 1),
        (8, 3, 2, 1), (8, 4, 1, 1),
        (1, 5, 2, 1), (1, 6, 1, 1), (1, 7, 1, 1), (1, 8, 1, 1),
    ]
    cur.executemany('INSERT INTO respuestas_usuario (usuario_id,pregunta_id,seleccion,acertada) VALUES (?,?,?,?)', respuestas)

    chat = [
        (8, '¿Qué es una cuota decimal?', 'La cuota decimal indica el pago total por cada unidad apostada (virtual). Ganancia neta = stake × (cuota − 1).'),
        (8, '¿Cómo funcionan los XP?', 'Ganas XP al completar lecciones (+10), acertar preguntas (+5), finalizar misiones (+15), ejecutar simulaciones (+20) y mantener tu racha.'),
        (1, '¿Qué es la probabilidad implícita?', 'Es 1 / cuota. Una cuota de 2.00 implica 50%.'),
    ]
    cur.executemany('INSERT INTO chatbot_sesiones (usuario_id,mensaje,respuesta) VALUES (?,?,?)', chat)

    config = [
        ('modo_mantenimiento', 'desactivado'),
        ('registro_abierto', 'true'),
        ('api_deportiva', 'mock'),
        ('servicio_chatbot', 'local'),
        ('umbral_edad', '18'),
        ('dinero_real', 'deshabilitado'),
        ('clave_localstorage', 'betgo-progress-v1'),
    ]
    cur.executemany('INSERT INTO configuracion (clave,valor) VALUES (?,?)', config)

    conn.commit()
    print('Datos demo insertados.')


def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    seed(conn)
    tablas = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    print('Base de datos:', DB_PATH)
    for t in tablas:
        n = conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
        print(f'  {t:24s} {n:4d} filas')
    conn.close()


if __name__ == '__main__':
    main()
