# -*- coding: utf-8 -*-
"""Contenido de los documentos 04 (Arquitectura), 05 (Base de Datos),
06 (Diseno UI/UX) y 07 (Diagramas UML)."""
from doc_engine import BUL, BOX, CAP, H2, H3, NOTE, NUM, P, PRE, TBL

SECCION_02 = "02 · Arquitectura y Diseño"

# ===========================================================================
# 04_Arquitectura_del_Software
# ===========================================================================
doc_04 = {
    "title": "04. Arquitectura del Software",
    "subtitle": "Vista general, patrón de capas, componentes y decisiones de diseño",
    "section": SECCION_02,
    "toc": [
        "1. Vista general de la arquitectura",
        "2. Patrón de capas",
        "3. Diagrama de componentes",
        "4. Flujo de datos de extremo a extremo",
        "5. Decisiones de diseño",
        "6. Arquitectura de carpetas del proyecto",
        "7. Escalabilidad futura",
    ],
    "chapters": [
        ("1. Vista general de la arquitectura", [
            P("La arquitectura de BetGO separa la interfaz de usuario, la lógica del sistema, la "
              "persistencia de datos y los servicios externos. Esta separación permite desarrollar, "
              "probar y mantener cada capa de forma independiente, y facilita la evolución desde el MVP "
              "demostrable (frontend con persistencia local) hacia una arquitectura cliente–servidor "
              "completa."),
            *BOX([
                "  USUARIO (18+)",
                "      │",
                "      ▼",
                "  FRONTEND  ─── React + Vite + CSS  (SPA responsiva)",
                "      │",
                "      ▼",
                "  BACKEND / API  ─── Node.js + Express  (propuesto)",
                "      │",
                "      ├──────────►  BASE DE DATOS  ─── PostgreSQL  (propuesta)",
                "      │",
                "      ├──────────►  API DEPORTIVA  ─── partidos y resultados",
                "      │",
                "      └──────────►  SERVICIO DE CHATBOT  ─── asistencia IA",
                "",
                "  Persistencia en el MVP académico: SQLite vía API REST",
            ]),
            CAP("Figura 1.1 — Vista general de la arquitectura propuesta."),
        ]),
        ("2. Patrón de capas", [
            P("El sistema adopta un patrón de capas con responsabilidades bien delimitadas."),
            *TBL(
                ["Capa", "Responsabilidad", "Tecnología"],
                [
                    ["Presentación (Frontend)", "Interfaz web responsiva: Inicio, Scores, Fantasy, Aprendizaje, Simulación, Ranking, Misiones, Logros, Perfil, Ajustes, Chatbot y Panel Admin.", "React + Vite + CSS"],
                    ["Lógica de aplicación (API)", "Autenticación, reglas del sistema, cálculo de XP y niveles, resolución de simulaciones y coordinación de módulos.", "Node.js + Express (propuesto)"],
                    ["Persistencia (Base de datos)", "Almacenamiento de usuarios, cursos, lecciones, preguntas, progreso, partidos, simulaciones, misiones y logros.", "PostgreSQL (propuesta) / localStorage (demo)"],
                    ["Servicios externos", "Datos deportivos (partidos, resultados, estadísticas) y asistencia conversacional.", "API deportiva + servicio de chatbot"],
                ],
            ),
            H2("2.1 Dependencias entre capas"),
            *BUL([
                "La capa de presentación no accede directamente a la base de datos; se comunica mediante la API.",
                "La capa de lógica de aplicación concentra las reglas de negocio (saldo virtual, XP, niveles, desbloqueos).",
                "Los servicios externos se integran a través de adaptadores, de modo que pueden sustituirse sin alterar el núcleo.",
                "En el MVP académico, las funciones de la API y de persistencia se ejecutan en el frontend, manteniendo los mismos contratos lógicos.",
            ]),
        ]),
        ("3. Diagrama de componentes", [
            P("Los componentes principales del frontend y su relación se describen a continuación. Cada "
              "componente encapsula una responsabilidad y se comunica mediante props y estado global local."),
            *BOX([
                "┌───────────────────────── BetGO App Shell ─────────────────────────┐",
                "│  Router / Estado (API REST → SQLite)                     │",
                "│                                                                  │",
                "│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐            │",
                "│  │ Auth     │ │ Learn    │ │ Sim      │ │ Fantasy  │            │",
                "│  │ Login    │ │ Routes   │ │ Engine   │ │ Builder  │            │",
                "│  │ Onboard  │ │ Lesson   │ │ History  │ │ Points   │            │",
                "│  └──────────┘ │ Quiz     │ └──────────┘ └──────────┘            │",
                "│               └──────────┘                                      │",
                "│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐            │",
                "│  │ Gamif.   │ │ Scores   │ │ Chatbot  │ │ Admin    │            │",
                "│  │ XP/Lvl   │ │ MatchList│ │ Panel    │ │ Console  │            │",
                "│  │ Streak   │ │ LiveCard │ │ FAQ/NLP  │ │ CRUD     │            │",
                "│  │ Missions │ └──────────┘ └──────────┘ └──────────┘            │",
                "│  │ Achieve  │                                                   │",
                "│  │ Ranking  │                                                   │",
                "│  └──────────┘                                                   │",
                "└──────────────────────────────────────────────────────────────────┘",
            ]),
            CAP("Figura 3.1 — Componentes principales de la aplicación."),
            *TBL(
                ["Componente", "Responsabilidad", "Interfaz principal"],
                [
                    ["App Shell / Router", "Estructura global, navegación lateral (escritorio) y barra inferior (móvil), carga del estado persistido.", "props de navegación"],
                    ["Auth (Login / Onboarding)", "Registro, inicio de sesión simulado y onboarding en dos pasos.", "formularios controlados"],
                    ["Learn (Routes / Lesson / Quiz)", "Catálogo curricular, lecciones, cuestionarios y casos finales.", "contenido + evaluador"],
                    ["Sim Engine", "Selección de partido, escenario y stake; cálculo de retorno y resolución.", "motor de simulación"],
                    ["Gamification", "XP, niveles numéricos (1–10), rachas, misiones, logros y ranking.", "cálculo derivado"],
                    ["Fantasy Builder", "Armado de equipos con presupuesto y cálculo de puntos de rendimiento.", "lista de jugadores"],
                    ["Scores / MatchList", "Partidos demo con estado en vivo, filtros y marcadores.", "adaptador de datos"],
                    ["Chatbot Panel", "Asistente conversacional reutilizable, con base de respuestas o servicio IA.", "panel lateral"],
                    ["Admin Console", "Gestión de usuarios, contenido, partidos, gamificación y reportes.", "tablas CRUD"],
                ],
            ),
        ]),
        ("4. Flujo de datos de extremo a extremo", [
            P("A continuación se describe el recorrido de un evento educativo típico (completar una lección) "
              "a través de las capas."),
            *NUM([
                "El usuario envía sus respuestas del quiz desde la interfaz (capa de presentación).",
                "El validador de la capa de lógica verifica que todas las preguntas estén respondidas y que el usuario tenga el permiso (lección desbloqueada).",
                "El evaluador compara las respuestas con el catálogo de preguntas y calcula el XP obtenido (+10 por lección, +5 por respuesta correcta).",
                "El motor de gamificación actualiza xp_total, deriva el nivel (Nivel 1–10), verifica desbloqueos y registra la actividad de racha diaria.",
                "La capa de persistencia guarda el nuevo estado (en localStorage en la demo; en PostgreSQL en producción).",
                "La interfaz recibe la confirmación, muestra la retroalimentación, anima la barra de XP y actualiza los chips de nivel, racha y saldo.",
            ]),
            H2("4.1 Secuencia resumida"),
            *BOX([
                "Usuario → UI Quiz → API(log) → Evaluador → Gamificación → BD",
                "   ▲                                              │",
                "   └────────── confirmación + XP + nivel ─────────┘",
            ]),
        ]),
        ("5. Decisiones de diseño", [
            *TBL(
                ["Decisión", "Alternativas consideradas", "Justificación"],
                [
                    ["SPA con React", "Aplicación multipágina, SSR con Next.js", "La interactividad del simulador y la gamificación favorecen una SPA; Vite aporta build rápido y simplicidad escolar."],
                    ["Estado local + persistencia en localStorage", "Context API + backend desde el inicio", "Permite un MVP académicostrable sin infraestructura; el esquema del estado se documenta para migrarlo a la API."],
                    ["Niveles numéricos de XP (1–10)", "Rangos denominativos (Aprendiz, Amateur…)", "Decisión de producto: los niveles numéricos son objetivos, medibles y fáciles de comunicar en la interfaz («Nivel X» + barra de progreso)."],
                    ["Saldo virtual BG", "Puntos abstractos sin unidad", "Una unidad con nombre (BG) hace tangible la simulación educativa y facilita los ejemplos numéricos, sin valor monetario."],
                    ["Chatbot como componente independiente", "Asistente integrado en cada módulo", "Separación de responsabilidades y reutilización desde cualquier pantalla."],
                    ["Datos deportivos mock", "API real desde el inicio", "Elimina dependencias externas en la demo; el adaptador permite sustituir el mock por una API real."],
                    ["CSS propio con identidad oscura", "Framework UI completo (MUI, Tailwind)", "Control total de la identidad visual (verde/negro, acentos lima y menta) y menor peso del bundle."],
                ],
            ),
            H2("5.1 MVP académico frente a producción"),
            *TBL(
                ["Aspecto", "MVP académico (actual)", "Producción (propuesta)"],
                [
                    ["Persistencia", "SQLite vía API REST", "PostgreSQL con API REST"],
                    ["Autenticación", "Sesión simulada en el navegador", "JWT + bcrypt + roles en BD"],
                    ["Datos deportivos", "Conjunto local de prueba", "API deportiva externa"],
                    ["Chatbot", "Motor de respuestas precargadas", "Servicio de IA con contexto"],
                    ["Despliegue", "GitHub Pages / Vercel", "Servidor de aplicación + BD gestionada"],
                ],
            ),
        ]),
        ("6. Arquitectura de carpetas del proyecto", [
            P("La estructura del repositorio refleja la separación por módulos y facilita la incorporación "
              "de nuevos colaboradores."),
            *PRE("""
BetGO/
├── _src/
│   └── BetGO_React_Actualizado/
│       ├── index.html
│       ├── package.json
│       ├── vite.config.js
│       └── src/
│           ├── App.jsx          # shell, rutas y estado global
│           ├── data.js          # rutas, lecciones, misiones, estado inicial
│           ├── styles.css       # identidad visual (tema oscuro)
│           └── main.jsx         # punto de entrada React
├── BETGO_DOCUMENTACION/         # documentación formal (este conjunto)
│   ├── 01_Analisis_y_Planeacion/
│   ├── 02_Arquitectura_y_Diseno/
│   ├── 03_Desarrollo_e_Implementacion/
│   ├── 04_Manuales/
│   └── 05_Documentacion_Educativa/
└── tools/
    ├── doc_engine.py            # motor de generación de PDFs
    ├── content_01.py … content_05.py
    └── gen_docs.py              # generador reproducible de la documentación
"""),
        ]),
        ("7. Escalabilidad futura", [
            P("La arquitectura prevé un crecimiento por etapas sin reescrituras radicales."),
            *NUM([
                "Etapa 1 (actual): SPA con persistencia local; demostración completa del ciclo educativo.",
                "Etapa 2: API REST en Node/Express con PostgreSQL; migración del esquema de estado local al modelo relacional descrito en el documento 05.",
                "Etapa 3: autenticación robusta (JWT), control de acceso por rol en servidor y auditoría de eventos.",
                "Etapa 4: integración de API deportiva real y servicio de chatbot basado en modelos de lenguaje.",
                "Etapa 5: analítica de aprendizaje, recomendación de rutas y adaptación de dificultad; consideración de aplicación móvil si la adopción lo justifica.",
            ]),
            NOTE("Cada etapa preserva los contratos de los módulos educativos y de gamificación, de modo que el contenido y las reglas de XP no requieren rediseño."),
        ]),
    ],
}

# ===========================================================================
# 05_Base_de_Datos
# ===========================================================================
doc_05 = {
    "title": "05. Base de Datos",
    "subtitle": "Modelo entidad-relación, tablas, relaciones, índices y consultas",
    "section": SECCION_02,
    "toc": [
        "1. Modelo entidad-relación",
        "2. Tablas del modelo",
        "3. Relaciones y claves foráneas",
        "4. Índices sugeridos",
        "5. Código DBML de ejemplo",
        "6. Consultas representativas",
        "7. Notas de migración desde el MVP académico",
    ],
    "chapters": [
        ("1. Modelo entidad-relación", [
            P("La base de datos de BetGO conecta cuatro áreas funcionales: usuarios, aprendizaje, "
              "simulación deportiva y gamificación. El modelo relacional propuesto se implementará en "
              "PostgreSQL; en el MVP académico, un subconjunto equivalente del estado se persiste en "
              "la base de datos SQLite mediante la API REST."),
            *BOX([
                " usuarios ──┬──< progreso_lecciones >── lecciones >── cursos",
                "            ├──< respuestas_usuario  >── preguntas  >── lecciones",
                "            ├──< simulaciones         >── partidos",
                "            ├──< usuario_misiones     >── misiones",
                "            └──< usuario_logros       >── logros",
            ]),
            CAP("Figura 1.1 — Relaciones principales del modelo de datos."),
            H2("1.1 Reglas de integridad"),
            *BUL([
                "El correo electrónico del usuario es único.",
                "El nivel del usuario se deriva de xp_total mediante la tabla de umbrales Nivel 1–10; no se almacena como fuente de verdad.",
                "saldo_virtual es siempre mayor o igual que cero; el sistema rechaza operaciones que lo dejarían negativo.",
                "Una fila de progreso_lecciones es única por el par (usuario_id, leccion_id).",
                "Una misión o un logro se registra una sola vez por usuario en sus tablas puente.",
            ]),
        ]),
        ("2. Tablas del modelo", [
            H2("2.1 usuarios"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador único."],
                    ["email", "VARCHAR(255)", "UNIQUE, NOT NULL", "Correo electrónico de acceso."],
                    ["password_hash", "VARCHAR(255)", "NOT NULL", "Hash de contraseña (bcrypt en producción)."],
                    ["nombre_visible", "VARCHAR(80)", "NOT NULL", "Nombre mostrado en la interfaz y el ranking."],
                    ["rol", "VARCHAR(20)", "NOT NULL, DEFAULT 'usuario'", "Valores: usuario | administrador."],
                    ["fecha_nacimiento", "DATE", "NOT NULL", "Validación de mayoría de edad (18+)."],
                    ["xp_total", "INTEGER", "NOT NULL, DEFAULT 0, CHECK (>= 0)", "Experiencia acumulada."],
                    ["nivel", "INTEGER", "DERIVED", "Nivel 1–10 calculado desde xp_total (columna materializada opcional)."],
                    ["racha_dias", "INTEGER", "NOT NULL, DEFAULT 0", "Días consecutivos con actividad."],
                    ["ultima_actividad", "TIMESTAMP", "NULL", "Última actividad formativa (para el cálculo de racha)."],
                    ["saldo_virtual", "NUMERIC(12,2)", "NOT NULL, DEFAULT 1000.00", "Saldo en unidades BG."],
                    ["punto_partida", "VARCHAR(40)", "NULL", "Onboarding: 'inicio' | 'diagnostico'."],
                    ["estado_cuenta", "VARCHAR(20)", "DEFAULT 'activa'", "activa | suspendida | eliminada."],
                    ["creado_en", "TIMESTAMP", "DEFAULT NOW()", "Fecha de registro."],
                ],
            ),
            H2("2.2 cursos"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador del curso (ruta)."],
                    ["titulo", "VARCHAR(120)", "NOT NULL", "Ej.: Fundamentos, Probabilidad."],
                    ["descripcion", "TEXT", "NULL", "Descripción de la ruta."],
                    ["nivel_ruta", "INTEGER", "NOT NULL", "Orden 1–5 de la ruta."],
                    ["xp_completado", "INTEGER", "DEFAULT 0", "XP de bonificación al completar la ruta."],
                    ["activo", "BOOLEAN", "DEFAULT TRUE", "Disponibilidad en el catálogo."],
                ],
            ),
            H2("2.3 lecciones"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador de la lección."],
                    ["curso_id", "INTEGER", "FK → cursos.id, NOT NULL", "Ruta a la que pertenece."],
                    ["titulo", "VARCHAR(150)", "NOT NULL", "Título de la lección."],
                    ["objetivo", "TEXT", "NULL", "Objetivo de aprendizaje."],
                    ["contenido", "TEXT", "NOT NULL", "Cuerpo explicativo."],
                    ["ejemplo", "TEXT", "NULL", "Ejemplo numérico o contextual."],
                    ["fuente", "VARCHAR(255)", "NULL", "Referencia bibliográfica o web."],
                    ["orden", "INTEGER", "NOT NULL", "Posición dentro de la ruta."],
                    ["xp_leccion", "INTEGER", "DEFAULT 10", "XP por completar la lección."],
                    ["prerrequisito_id", "INTEGER", "FK → lecciones.id, NULL", "Lección previa requerida."],
                ],
            ),
            H2("2.4 progreso_lecciones"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador del registro."],
                    ["usuario_id", "INTEGER", "FK → usuarios.id, NOT NULL", "Usuario."],
                    ["leccion_id", "INTEGER", "FK → lecciones.id, NOT NULL", "Lección."],
                    ["completada", "BOOLEAN", "DEFAULT FALSE", "Estado de finalización."],
                    ["intentos", "INTEGER", "DEFAULT 0", "Número de intentos del quiz."],
                    ["fecha_completado", "TIMESTAMP", "NULL", "Momento de finalización."],
                    ["UNIQUE", "(usuario_id, leccion_id)", "—", "Un registro por usuario y lección."],
                ],
            ),
            H2("2.5 preguntas"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador de la pregunta."],
                    ["leccion_id", "INTEGER", "FK → lecciones.id, NOT NULL", "Lección asociada."],
                    ["enunciado", "TEXT", "NOT NULL", "Texto de la pregunta."],
                    ["opcion_a … opcion_d", "TEXT", "NOT NULL", "Alternativas de respuesta."],
                    ["respuesta_correcta", "CHAR(1)", "NOT NULL", "Valores: A | B | C | D."],
                    ["explicacion", "TEXT", "NULL", "Retroalimentación mostrada al usuario."],
                    ["xp_pregunta", "INTEGER", "DEFAULT 5", "XP por respuesta correcta."],
                ],
            ),
            H2("2.6 respuestas_usuario"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador de la respuesta."],
                    ["usuario_id", "INTEGER", "FK → usuarios.id, NOT NULL", "Usuario."],
                    ["pregunta_id", "INTEGER", "FK → preguntas.id, NOT NULL", "Pregunta respondida."],
                    ["respuesta_elegida", "CHAR(1)", "NOT NULL", "Alternativa seleccionada."],
                    ["es_correcta", "BOOLEAN", "NOT NULL", "Resultado de la calificación."],
                    ["respondida_en", "TIMESTAMP", "DEFAULT NOW()", "Fecha de la respuesta."],
                ],
            ),
            H2("2.7 partidos"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador del partido."],
                    ["liga", "VARCHAR(80)", "NOT NULL", "Competición de demostración."],
                    ["equipo_local", "VARCHAR(80)", "NOT NULL", "Equipo local."],
                    ["equipo_visitante", "VARCHAR(80)", "NOT NULL", "Equipo visitante."],
                    ["fecha_partido", "TIMESTAMP", "NOT NULL", "Fecha y hora programadas."],
                    ["estado", "VARCHAR(20)", "NOT NULL", "proximo | en_vivo | finalizado."],
                    ["marcador_local", "INTEGER", "DEFAULT 0", "Goles o puntos locales."],
                    ["marcador_visitante", "INTEGER", "DEFAULT 0", "Goles o puntos visitantes."],
                    ["cuota_local", "NUMERIC(6,2)", "NULL", "Cuota decimal demo del local."],
                    ["cuota_empate", "NUMERIC(6,2)", "NULL", "Cuota decimal demo del empate."],
                    ["cuota_visitante", "NUMERIC(6,2)", "NULL", "Cuota decimal demo del visitante."],
                    ["es_demo", "BOOLEAN", "DEFAULT TRUE", "Indica datos de demostración."],
                ],
            ),
            H2("2.8 simulaciones"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador de la simulación."],
                    ["usuario_id", "INTEGER", "FK → usuarios.id, NOT NULL", "Usuario."],
                    ["partido_id", "INTEGER", "FK → partidos.id, NOT NULL", "Partido simulado."],
                    ["escenario", "VARCHAR(30)", "NOT NULL", "local | empate | visitante."],
                    ["cuota_decimal", "NUMERIC(6,2)", "NOT NULL", "Cuota aplicada."],
                    ["probabilidad_implícita", "NUMERIC(6,4)", "NOT NULL", "1 / cuota_decimal."],
                    ["stake_virtual", "NUMERIC(12,2)", "NOT NULL", "Monto virtual comprometido."],
                    ["retorno_total", "NUMERIC(12,2)", "NULL", "stake × cuota si acierta."],
                    ["ganancia_neta", "NUMERIC(12,2)", "NULL", "retorno − stake."],
                    ["resultado", "VARCHAR(20)", "NOT NULL", "acierto | fallo | pendiente."],
                    ["saldo_posterior", "NUMERIC(12,2)", "NOT NULL", "Saldo BG tras la simulación."],
                    ["creado_en", "TIMESTAMP", "DEFAULT NOW()", "Fecha de la simulación."],
                ],
            ),
            H2("2.9 misiones"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador de la misión."],
                    ["titulo", "VARCHAR(120)", "NOT NULL", "Nombre de la misión."],
                    ["descripcion", "TEXT", "NOT NULL", "Instrucción para el usuario."],
                    ["tipo", "VARCHAR(30)", "NOT NULL", "leccion | quiz | simulacion | racha | fantasia."],
                    ["xp_recompensa", "INTEGER", "DEFAULT 15", "XP otorgado al completarla."],
                    ["activa", "BOOLEAN", "DEFAULT TRUE", "Disponibilidad en el plan diario."],
                ],
            ),
            H2("2.10 usuario_misiones"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador del registro."],
                    ["usuario_id", "INTEGER", "FK → usuarios.id, NOT NULL", "Usuario."],
                    ["mision_id", "INTEGER", "FK → misiones.id, NOT NULL", "Misión."],
                    ["completada", "BOOLEAN", "DEFAULT FALSE", "Estado de cumplimiento."],
                    ["fecha_asignacion", "DATE", "NOT NULL", "Día de asignación."],
                    ["fecha_completado", "TIMESTAMP", "NULL", "Momento de finalización."],
                    ["UNIQUE", "(usuario_id, mision_id, fecha_asignacion)", "—", "Una vez por día y misión."],
                ],
            ),
            H2("2.11 logros"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador del logro."],
                    ["codigo", "VARCHAR(40)", "UNIQUE, NOT NULL", "Identificador estable (p. ej., RUTA_1_COMPLETA)."],
                    ["titulo", "VARCHAR(120)", "NOT NULL", "Nombre del logro."],
                    ["descripcion", "TEXT", "NOT NULL", "Qué reconoce el logro."],
                    ["condicion", "TEXT", "NOT NULL", "Regla de desbloqueo evaluable."],
                    ["xp_bonus", "INTEGER", "DEFAULT 0", "XP adicional al obtenerlo."],
                    ["icono", "VARCHAR(40)", "NULL", "Referencia visual."],
                ],
            ),
            H2("2.12 usuario_logros"),
            *TBL(
                ["Columna", "Tipo", "Restricciones", "Descripción"],
                [
                    ["id", "SERIAL / UUID", "PK", "Identificador del registro."],
                    ["usuario_id", "INTEGER", "FK → usuarios.id, NOT NULL", "Usuario."],
                    ["logro_id", "INTEGER", "FK → logros.id, NOT NULL", "Logro obtenido."],
                    ["fecha_otorgamiento", "TIMESTAMP", "DEFAULT NOW()", "Momento del desbloqueo."],
                    ["UNIQUE", "(usuario_id, logro_id)", "—", "Un logro una sola vez por usuario."],
                ],
            ),
        ]),
        ("3. Relaciones y claves foráneas", [
            *TBL(
                ["Relación", "Cardinalidad", "Descripción"],
                [
                    ["usuarios → progreso_lecciones", "1 : N", "Cada usuario registra el avance de muchas lecciones."],
                    ["lecciones → progreso_lecciones", "1 : N", "Una lección puede estar en progreso para muchos usuarios."],
                    ["cursos → lecciones", "1 : N", "Una ruta agrupa varias lecciones."],
                    ["lecciones → preguntas", "1 : N", "Cada lección tiene varias preguntas de quiz."],
                    ["preguntas → respuestas_usuario", "1 : N", "Una pregunta acumula respuestas de muchos usuarios."],
                    ["usuarios → respuestas_usuario", "1 : N", "Cada usuario responde muchas preguntas."],
                    ["partidos → simulaciones", "1 : N", "Un partido puede simularse muchas veces."],
                    ["usuarios → simulaciones", "1 : N", "Cada usuario tiene un historial de simulaciones."],
                    ["misiones → usuario_misiones", "1 : N", "Asignación de misiones por usuario y día."],
                    ["usuarios → usuario_misiones", "1 : N", "Seguimiento de misiones por usuario."],
                    ["logros → usuario_logros", "1 : N", "Un logro lo obtienen muchos usuarios."],
                    ["usuarios → usuario_logros", "1 : N", "Cada usuario desbloquea varios logros."],
                ],
            ),
        ]),
        ("4. Índices sugeridos", [
            *TBL(
                ["Índice", "Tabla(s)", "Propósito"],
                [
                    ["idx_usuarios_email", "usuarios", "Búsqueda rápida y unicidad del correo."],
                    ["idx_usuarios_xp", "usuarios (xp_total DESC)", "Construcción eficiente del ranking."],
                    ["idx_progreso_usuario", "progreso_lecciones (usuario_id)", "Consulta del avance por usuario."],
                    ["idx_respuestas_usuario_fecha", "respuestas_usuario (usuario_id, respondida_en)", "Reportes de actividad y métricas de aprendizaje."],
                    ["idx_simulaciones_usuario", "simulaciones (usuario_id, creado_en)", "Historial de simulaciones ordenado."],
                    ["idx_partidos_fecha_estado", "partidos (fecha_partido, estado)", "Listado de partidos por fecha y estado."],
                    ["idx_misiones_activas", "misiones (activa)", "Carga del plan diario."],
                ],
            ),
        ]),
        ("5. Código DBML de ejemplo", [
            P("El siguiente fragmento DBML (dbdiagram.io) describe las tablas principales y sus relaciones. "
              "Puede importarse para generar el diagrama entidad-relación completo."),
            *PRE("""
Table usuarios {
  id serial [pk]
  email varchar(255) [unique, not null]
  password_hash varchar(255) [not null]
  nombre_visible varchar(80) [not null]
  rol varchar(20) [default: 'usuario']
  fecha_nacimiento date [not null]
  xp_total integer [default: 0, not null]
  nivel integer [note: 'derivado de xp_total']
  racha_dias integer [default: 0]
  saldo_virtual numeric(12,2) [default: 1000.00]
  estado_cuenta varchar(20) [default: 'activa']
  creado_en timestamp [default: `now()`]
}

Table cursos {
  id serial [pk]
  titulo varchar(120) [not null]
  descripcion text
  nivel_ruta integer [not null]
  xp_completado integer [default: 0]
  activo boolean [default: true]
}

Table lecciones {
  id serial [pk]
  curso_id integer [ref: > cursos.id, not null]
  titulo varchar(150) [not null]
  contenido text [not null]
  ejemplo text
  orden integer [not null]
  xp_leccion integer [default: 10]
  prerrequisito_id integer [ref: > lecciones.id]
}

Table progreso_lecciones {
  id serial [pk]
  usuario_id integer [ref: > usuarios.id, not null]
  leccion_id integer [ref: > lecciones.id, not null]
  completada boolean [default: false]
  fecha_completado timestamp
}

Table preguntas {
  id serial [pk]
  leccion_id integer [ref: > lecciones.id, not null]
  enunciado text [not null]
  opcion_a text [not null]
  opcion_b text [not null]
  opcion_c text [not null]
  opcion_d text [not null]
  respuesta_correcta char(1) [not null]
  xp_pregunta integer [default: 5]
}

Table respuestas_usuario {
  id serial [pk]
  usuario_id integer [ref: > usuarios.id, not null]
  pregunta_id integer [ref: > preguntas.id, not null]
  respuesta_elegida char(1) [not null]
  es_correcta boolean [not null]
  respondida_en timestamp [default: `now()`]
}

Table partidos {
  id serial [pk]
  liga varchar(80) [not null]
  equipo_local varchar(80) [not null]
  equipo_visitante varchar(80) [not null]
  fecha_partido timestamp [not null]
  estado varchar(20) [not null]
  cuota_local numeric(6,2)
  cuota_empate numeric(6,2)
  cuota_visitante numeric(6,2)
  es_demo boolean [default: true]
}

Table simulaciones {
  id serial [pk]
  usuario_id integer [ref: > usuarios.id, not null]
  partido_id integer [ref: > partidos.id, not null]
  escenario varchar(30) [not null]
  cuota_decimal numeric(6,2) [not null]
  stake_virtual numeric(12,2) [not null]
  retorno_total numeric(12,2)
  resultado varchar(20) [not null]
  saldo_posterior numeric(12,2) [not null]
}

Table misiones {
  id serial [pk]
  titulo varchar(120) [not null]
  tipo varchar(30) [not null]
  xp_recompensa integer [default: 15]
  activa boolean [default: true]
}

Table usuario_misiones {
  id serial [pk]
  usuario_id integer [ref: > usuarios.id, not null]
  mision_id integer [ref: > misiones.id, not null]
  completada boolean [default: false]
  fecha_asignacion date [not null]
}

Table logros {
  id serial [pk]
  codigo varchar(40) [unique, not null]
  titulo varchar(120) [not null]
  condicion text [not null]
  xp_bonus integer [default: 0]
}

Table usuario_logros {
  id serial [pk]
  usuario_id integer [ref: > usuarios.id, not null]
  logro_id integer [ref: > logros.id, not null]
  fecha_otorgamiento timestamp [default: `now()`]
}
"""),
        ]),
        ("6. Consultas representativas", [
            H2("6.1 Ranking de usuarios por XP"),
            *PRE("""
SELECT nombre_visible, xp_total, nivel, racha_dias
FROM usuarios
WHERE estado_cuenta = 'activa'
ORDER BY xp_total DESC
LIMIT 20;
"""),
            H2("6.2 Progreso de un usuario en una ruta"),
            *PRE("""
SELECT l.titulo, p.completada, p.fecha_completado
FROM progreso_lecciones p
JOIN lecciones l ON l.id = p.leccion_id
JOIN cursos c ON c.id = l.curso_id
WHERE p.usuario_id = $1 AND c.id = $2
ORDER BY l.orden;
"""),
            H2("6.3 Historial de simulaciones con detalle del partido"),
            *PRE("""
SELECT s.creado_en, p.equipo_local, p.equipo_visitante, s.escenario,
       s.cuota_decimal, s.stake_virtual, s.resultado, s.saldo_posterior
FROM simulaciones s
JOIN partidos p ON p.id = s.partido_id
WHERE s.usuario_id = $1
ORDER BY s.creado_en DESC;
"""),
            H2("6.4 Logros pendientes de un usuario"),
            *PRE("""
SELECT g.titulo, g.condicion
FROM logros g
WHERE g.id NOT IN (
  SELECT logro_id FROM usuario_logros WHERE usuario_id = $1
)
ORDER BY g.id;
"""),
            H2("6.5 Distribución de usuarios por nivel"),
            *PRE("""
SELECT CASE
  WHEN xp_total >= 18000 THEN 10
  WHEN xp_total >= 13000 THEN 9
  WHEN xp_total >= 9000  THEN 8
  WHEN xp_total >= 6000  THEN 7
  WHEN xp_total >= 4000  THEN 6
  WHEN xp_total >= 2500  THEN 5
  WHEN xp_total >= 1500  THEN 4
  WHEN xp_total >= 800   THEN 3
  WHEN xp_total >= 300   THEN 2
  ELSE 1
END AS nivel, COUNT(*) AS usuarios
FROM usuarios
GROUP BY 1
ORDER BY 1;
"""),
        ]),
        ("7. Notas de migración desde el MVP académico", [
            P("El estado del MVP académico (clave la API REST del sistema) contiene un subconjunto del modelo: "
              "xp, nivel derivado, racha, saldo virtual, lecciones completadas, misiones completadas, "
              "historial de simulaciones y nombre visible. La migración a PostgreSQL implica:"),
            *NUM([
                "Crear las tablas del modelo con las restricciones descritas.",
                "Transformar los arreglos del estado local en filas de las tablas puente (progreso_lecciones, usuario_misiones, usuario_logros, simulaciones).",
                "Recalcular el nivel a partir de xp_total en cada carga, manteniéndolo como valor derivado.",
                "Validar que saldo_virtual no supere el rango permitido y que las cuotas registradas correspondan a partidos demo marcados con es_demo = TRUE.",
            ]),
            NOTE("El objetivo de la migración es preservar el comportamiento observable del MVP: mismos umbrales de nivel, mismas fuentes de XP y mismo saldo inicial de 1000 BG."),
        ]),
    ],
}

# ===========================================================================
# 06_Diseno_UI_UX
# ===========================================================================
doc_06 = {
    "title": "06. Diseño UI/UX",
    "subtitle": "Identidad visual, principios de experiencia, pantallas y componentes",
    "section": SECCION_02,
    "toc": [
        "1. Identidad visual",
        "2. Tipografía",
        "3. Principios de experiencia de usuario",
        "4. Estructura de navegación y layout",
        "5. Pantallas clave",
        "6. Sistema de componentes",
        "7. Accesibilidad",
        "8. Diseño responsivo",
    ],
    "chapters": [
        ("1. Identidad visual", [
            P("BetGO emplea una identidad visual oscura con fondos negro-verdosos, paneles de elevación "
              "sutil y acentos lima y menta. La combinación evoca un entorno deportivo y tecnológico, "
              "legible en sesiones prolongadas de estudio y coherente con la estética de las "
              "aplicaciones deportivas modernas."),
            *TBL(
                ["Rol", "Color", "Uso"],
                [
                    ["Fondo principal", "#0B120E", "Fondo global de la aplicación."],
                    ["Paneles primarios", "#121A15", "Tarjetas, barra lateral, superficies de contenido."],
                    ["Paneles elevados", "#18241D", "Modales, paneles flotantes, estados hover."],
                    ["Texto principal", "#EAF3EC", "Titulares y cuerpo de texto."],
                    ["Acento primario (lima)", "#C8F169", "Botones principales, barra de XP, elementos destacados."],
                    ["Acento de éxito (menta)", "#73E2B4", "Estados de éxito, indicador «en vivo», confirmaciones."],
                    ["Alertas", "#F2B84B / #E27B7B", "Advertencias, errores, saldo insuficiente."],
                ],
                caption="Tabla 1.1 — Paleta de color de la identidad BetGO.",
            ),
            P("El contraste entre el texto #EAF3EC y los fondos oscuros supera las recomendaciones WCAG AA "
              "para texto normal. Los acentos lima y menta se reservan para elementos interactivos y de "
              "estado, nunca para bloques extensos de texto."),
        ]),
        ("2. Tipografía", [
            *TBL(
                ["Uso", "Familia", "Peso", "Tamaño orientativo"],
                [
                    ["Titulares (H1–H2)", "Manrope", "700 / 600", "28 px / 20 px"],
                    ["Cuerpo de texto", "DM Sans", "400 / 500", "15–16 px"],
                    ["Etiquetas y chips", "DM Sans", "600", "12–13 px"],
                    ["Cifras (XP, saldo, cuotas)", "Manrope tabular", "700", "16–24 px"],
                ],
            ),
            P("La pareja Manrope (títulos) y DM Sans (cuerpo) combina una geometría contemporánea con "
              "excelente legibilidad en pantalla. Las cifras se componen con figuras tabulares para alinear "
              "columnas de XP, saldo y cuotas."),
        ]),
        ("3. Principios de experiencia de usuario", [
            *NUM([
                "Progresión visible: el usuario siempre sabe en qué punto del ciclo está (APRENDE → RESPONDE → SIMULA → ANALIZA → PROGRESA).",
                "Retroalimentación inmediata: cada acción relevante produce una respuesta visual (XP ganado, barra animada, mensaje de error o éxito).",
                "Motivación sin frustración: las misiones son alcanzables, las vidas del quiz evitan la presión excesiva y los errores incluyen explicación.",
                "Claridad de propósito educativo: las pantallas de simulación y Fantasy muestran de forma persistente la naturaleza demostrativa y la ausencia de dinero real.",
                "Consistencia: los mismos patrones de navegación, tarjetas y botones se reutilizan en todos los módulos.",
                "Autonomía: el usuario puede repetir lecciones, revisar su historial y consultar el chatbot sin depender de terceros.",
            ]),
        ]),
        ("4. Estructura de navegación y layout", [
            H2("4.1 Escritorio"),
            P("Barra lateral colapsable a la izquierda con los módulos: Inicio, Scores, Fantasy, "
              "Aprendizaje, Simulación, Ranking, Misiones, Logros, Perfil y Ajustes. En la parte inferior "
              "de la barra se ubica el acceso al Chatbot BetGo; los usuarios administradores ven además "
              "el Panel de Administración. La cabecera muestra los chips de estado: Nivel X, XP total, "
              "barra de progreso, racha diaria y saldo virtual BG."),
            H2("4.2 Móvil"),
            P("Navegación inferior compacta con las secciones prioritarias (Inicio, Aprendizaje, "
              "Simulación, Ranking, Perfil) y un menú secundario para el resto. Los chips de estado se "
              "condensan en una fila desplazable. Los formularios y tablas se reorganizan en una sola "
              "columna."),
            *BOX([
                " Escritorio:                          Móvil:",
                " ┌──────┬────────────────────┐        ┌────────────────────┐",
                " │ Logo │  Header: chips XP  │        │ Header compacto    │",
                " │ Menu │                    │        ├────────────────────┤",
                " │      │  Contenido         │        │                    │",
                " │ Nav  │  principal         │        │ Contenido          │",
                " │      │                    │        │ principal          │",
                " │ Chat │                    │        │                    │",
                " │ Admin│                    │        ├────────────────────┤",
                " └──────┴────────────────────┘        │ Inicio Apre Sim ...│",
                "                                     └────────────────────┘",
            ]),
            CAP("Figura 4.1 — Distribución del layout en escritorio y móvil."),
        ]),
        ("5. Pantallas clave", [
            H2("5.1 Login (panel dividido)"),
            P("La pantalla de acceso utiliza un diseño de panel dividido: el panel izquierdo presenta la "
              "identidad de la marca, el eslogan educativo y la advertencia de contenido 18+ sin dinero "
              "real; el panel derecho contiene el formulario de inicio de registro con validación en línea "
              "y el enlace a la recuperación de contraseña."),
            H2("5.2 Onboarding (2 pasos)"),
            P("Paso 1/2: campo de nombre visible y selección del punto de partida mediante dos tarjetas "
              "grandes —«Aprender desde el inicio» (recorrido guiado completo) y «Comprobar mis "
              "conocimientos» (diagnóstico inicial que puede desbloquear contenido)—. Paso 2/2: "
              "preferencias de estudio (intereses deportivos, horario sugerido) y confirmación. Al "
              "finalizar, el sistema otorga 1000 BG de saldo virtual inicial."),
            H2("5.3 Dashboard (Inicio)"),
            P("Resumen de actividad con chips de XP, nivel, barra de progreso al siguiente nivel, racha "
              "diaria y saldo virtual BG. Incluye tarjetas de partidos en vivo, acceso rápido a la "
              "siguiente lección, misiones del día y logros recientes. La jerarquía visual prioriza el "
              "siguiente paso del ciclo de aprendizaje."),
            H2("5.4 Scores (partidos en vivo)"),
            P("Listado de partidos demo con tarjetas que muestran equipos, marcador, minuto o estado, y un "
              "indicador menta «en vivo» para los encuentros en curso. Filtros por fecha, liga y estado."),
            H2("5.5 Fantasy"),
            P("Constructor de equipos con lista de jugadores, presupuesto de puntos virtuales, alineación "
              "visual del equipo y panel de análisis de rendimiento con puntos y sugerencias educativas. "
              "Sin dinero real ni premios monetarios."),
            H2("5.6 Aprendizaje (rutas → lecciones → quiz)"),
            P("Las cinco rutas se presentan como tarjetas de nivel con estado de desbloqueo. Al abrir una "
              "ruta, las lecciones se listan con su objetivo y estado. La lección muestra el contenido, "
              "el ejemplo y el botón de inicio del quiz. El quiz presenta una pregunta por bloque, "
              "alternativas grandes y retroalimentación inmediata con explicación."),
            H2("5.7 Simulación"),
            P("Selector de partido y escenario, campos de stake virtual, panel de cálculo (cuota decimal, "
              "probabilidad implícita, retorno total, ganancia neta) y confirmación con resultado. El "
              "historial se muestra como tabla o lista cronológica. Advertencia educativa permanente."),
            H2("5.8 Ranking, Misiones, Logros y Perfil"),
            P("Ranking: tabla de posiciones por XP total con resaltado de la fila del usuario. Misiones: "
              "tarjetas diarias con progreso y recompensa (+15 XP). Logros: cuadrícula de insignias con "
              "estado desbloqueado/bloqueado y condición. Perfil: estadísticas, nivel, racha, saldo, "
              "historial resumido y edición de datos."),
            H2("5.9 Ajustes, Chatbot y Administración"),
            P("Ajustes: preferencias de tema de acento, sonido, notificaciones y reinicio de progreso con "
              "confirmación doble. Chatbot: panel lateral con historial de conversación, sugerencias "
              "rápidas y campo de entrada. Administración: navegación propia con tablas de gestión y "
              "métricas generales, manteniendo la identidad visual de la plataforma."),
        ]),
        ("6. Sistema de componentes", [
            *TBL(
                ["Componente", "Descripción", "Estados"],
                [
                    ["Botón primario", "Fondo lima #C8F169, texto oscuro, esquinas redondeadas 10 px.", "normal, hover, pressed, disabled"],
                    ["Botón secundario", "Contorno menta, fondo transparente.", "normal, hover, pressed, disabled"],
                    ["Tarjeta", "Panel #121A15 con borde sutil y sombra interna.", "estática, interactiva, seleccionada"],
                    ["Barra de progreso", "Pista oscura con relleno lima; muestra XP hacia el siguiente nivel.", "0–100 % con transición animada"],
                    ["Chip de estado", "Cápsula compacta para Nivel, XP, racha y saldo BG.", "neutro, éxito, alerta"],
                    ["Tarjeta de partido", "Equipos, marcador, estado y cuota demo.", "próximo, en vivo (menta), finalizado"],
                    ["Campo de formulario", "Etiqueta flotante, validación en línea y mensaje de error.", "vacío, foco, válido, error"],
                    ["Modal", "Superficie elevada #18241D con fondo oscurecido.", "confirmación, alerta, formulario"],
                ],
            ),
        ]),
        ("7. Accesibilidad", [
            *BUL([
                "Contraste mínimo AA entre texto y fondo en todos los componentes.",
                "Navegación completa por teclado en formularios y menús; foco visible con contorno lima.",
                "Elementos interactivos con etiquetas accesibles (aria-label) cuando el texto visible no es suficiente.",
                "Indicadores de estado no dependientes solo del color (por ejemplo, el estado «en vivo» incluye texto).",
                "Estructura semántica HTML (header, nav, main, section) y jerarquía correcta de encabezados.",
                "Animaciones de progreso reducidas cuando el sistema operativo solicita movimiento reducido.",
            ]),
        ]),
        ("8. Diseño responsivo", [
            *TBL(
                ["Punto de quiebre", "Ancho", "Comportamiento"],
                [
                    ["Móvil pequeño", "320–480 px", "Una columna, navegación inferior, chips en fila desplazable."],
                    ["Móvil grande / tablet", "481–768 px", "Una columna, barra inferior, tarjetas en cuadrícula simple."],
                    ["Escritorio pequeño", "769–1024 px", "Barra lateral colapsable, contenido en dos columnas."],
                    ["Escritorio", "1025 px en adelante", "Barra lateral expandida, contenido con ancho máximo de lectura."],
                ],
            ),
            P("La aplicación se prueba en anchos de 320 px a 1920 px. Los tablones de datos densos "
              "(historial de simulaciones, ranking, panel admin) utilizan desplazamiento horizontal con "
              "encabezados fijos en móvil."),
        ]),
    ],
}

# ===========================================================================
# 07_Diagramas_UML
# ===========================================================================
doc_07 = {
    "title": "07. Diagramas UML",
    "subtitle": "Casos de uso, clases, secuencia, actividades, estados y componentes",
    "section": SECCION_02,
    "toc": [
        "1. Diagrama de casos de uso",
        "2. Diagrama de clases",
        "3. Diagramas de secuencia",
        "4. Diagrama de actividades",
        "5. Diagramas de estados",
        "6. Diagrama de componentes",
    ],
    "chapters": [
        ("1. Diagrama de casos de uso", [
            P("El diagrama de casos de uso identifica las funcionalidades visibles para cada actor. "
              "A continuación se presenta una representación estructurada por actor."),
            H2("1.1 Actor: Usuario (18+)"),
            *BOX([
                "        ┌─────────────────────────────────────────────────────────┐",
                "        │                    Sistema BetGO                       │",
                "        │                                                         │",
                "  ┌───┐ │  Registrarse          Completar lección                │",
                "  │ U │◄├─► Iniciar sesión       Responder quiz                  │",
                "  │ s │ │  Cerrar sesión         Consultar resultados            │",
                "  │ u │ │  Recuperar contraseña  Realizar simulación (saldo BG)   │",
                "  │ a │ │  Completar onboarding  Consultar historial             │",
                "  │ r │ │  Editar perfil         Armar equipo Fantasy            │",
                "  │ i │ │  Consultar XP/nivel    Consultar ranking               │",
                "  │ o │ │  Mantener racha        Completar misiones              │",
                "  └───┘ │  Consultar logros      Usar Chatbot BetGo              │",
                "        │  Configurar ajustes                                     │",
                "        └─────────────────────────────────────────────────────────┘",
            ]),
            H2("1.2 Actor: Administrador"),
            *BOX([
                "        ┌─────────────────────────────────────────────────────────┐",
                "        │                    Sistema BetGO                       │",
                "  ┌───┐ │  Gestionar usuarios                                    │",
                "  │ A │◄├─► Gestionar cursos y lecciones                         │",
                "  │ d │ │  Gestionar partidos                                    │",
                "  │ m │ │  Gestionar misiones y logros                           │",
                "  │ i │ │  Consultar reportes                                    │",
                "  │ n │ │  Configurar sistema                                    │",
                "  └───┘ │  (hereda casos de Usuario)                             │",
                "        └─────────────────────────────────────────────────────────┘",
            ]),
            H2("1.3 Actor: Sistema"),
            *BOX([
                "  Sistema: Calcular XP y nivel · Resolver simulación · Verificar racha",
                "           Evaluar quiz · Desbloquear contenido · Persistir estado",
                "           Notificar logros · Validar saldo · Servir contenido",
            ]),
            *TBL(
                ["Caso de uso", "Actor(es) primario(s)", "Descripción resumida"],
                [
                    ["Registrarse", "Usuario", "Crea la cuenta confirmando la mayoría de edad."],
                    ["Completar lección", "Usuario", "Lee el contenido y marca la lección como completada."],
                    ["Responder quiz", "Usuario", "Responde alternativas y recibe XP y retroalimentación."],
                    ["Realizar simulación", "Usuario", "Elige partido, escenario y stake virtual; consulta el resultado."],
                    ["Usar Chatbot BetGo", "Usuario", "Consulta dudas y recibe asistencia contextual."],
                    ["Gestionar contenido", "Administrador", "Crea y mantiene cursos, lecciones y preguntas."],
                    ["Calcular XP y nivel", "Sistema", "Deriva el Nivel 1–10 del XP total."],
                    ["Persistir estado", "Sistema", "Guarda el progreso (localStorage o BD)."],
                ],
            ),
        ]),
        ("2. Diagrama de clases", [
            P("Las clases principales del dominio se describen con sus atributos y relaciones."),
            *BOX([
                "┌──────────────────────┐       ┌──────────────────────┐",
                "│       Usuario        │       │        Curso         │",
                "├──────────────────────┤       ├──────────────────────┤",
                "│ id                   │       │ id                   │",
                "│ email                │       │ titulo               │",
                "│ passwordHash         │       │ descripcion          │",
                "│ nombreVisible        │       │ nivelRuta            │",
                "│ rol                  │       │ xpCompletado         │",
                "│ fechaNacimiento      │       │ activo               │",
                "│ xpTotal              │       └──────────┬───────────┘",
                "│ nivel (derivado)     │                  │ 1",
                "│ rachaDias            │                  │",
                "│ saldoVirtual         │                  │ N",
                "│ puntoPartida         │       ┌──────────▼───────────┐",
                "│ estadoCuenta         │       │       Leccion        │",
                "└──────────┬───────────┘       ├──────────────────────┤",
                "           │ 1                 │ id, titulo, objetivo │",
                "           │                   │ contenido, ejemplo   │",
                "           │ N                 │ fuente, orden        │",
                "  ┌────────▼───────────┐       │ xpLeccion            │",
                "  │     Simulacion     │       └──────────┬───────────┘",
                "  ├────────────────────┤                  │ 1",
                "  │ id, escenario      │                  │ N",
                "  │ cuotaDecimal       │       ┌──────────▼───────────┐",
                "  │ probabilidadImpl   │       │       Pregunta       │",
                "  │ stakeVirtual       │       ├──────────────────────┤",
                "  │ retornoTotal       │       │ id, enunciado        │",
                "  │ resultado          │       │ opcionA…opcionD      │",
                "  │ saldoPosterior     │       │ respuestaCorrecta    │",
                "  └────────────────────┘       │ explicacion, xpPreg  │",
                "                               └──────────┬───────────┘",
                "  ┌────────────────────┐                  │ N",
                "  │       Mision       │       ┌──────────▼───────────┐",
                "  ├────────────────────┤       │  RespuestaUsuario    │",
                "  │ id, titulo, tipo   │       ├──────────────────────┤",
                "  │ descripcion        │       │ respuestaElegida     │",
                "  │ xpRecompensa       │       │ esCorrecta           │",
                "  │ activa             │       │ respondidaEn         │",
                "  └────────────────────┘       └──────────────────────┘",
                "  ┌────────────────────┐       ┌──────────────────────┐",
                "  │       Logro        │       │       Partido        │",
                "  ├────────────────────┤       ├──────────────────────┤",
                "  │ id, codigo         │       │ id, liga             │",
                "  │ titulo, condicion  │       │ equipoLocal          │",
                "  │ xpBonus            │       │ equipoVisitante      │",
                "  └────────────────────┘       │ fecha, estado        │",
                "  ┌────────────────────┐       │ cuotaLocal/…         │",
                "  │     ChatSession    │       └──────────────────────┘",
                "  ├────────────────────┤",
                "  │ id, usuarioId      │",
                "  │ mensajes[]         │",
                "  │ iniciadaEn         │",
                "  └────────────────────┘",
            ]),
            CAP("Figura 2.1 — Diagrama de clases del dominio BetGO."),
            *TBL(
                ["Clase", "Atributos clave", "Relaciones"],
                [
                    ["Usuario", "id, email, nombreVisible, rol, xpTotal, nivel, rachaDias, saldoVirtual", "1 — N Simulacion; N — M Curso via Progreso; N — M Mision; N — M Logro"],
                    ["Curso", "id, titulo, nivelRuta, xpCompletado", "1 — N Leccion"],
                    ["Leccion", "id, titulo, contenido, ejemplo, orden, xpLeccion", "N — 1 Curso; 1 — N Pregunta; auto-relación prerrequisito"],
                    ["Pregunta", "enunciado, opcionA…D, respuestaCorrecta, xpPregunta", "N — 1 Leccion; 1 — N RespuestaUsuario"],
                    ["RespuestaUsuario", "respuestaElegida, esCorrecta, respondidaEn", "N — 1 Usuario; N — 1 Pregunta"],
                    ["Partido", "liga, equipos, fecha, estado, cuotas demo", "1 — N Simulacion"],
                    ["Simulacion", "escenario, cuotaDecimal, stakeVirtual, resultado, saldoPosterior", "N — 1 Usuario; N — 1 Partido"],
                    ["Mision", "titulo, tipo, xpRecompensa, activa", "N — M Usuario via UsuarioMision"],
                    ["Logro", "codigo, titulo, condicion, xpBonus", "N — M Usuario via UsuarioLogro"],
                    ["ChatSession", "id, usuarioId, mensajes[], iniciadaEn", "N — 1 Usuario"],
                ],
            ),
        ]),
        ("3. Diagramas de secuencia", [
            H2("3.1 Secuencia: inicio de sesión"),
            *BOX([
                "Usuario        LoginUI        AuthAPI        Persistencia",
                "  │               │              │               │",
                "  │─ ingresar ───►│              │               │",
                "  │  credenciales │─ validar ───►│               │",
                "  │               │              │─ consultar ──►│",
                "  │               │              │◄─ usuario ────│",
                "  │               │◄─ sesión ────│               │",
                "  │◄─ Dashboard ──│  (XP, nivel, racha, saldo)   │",
            ]),
            H2("3.2 Secuencia: completar lección y quiz"),
            *BOX([
                "Usuario     LearnUI      Evaluador     Gamificacion    Persistencia",
                "  │            │             │               │               │",
                "  │─ abrir ───►│             │               │               │",
                "  │  lección   │─ contenido ►│               │               │",
                "  │◄─ texto ───│             │               │               │",
                "  │─ respuestas►│─ calificar ►│               │               │",
                "  │            │◄─ resultado │               │               │",
                "  │            │─ otorgar XP────────────────►│               │",
                "  │            │             │    +10 lección│               │",
                "  │            │             │    +5 correcta│               │",
                "  │            │             │               │─ guardar ────►│",
                "  │◄─ feedback + barra XP ───│               │◄─ ok ─────────│",
            ]),
            H2("3.3 Secuencia: simulación con saldo virtual"),
            *BOX([
                "Usuario     SimUI       MotorSim      Persistencia",
                "  │            │             │               │",
                "  │─ partido ─►│             │               │",
                "  │─ escenario►│             │               │",
                "  │─ stake ───►│─ calcular ─►│               │",
                "  │            │◄─ resumen ──│ (cuota, P impl, retorno)",
                "  │◄─ confirmar│             │               │",
                "  │─ confirmar►│─ resolver ─►│               │",
                "  │            │             │─ registrar ──►│",
                "  │◄─ resultado + saldo ─────│               │",
            ]),
        ]),
        ("4. Diagrama de actividades", [
            P("El diagrama de actividades describe el flujo completo del ciclo de aprendizaje."),
            *BOX([
                "        [Inicio: usuario autenticado]",
                "                   │",
                "                   ▼",
                "        ┌─────────────────────┐",
                "        │  APRENDE: leer      │",
                "        │  lección de la ruta │",
                "        └──────────┬──────────┘",
                "                   ▼",
                "        ┌─────────────────────┐",
                "        │  RESPONDE: quiz     │◄──── ¿todas respondidas?",
                "        └──────────┬──────────┘            │ no → pedir",
                "                   ▼ sí                    │",
                "        ¿respuestas correctas?             │",
                "           │ sí            │ no            │",
                "           ▼               ▼               │",
                "     +5 XP por resp.   mostrar explicación │",
                "     +10 XP lección    y permitir repetir  │",
                "           │               │               │",
                "           └───────┬───────┘               │",
                "                   ▼                       │",
                "        ┌─────────────────────┐            │",
                "        │  SIMULA: escenario  │            │",
                "        │  con saldo virtual  │            │",
                "        └──────────┬──────────┘            │",
                "                   ▼                       │",
                "        ┌─────────────────────┐            │",
                "        │  ANALIZA: revisar   │            │",
                "        │  resultado y límites│            │",
                "        └──────────┬──────────┘            │",
                "                   ▼                       │",
                "        ┌─────────────────────┐            │",
                "        │  PROGRESA: XP,      │            │",
                "        │  nivel, racha,      │            │",
                "        │  misiones, logros   │            │",
                "        └──────────┬──────────┘            │",
                "                   ▼                       │",
                "        [Fin: siguiente lección o ruta]    │",
            ]),
            CAP("Figura 4.1 — Ciclo de aprendizaje APRENDE → RESPONDE → SIMULA → ANALIZA → PROGRESA."),
        ]),
        ("5. Diagramas de estados", [
            H2("5.1 Ciclo de vida de una misión diaria"),
            *BOX([
                "   ┌──────────┐  asignar   ┌───────────┐  cumplir   ┌────────────┐",
                "   │  Dispo-  │───────────►│  Activa   │───────────►│ Completada │",
                "   │  nible   │            └─────┬─────┘            └─────┬──────┘",
                "   └──────────┘                  │                        │",
                "       ▲                         │ 24 h sin completar     │ otorga XP",
                "       └─────────────────────────┘                        ▼",
                "   (replanificada)                                   ┌──────────┐",
                "                                                    │  Cerrada │",
                "                                                    └──────────┘",
            ]),
            H2("5.2 Ciclo de vida de una sesión de quiz"),
            *BOX([
                "  ┌────────┐  iniciar   ┌────────────┐  responder  ┌───────────┐",
                "  │  No    │───────────►│  En curso  │────────────►│ Califican-│",
                "  │iniciada│            └─────┬──────┘             │   do      │",
                "  └────────┘                  │                    └─────┬─────┘",
                "                              │ abandonar                │",
                "                              ▼                          ▼",
                "                        ┌───────────┐             ┌────────────┐",
                "                        │ Abandonada│             │ Completada │",
                "                        └───────────┘             └──────┬─────┘",
                "                                                         │",
                "                              ¿todas correctas?          │",
                "                                 │ sí        │ no        │",
                "                                 ▼           ▼           │",
                "                          ┌───────────┐ ┌──────────┐     │",
                "                          │ Aprobada  │ │ Requiere │     │",
                "                          │ (+XP)     │ │ repaso   │     │",
                "                          └───────────┘ └──────────┘     │",
            ]),
            H2("5.3 Ciclo de vida de la cuenta de usuario"),
            *BOX([
                "  ┌─────────┐  registro  ┌────────────┐  onboarding  ┌──────────┐",
                "  │  No     │───────────►│ Registrada │─────────────►│  Activa  │",
                "  │registrada│            └────────────┘              └────┬─────┘",
                "  └─────────┘                                             │",
                "                              suspendida / eliminada       │",
                "                              ◄────────────────────────────┤",
                "                              ┌────────────┐               │",
                "                              │ Suspendida │───────────────┘",
                "                              └────────────┘  reactivar",
            ]),
        ]),
        ("6. Diagrama de componentes", [
            P("El diagrama de componentes complementa la vista del documento 04 e incluye los contratos "
              "de comunicación entre piezas."),
            *BOX([
                "  [AppShell]──────[Router]─────────────────────────────",
                "       │                │",
                "       │                ├──── [AuthModule] ──► [AuthAPI]",
                "       │                ├──── [LearnModule] ──► [ContentAPI]",
                "       │                ├──── [SimModule] ───► [SimEngine]",
                "       │                ├──── [GameModule] ──► [XpEngine]",
                "       │                ├──── [FantasyModule] ► [PointsEngine]",
                "       │                ├──── [ScoresModule] ─► [SportsAdapter]",
                "       │                ├──── [Chatbot] ─────► [AssistantService]",
                "       │                └──── [AdminModule] ──► [AdminAPI]",
                "       │",
                "       └──► [API REST] ──► [SQLite db/betgo.sqlite]",
                "                                         └──► [PostgreSQL] (producción)",
            ]),
            CAP("Figura 6.1 — Componentes y contratos de comunicación."),
            P("Cada módulo expone una interfaz estrecha (por ejemplo, LearnModule ofrece "
              "getLeccion(), submitQuiz() y getProgreso()) y consume el motor de XP a través de un "
              "único punto de entrada, lo que simplifica las pruebas unitarias y la sustitución de "
              "implementaciones."),
        ]),
    ],
}

DOCS = [doc_04, doc_05, doc_06, doc_07]
