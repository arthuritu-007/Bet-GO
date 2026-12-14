# -*- coding: utf-8 -*-
"""Contenido del PDF 18: Propuesta de implementación del módulo de IA de BetGO."""
from doc_engine import P, H1, H2, H3, BUL, NUM, PRE, CAP, NOTE, TBL, BOX

# ---------------------------------------------------------------------------
# Capítulo 1 — Objetivo
# ---------------------------------------------------------------------------
C1 = [
    H1("1. Objetivo del módulo de inteligencia artificial"),
    P(
        "El objetivo de este módulo es incorporar capacidades de inteligencia artificial y "
        "machine learning a la plataforma BetGO, ya construida y operativa, sin reconstruir "
        "el sistema ni alterar sus funcionalidades existentes. BetGO es una plataforma "
        "educativa de probabilidad, estadística y análisis deportivo para mayores de 18 años, "
        "sin dinero real: el módulo de IA debe reforzar esa vocación educativa."
    ),
    P("El módulo persigue tres finalidades concretas:"),
    NUM([
        "<b>Estimación probabilística educativa de escenarios deportivos.</b> Un modelo de "
        "machine learning analiza escenarios del simulador, estima probabilidades de resultado "
        "y las compara con la probabilidad implícita de las cuotas, explicando qué variables "
        "influyeron en la estimación.",
        "<b>Asistente educativo inteligente.</b> Un asistente conectado al contenido real de "
        "las lecciones y la documentación de BetGO que explica conceptos, resuelve dudas, "
        "interpreta resultados de simulaciones y genera retroalimentación formativa.",
        "<b>Aprendizaje personalizado.</b> Un sistema que analiza el progreso real de cada "
        "usuario en la base de datos (lecciones, cuestionarios, errores, simulaciones) para "
        "detectar temas débiles, explicar sus recomendaciones y sugerir contenidos de refuerzo "
        "integrados con el sistema de misiones y XP existente.",
    ]),
    NOTE(
        "Alcance explícito: la IA de BetGO es una herramienta educativa y experimental. No "
        "garantiza resultados deportivos, no constituye asesoramiento financiero ni sustituye "
        "el criterio del usuario. Toda estimación se presenta con sus incertidumbres."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 2 — Justificación
# ---------------------------------------------------------------------------
C2 = [
    H1("2. Justificación"),
    P(
        "BetGO enseña a interpretar números: cuotas, probabilidades implícitas, valor esperado "
        "y estadística deportiva. El aprendizaje de estos conceptos se potencia cuando el "
        "estudiante puede contrastar su propio análisis con el de un modelo formal, ver cómo "
        "se transforman los datos en probabilidades y entender qué factores pesan en una "
        "estimación."
    ),
    H2("2.1 Valor educativo del modelo"),
    BUL([
        "El modelo hace visible el razonamiento estadístico que BetGO enseña en teoría: "
        "variables, pesos, incertidumbre y comparación de hipótesis.",
        "La comparación entre la probabilidad del modelo y la probabilidad implícita de la "
        "cuota es la aplicación directa de los conceptos de margen y valor esperado que ya "
        "contemplan las rutas de aprendizaje.",
        "La explicación de variables influyentes enseña a construir análisis deportivos con "
        "datos, objetivo declarado de la ruta de Análisis.",
    ]),
    H2("2.2 Valor del asistente"),
    BUL([
        "Resuelve dudas con el contenido real de las lecciones, reduciendo el abandono en "
        "conceptos densos (probabilidad implícita, valor esperado).",
        "Explica errores de ejercicios con retroalimentación específica por pregunta fallada.",
        "Opera sobre la documentación del proyecto como base de conocimiento verificable.",
    ]),
    H2("2.3 Valor del aprendizaje personalizado"),
    BUL([
        "Cada usuario tiene un historial real en la base de datos: respuestas, lecciones y "
        "simulaciones. Esa información permite adaptar la ruta sin duplicar la gamificación.",
        "Las recomendaciones explicadas («te sugerimos X porque fallaste Y») enseñan "
        "metacognición: aprender a aprender.",
    ]),
]

# ---------------------------------------------------------------------------
# Capítulo 3 — Auditoría de integración
# ---------------------------------------------------------------------------
C3 = [
    H1("3. Auditoría previa de integración"),
    P(
        "Antes de desarrollar se revisó la arquitectura actual de BetGO. La conclusión general "
        "es que el sistema está preparado para recibir el módulo: la lógica de negocio vive en "
        "el backend Express, la persistencia en SQLite y el frontend consume una API REST "
        "estable. El módulo de IA se integra como un servicio externo de capacidades, "
        "invocado por el backend existente, sin tocar las reglas actuales."
    ),
    H2("3.1 Componentes actuales identificados"),
    TBL(
        ["Componente", "Implementación actual", "Punto de enganche para la IA"],
        [
            ["Frontend", "React 18 + Vite (src/pages, src/components, src/api/client.js)",
             "Nuevos consumos de /api/ai/* en las pantallas Simulación, Aprendizaje, Perfil y Chatbot"],
            ["Backend", "Node + Express (server/index.js) con rutas por dominio",
             "Nueva ruta server/routes/ai.js como pasarela autenticada hacia el servicio de IA"],
            ["Base de datos", "SQLite (db/betgo.sqlite), 17 tablas",
             "Lectura de respuestas_usuario, progreso_lecciones, simulaciones y chatbot_sesiones"],
            ["Autenticación", "Tokens HMAC + scrypt, roles admin/editor/usuario (server/auth.js)",
             "Reutilización idéntica: los endpoints de IA exigen authRequired y respetan roles"],
            ["Motor de XP", "server/xp.js (niveles 1–10, misiones, logros, racha)",
             "Solo lectura: las recomendaciones sugieren acciones; no otorgan ni modifican XP"],
            ["Simulador", "POST /api/simulations (instantánea / seguimiento), saldo virtual BG",
             "Análisis complementario POST /api/ai/analyze-scenario sin alterar la liquidación"],
            ["Chatbot", "POST /api/chat con motor de reglas local persistido",
             "Se amplía con proveedor LLM + recuperación de contenido; el motor de reglas queda como respaldo"],
            ["Datos deportivos", "Sync ESPN + OpenLigaDB (server/sports/), ~1.000 partidos cacheados",
             "Fuente de features reales (resultados, marcadores) para los datasets y el análisis"],
        ],
        caption="Tabla 3.1 — Revisión de la arquitectura actual y puntos de integración.",
    ),
    H2("3.2 Reglas de integración asumidas"),
    BUL([
        "No se modifica ni reemplaza ninguna funcionalidad existente.",
        "Se reutilizan servicios, endpoints, modelos y estructuras de datos actuales siempre "
        "que sea posible.",
        "La autenticación, la autorización por roles, la persistencia y las reglas de XP "
        "permanecen en el backend Express.",
        "El simulador conserva su lógica de liquidación; la IA añade análisis, no decide.",
        "Los datos de progreso de usuarios se leen de la base de datos real, respetando "
        "permisos y privacidad; no se sustituyen por registros sintéticos.",
    ]),
    NOTE(
        "Diagnóstico de integración: el módulo se implementa como un servicio de IA en Python "
        "(FastAPI + scikit-learn) conectado al backend Express mediante una pasarela "
        "/api/ai/*. No se agrega un segundo backend de aplicación: la autenticación, los datos "
        "y el dominio siguen en el backend existente."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 4 — Arquitectura de integración
# ---------------------------------------------------------------------------
C4 = [
    H1("4. Arquitectura de integración"),
    H2("4.1 Vista general"),
    PRE(
        "  Frontend (React)                                                 \n"
        "      │  fetch /api/ai/*  (mismo cliente HTTP y token existentes)  \n"
        "      ▼                                                             \n"
        "  Backend Express (:3001)                                          \n"
        "      │  server/routes/ai.js — auth, roles, validación, errores     \n"
        "      │                                                            \n"
        "      ├────────────► SQLite (lectura de progreso, respuestas,      \n"
        "      │                partidos y simulaciones reales)             \n"
        "      │                                                            \n"
        "      ▼  HTTP interno (AI_SERVICE_URL)                             \n"
        "  Servicio de IA (FastAPI :8001, Python)                           \n"
        "      ├── ml/          pipeline, modelos exportados (.joblib)      \n"
        "      ├── assistant/   recuperación de contenido + proveedor LLM   \n"
        "      └── recommender/ análisis de progreso y recomendaciones      \n"
    ),
    CAP("Figura 4.1 — Arquitectura propuesta de integración del módulo de IA."),
    H2("4.2 Decisiones de diseño"),
    TBL(
        ["Decisión", "Alternativas evaluadas", "Elección y motivo"],
        [
            ["Ubicación del ML",
             "Modelos en JavaScript; modelos embebidos en Express; servicio Python",
             "Servicio Python (FastAPI + scikit-learn): ecosistema maduro de ML, pipelines "
             "reproducibles y exportación estándar de modelos. Express actúa de pasarela."],
            ["Segunda API de aplicación", "Sí / No",
             "No. El servicio de IA solo expone capacidades de ML/LLM; el dominio, la "
             "autenticación y la persistencia siguen en Express."],
            ["Carga del modelo", "Entrenar por solicitud; cargar al arrancar",
             "Carga en caliente al arrancar el servicio (joblib + metadatos JSON); nunca se "
             "entrena por solicitud."],
            ["Asistente LLM", "Solo reglas; solo LLM; híbrido con respaldo",
             "Híbrido: LLM con recuperación de contenido real y, si no hay proveedor "
             "configurado, el motor de reglas actual se mantiene como respaldo declarado."],
            ["Protección de credenciales", "En el frontend; en el backend",
             "Variables de entorno exclusivamente en el servidor (ai-service/.env); el "
             "frontend nunca ve claves."],
        ],
        caption="Tabla 4.1 — Decisiones de arquitectura del módulo.",
    ),
    H2("4.3 Estructura de carpetas propuesta"),
    PRE(
        "Bet-GO/                                                     \n"
        "├── ai/                        # servicio de IA (Python)     \n"
        "│   ├── app.py                 # FastAPI: endpoints internos  \n"
        "│   ├── config.py              # variables de entorno         \n"
        "│   ├── ml/                                                   \n"
        "│   │   ├── dataset.py         # generación y validación CSV  \n"
        "│   │   ├── prepare.py         # limpieza y codificación      \n"
        "│   │   ├── train.py           # entrenamiento y evaluación   \n"
        "│   │   ├── predict.py         # inferencia + explicabilidad  \n"
        "│   │   └── models/            # modelo.joblib + metadatos    \n"
        "│   ├── assistant/                                            \n"
        "│   │   ├── retriever.py       # contenido real de lecciones  \n"
        "│   │   ├── llm.py             # cliente proveedor (env)      \n"
        "│   │   └── prompts.py         # plantillas y guardrails      \n"
        "│   ├── recommender/                                          \n"
        "│   │   └── engine.py          # análisis de progreso real    \n"
        "│   ├── data/                 # CSV + diccionarios + README   \n"
        "│   └── tests/                # pytest                        \n"
        "├── server/routes/ai.js        # pasarela Express autenticada  \n"
        "└── BETGO_DOCUMENTACION/06_Modulo_IA/                         \n"
    ),
    CAP("Figura 4.2 — Organización propuesta del módulo dentro del repositorio actual."),
]

# ---------------------------------------------------------------------------
# Capítulo 5 — Metodología de los datasets
# ---------------------------------------------------------------------------
C5 = [
    H1("5. Metodología de los datasets"),
    P(
        "El pipeline de preparación de datos propuesto reutiliza la metodología desarrollada "
        "en el proyecto académico de IA (notebook «Proyecto_Final_IA_Etapa1_Etapa2»), que "
        "documenta un flujo completo de análisis exploratorio y preparación de datos con "
        "Python, pandas y scikit-learn."
    ),
    NOTE(
        "Aclaración de alcance: el dataset del proyecto académico es clínico (3.012 registros "
        "sintéticos de COVID-19 con variable objetivo «hospitalización»). Ese dataset NO se "
        "utiliza, ni en todo ni en parte, para BetGO ni para predicciones deportivas. Solo se "
        "reutiliza su metodología de preparación y procesamiento de datos."
    ),
    H2("5.1 Metodología reutilizada del notebook"),
    TBL(
        ["Etapa del notebook", "Procedimiento documentado", "Aplicación en BetGO"],
        [
            ["EDA (Etapa 1)", "Tipos de variables, estadísticas descriptivas, faltantes, "
             "duplicados, atípicos (Tukey/IQR), distribuciones, correlaciones con la objetivo",
             "Mismo análisis sobre los datasets deportivos y de cuotas generados"],
            ["Selección de variables", "Identificación de predictores relevantes y exclusión "
             "de identificadores (id_registro fuera del modelo)",
             "Exclusión de identificadores de partido/equipo; features solo pre-partido"],
            ["Duplicados", "Detección y eliminación de registros repetidos",
             "Deduplicación por id de partido y por clave fecha+equipos"],
            ["Faltantes", "Imputación de numéricas con mediana y categóricas con moda",
             "Misma regla: mediana para numéricas, moda para categorías"],
            ["Valores inconsistentes", "Reglas de validación por variable y corrección con "
             "la mediana de los valores válidos",
             "Reglas deportivas (ver §8): goles, posesión, cuotas, días de descanso"],
            ["Codificación", "Mapa binario 0/1, codificación ordinal para categorías con "
             "orden, one-hot (get_dummies) para nominales",
             "Binaria (es_local), ordinal (racha de forma), one-hot (liga)"],
            ["Normalización", "Comparación MinMaxScaler vs StandardScaler; se adopta "
             "StandardScaler para las variables continuas",
             "StandardScaler para variables continuas del modelo deportivo"],
            ["Separación X/y", "Definición de la variable objetivo y conjunto de predictores",
             "y = resultado del partido (local/empate/visitante); X = features pre-partido"],
            ["Exportación verificada", "Escritura de CSV preparado y relectura de control",
             "Mismo proceso con comprobación de dimensiones y ausencia de faltantes"],
        ],
        caption="Tabla 5.1 — Correspondencia entre la metodología del notebook y el pipeline de BetGO.",
    ),
    H2("5.2 Flujo de trabajo del pipeline de BetGO"),
    NUM([
        "Generación de datasets CSV identificados como sintéticos cuando procede.",
        "Análisis exploratorio (EDA) con las mismas secciones del notebook.",
        "Limpieza: faltantes, duplicados y valores inconsistentes por reglas.",
        "Codificación de variables categóricas (binaria, ordinal, one-hot).",
        "Normalización con StandardScaler sobre las variables continuas.",
        "Separación de conjuntos de entrenamiento y prueba (estratificada).",
        "Entrenamiento de modelos candidatos y comparación con métricas.",
        "Selección del modelo y exportación con metadatos.",
        "Sistema de predicción con explicabilidad y control de datos insuficientes.",
    ]),
]

# ---------------------------------------------------------------------------
# Capítulo 6 — Datasets y diccionario de datos
# ---------------------------------------------------------------------------
C6 = [
    H1("6. Datasets y diccionario de datos"),
    P(
        "Se definen cuatro datasets. Tres son archivos CSV de entrenamiento y análisis; el "
        "cuarto no es un archivo: el dataset de aprendizaje se construye en tiempo real desde "
        "la base de datos real de BetGO, con permisos y privacidad respetados."
    ),
    H2("6.1 dataset_partidos.csv — escenarios deportivos"),
    P(
        "Registros de partidos con sus características previas al inicio y el resultado "
        "observado. Los registros generados por simulación se etiquetan como "
        "«fuente = sintetico»; los que provengan del caché real de ESPN se etiquetan "
        "«fuente = espn_cache». Nunca se presentan datos sintéticos como estadística "
        "histórica real."
    ),
    TBL(
        ["Variable", "Tipo", "Descripción", "Dominio / valores"],
        [
            ["id_partido", "texto", "Identificador técnico (no entra al modelo)", "único"],
            ["fecha", "fecha", "Fecha del partido (soporta split temporal)", "ISO 8601"],
            ["liga", "categórica nominal", "Competición (one-hot en el modelo)",
             "LaLiga, Premier League, Serie A, Bundesliga, NFL, NBA, NHL"],
            ["es_local_bin", "binaria", "1 si el equipo analizado juega como local", "0 / 1"],
            ["forma_puntos_5", "numérica", "Puntos promedio obtenidos en los últimos 5 partidos", "0 – 12"],
            ["prom_goles_favor", "numérica", "Promedio de goles a favor por partido", "0 – 15"],
            ["prom_goles_contra", "numérica", "Promedio de goles en contra por partido", "0 – 15"],
            ["prom_tiros_puerta", "numérica", "Promedio de tiros a puerta por partido", "0 – 40"],
            ["prom_posesion_pct", "numérica", "Promedio de posesión (%)", "0 – 100"],
            ["dias_descanso", "numérica", "Días desde el partido anterior del equipo", "0 – 30"],
            ["racha_sin_ganar", "ordinal", "Partidos consecutivos sin ganar (codificación ordinal)", "0 – 20"],
            ["rating_elo", "numérica", "Rating de fuerza relativa del equipo", "800 – 2200"],
            ["resultado", "objetivo (3 clases)", "Resultado observado del partido",
             "local / empate / visitante"],
            ["fuente", "etiqueta de procedencia", "Origen del registro (transparencia)",
             "sintetico / espn_cache"],
        ],
        caption="Tabla 6.1 — Diccionario de datos de dataset_partidos.csv.",
    ),
    H2("6.2 dataset_cuotas.csv — mercado y probabilidades"),
    TBL(
        ["Variable", "Tipo", "Descripción", "Dominio / valores"],
        [
            ["id_partido", "texto", "Enlace con el dataset de partidos", "único"],
            ["cuota_local / cuota_empate / cuota_visitante", "numérica", "Cuotas decimales publicadas", "≥ 1,01"],
            ["prob_implicita_*", "numérica", "Probabilidad implícita = 1 / cuota", "0 – 1"],
            ["margen_mercado_pct", "numérica", "Exceso sobre el 100% de la suma de implícitas", "0 – 30"],
            ["prob_modelo_*", "numérica", "Probabilidad estimada por el modelo seleccionado", "0 – 1"],
            ["valor_esperado_bg", "numérica", "EV educativo con stake de referencia", "numérica"],
        ],
        caption="Tabla 6.2 — Diccionario de datos de dataset_cuotas.csv.",
    ),
    H2("6.3 dataset_ejercicios.csv — ejercicios y errores"),
    TBL(
        ["Variable", "Tipo", "Descripción", "Dominio / valores"],
        [
            ["id_pregunta", "entero", "Enlace con la tabla preguntas de la base de datos", "entero"],
            ["id_leccion / id_curso", "entero", "Contexto educativo de la pregunta", "entero"],
            ["tema", "categórica", "Tema (probabilidad, cuotas, estadística…)", "enum"],
            ["dificultad", "ordinal", "Facil / media / difícil (según estadísticas de acierto)", "1 – 3"],
            ["tasa_acierto", "numérica", "Proporción de aciertos históricos en la plataforma", "0 – 1"],
        ],
        caption="Tabla 6.3 — Diccionario de datos de dataset_ejercicios.csv (derivado de datos reales agregados).",
    ),
    H2("6.4 Dataset de aprendizaje (consulta en vivo)"),
    P(
        "Para las recomendaciones individuales no se utilizan archivos sintéticos. El conjunto "
        "de datos de aprendizaje se consulta en tiempo real sobre la base de datos real de "
        "BetGO (respuestas_usuario, progreso_lecciones, simulaciones), siempre con el usuario "
        "autenticado y solo sobre su propia información:"
    ),
    BUL([
        "Lecciones completadas y en curso del usuario.",
        "Resultados de cuestionarios (aciertos, totales, intentos).",
        "Respuestas incorrectas y preguntas asociadas.",
        "Temas estudiados y rutas visitadas.",
        "Historial de simulaciones y motivos registrados.",
    ]),
    H2("6.5 Validaciones"),
    P(
        "Cada CSV cuenta con un diccionario de datos y un script de validación que comprueba "
        "tipos, dominios, unicidad de identificadores, ausencia de faltantes no imputables y "
        "coherencia entre datasets (claves foráneas id_partido, id_pregunta). La validación "
        "falla de forma explícita: un dataset inválido no entra al entrenamiento."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 7 — Análisis exploratorio
# ---------------------------------------------------------------------------
C7 = [
    H1("7. Análisis exploratorio de datos (plan)"),
    P(
        "El EDA del módulo replica la estructura del análisis exploratorio del notebook "
        "(Etapa 1), adaptada a los datasets deportivos:"
    ),
    NUM([
        "<b>Inspección general.</b> Dimensiones, tipos de variables, muestra inicial y "
        "conteo de registros por liga y por clase de resultado.",
        "<b>Tipos de variables.</b> Clasificación en numéricas continuas, binarias, ordinales "
        "y categóricas nominales.",
        "<b>Estadísticas descriptivas.</b> Media, mediana, desviación, cuartiles; comparación "
        "de distribución de features entre resultados locales, empates y visitantes.",
        "<b>Calidad de datos.</b> Faltantes (cantidad y porcentaje), duplicados y valores "
        "atípicos con el criterio de Tukey (IQR), documentando qué colas se conservan y por qué.",
        "<b>Distribuciones y relaciones.</b> Histogramas de variables continuas, frecuencias "
        "de categóricas y matriz de correlaciones con atención especial a la asociación con "
        "la variable objetivo.",
        "<b>Conclusiones del EDA.</b> Variables más relevantes, problemas detectados y "
        "decisiones de preparación que de cada hallazgo.",
    ]),
    NOTE(
        "Los resultados del EDA se documentarán con los valores reales obtenidos al generar "
        "los datasets del módulo. Esta propuesta no anticipa cifras: no se reportan "
        "estadísticas ni métricas que no se hayan calculado."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 8 — Preparación de datos
# ---------------------------------------------------------------------------
C8 = [
    H1("8. Preparación de datos"),
    P(
        "La preparación sigue el flujo del notebook (Etapa 2): exclusión de identificadores, "
        "eliminación de duplicados, imputación de faltantes, corrección de valores "
        "inconsistentes por reglas, codificación, separación X/y y escalado."
    ),
    H2("8.1 Reglas de validación del dominio deportivo"),
    TBL(
        ["Variable", "Regla de validez", "Tratamiento de inconsistencias"],
        [
            ["prom_goles_favor / prom_goles_contra", "0 ≤ valor ≤ 15", "Corrección con la mediana de los valores válidos"],
            ["prom_tiros_puerta", "0 ≤ valor ≤ 40", "Corrección con la mediana"],
            ["prom_posesion_pct", "0 ≤ valor ≤ 100", "Corrección con la mediana"],
            ["dias_descanso", "0 ≤ valor ≤ 30", "Recorte al rango y registro del caso"],
            ["forma_puntos_5", "0 ≤ valor ≤ 12", "Corrección con la mediana"],
            ["cuotas (dataset de cuotas)", "cuota ≥ 1,01", "Exclusión del registro y registro en bitácora"],
            ["resultado", "∈ {local, empate, visitante}", "Exclusión del registro inválido"],
        ],
        caption="Tabla 8.1 — Reglas de validación por variable (análogas a las del notebook).",
    ),
    H2("8.2 Codificación"),
    BUL([
        "Binaria: variables 0/1 directas (es_local_bin).",
        "Ordinal: racha_sin_ganar y dificultad de ejercicios mediante mapeo ordinal explícito.",
        "One-hot: liga mediante get_dummies con prefijo liga_, conservando una categoría de "
        "referencia para la regresión logística.",
    ]),
    H2("8.3 Escalado"),
    P(
        "Se comparan MinMaxScaler y StandardScaler sobre las variables continuas, tal como "
        "documenta el notebook, y se adopta StandardScaler por su robustez frente a valores "
        "extremos. El escalador se ajusta exclusivamente sobre el conjunto de entrenamiento "
        "y se reutiliza en inferencia, evitando la filtración de información del conjunto de "
        "prueba."
    ),
    H2("8.4 Separación de conjuntos y control de filtración"),
    BUL([
        "Separación estratificada 80/20 (entrenamiento/prueba) preservando la proporción de clases.",
        "Validación cruzada de 5 pliegues estratificada dentro del conjunto de entrenamiento.",
        "Todas las variables se calculan con información previa al partido; ninguna incluye "
        "datos posteriores al inicio (resultado, marcador o cuotas cerradas).",
        "Si se dispone de fecha, se documenta además un split temporal (entrenar con partidos "
        "anteriores y validar con posteriores) como complemento de robustez.",
    ]),
]

# ---------------------------------------------------------------------------
# Capítulo 9 — Algoritmos
# ---------------------------------------------------------------------------
C9 = [
    H1("9. Algoritmos utilizados"),
    P(
        "Se plantean tres algoritmos de clasificación supervisada adecuados al problema de "
        "estimar el resultado de un partido (tres clases) a partir de características previas. "
        "La selección final se hará por comparación empírica; no se decide a priori."
    ),
    TBL(
        ["Algoritmo", "Papel", "Motivo de inclusión"],
        [
            ["Regresión Logística (multinomial)", "Baseline interpretable",
             "Coeficientes directamente explicables al usuario; referencia de calidad mínima"],
            ["Árbol de Decisión", "Modelo intermedio",
             "Captura relaciones no lineales; reglas legibles para explicaciones educativas"],
            ["Random Forest", "Modelo principal candidato",
             "Robusto frente a ruido y correlaciones; importancias de variables para explicación"],
        ],
        caption="Tabla 9.1 — Algoritmos candidatos.",
    ),
    P(
        "El entrenamiento se expresa como pipeline de scikit-learn (imputación + codificación "
        "+ escalado + clasificador), de modo que el preprocesamiento viaje junto al modelo y "
        "no pueda divergir entre entrenamiento e inferencia."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 10 — Entrenamiento
# ---------------------------------------------------------------------------
C10 = [
    H1("10. Entrenamiento y gestión del modelo"),
    NUM([
        "Carga del dataset preparado y verificación automática (dimensiones, faltantes, clases).",
        "Construcción del pipeline con el preprocesamiento del capítulo 8.",
        "Entrenamiento de los tres modelos candidatos con validación cruzada 5-fold.",
        "Registro de métricas por pliegue (media y desviación) para comparación.",
        "Selección del modelo según F1-macro y log-loss, con el criterio documentado.",
        "Reentrenamiento del modelo seleccionado con el conjunto de entrenamiento completo.",
        "Exportación: modelo.joblib + metadatos.json (versión, fecha, features, métricas "
        "reales, distribución de clases, hash del dataset).",
        "Carga del modelo exportado al iniciar el servicio de IA, sin reentrenar por solicitud.",
    ]),
    PRE(
        "ai/ml/models/                          \n"
        "├── modelo_resultados.joblib    # pipeline completo (prepro + clasificador)\n"
        "├── metadatos.json              # features, métricas reales, versión, fecha  \n"
        "└── reporte_evaluacion.json     # matriz de confusión, curvas, comparativa   \n"
    ),
    CAP("Figura 10.1 — Artefactos exportados del entrenamiento."),
    NOTE(
        "Las métricas que acompañen al modelo exportado serán las realmente calculadas en la "
        "evaluación. Este documento no inventa resultados de evaluación: el reporte se "
        "completará con valores reales al ejecutar el entrenamiento."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 11 — Evaluación
# ---------------------------------------------------------------------------
C11 = [
    H1("11. Evaluación y métricas"),
    P(
        "La evaluación se realiza sobre el conjunto de prueba, nunca usado en entrenamiento ni "
        "en ajuste de hiperparámetros, y sobre las estimaciones de validación cruzada."
    ),
    TBL(
        ["Métrica", "Uso en el proyecto"],
        [
            ["Exactitud (accuracy)", "Visión global del rendimiento sobre las tres clases"],
            ["Precisión, recall y F1 (macro)", "Comparación justa entre clases con distinta frecuencia (el empate es la menos frecuente)"],
            ["Matriz de confusión", "Diagnóstico de qué confusiones comete el modelo (p. ej. empate vs local) para explicarlo al usuario"],
            ["ROC-AUC (uno vs. resto)", "Capacidad de discriminación del modelo por clase cuando aplica"],
            ["Log-loss", "Calidad de las probabilidades estimadas, clave para el uso educativo"],
        ],
        caption="Tabla 11.1 — Métricas de evaluación.",
    ),
    P(
        "Además se documentará el desglose de métricas por liga y el análisis de calibración "
        "de probabilidades (reliability): un modelo educativo debe estimar probabilidades "
        "fiables, no solo acertar la clase."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 12 — Integración con el simulador
# ---------------------------------------------------------------------------
C12 = [
    H1("12. Integración con el simulador"),
    P(
        "El simulador actual (POST /api/simulations) conserva intacta su lógica de "
        "liquidación. La IA se añade como herramienta de análisis previa y posterior, "
        "disponible en la misma pantalla de Simulación."
    ),
    H2("12.1 Endpoint propuesto"),
    PRE(
        "POST /api/ai/analyze-scenario          (authRequired)            \n"
        "  body: { partido_id, resultado_elegido?, stake? }               \n"
        "  200: {                                                           \n"
        "    probabilidades: { local, empate, visitante },                  \n"
        "    datos_suficientes: true|false,                                 \n"
        "    variables_influyentes: [{ variable, peso, lectura }],          \n"
        "    comparativa_cuota: { prob_implicita, prob_modelo, margen,     \n"
        "                          valor_esperado_bg },                     \n"
        "    explicacion: «texto educativo del análisis»,                  \n"
        "    advertencia: «estimación educativa, no garantiza resultados»  \n"
        "  }                                                                \n"
    ),
    H2("12.2 Comportamiento del sistema"),
    NUM([
        "El sistema recibe los datos del escenario (partido y, opcionalmente, el resultado "
        "que el usuario analiza).",
        "Se procesan las variables disponibles del partido (formas, promedios, localía, rating).",
        "Cuando el modelo es aplicable, se obtiene la estimación probabilística de los tres resultados.",
        "Se compara la probabilidad del modelo con la probabilidad implícita de la cuota y con "
        "el margen del mercado.",
        "El resultado se explica en lenguaje educativo, indicando las variables con mayor peso "
        "y cómo se lee cada una.",
        "Cuando los datos son insuficientes (partido sin features mínimas, deporte no soportado "
        "por el modelo o confianza insuficiente), el sistema lo declara explícitamente y "
        "sugiere el análisis manual, sin emitir una estimación engañosa.",
    ]),
    NOTE(
        "La IA no modifica el stake, la liquidación ni el saldo virtual del simulador: "
        "únicamente aporta análisis. Toda estimación se presenta como herramienta educativa y "
        "experimental, sin garantizar resultados."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 13 — Asistente educativo
# ---------------------------------------------------------------------------
C13 = [
    H1("13. Asistente educativo inteligente"),
    P(
        "El asistente integra un modelo de lenguaje con recuperación de conocimiento real: "
        "las respuestas se construyen sobre las lecciones de la base de datos y la "
        "documentación de BetGO, no sobre conocimiento inventado."
    ),
    H2("13.1 Funciones"),
    BUL([
        "Explicar conceptos de probabilidad y estadística con los ejemplos de las lecciones.",
        "Explicar cuotas deportivas (decimal, implícita, margen, valor esperado).",
        "Ayudar a interpretar estadísticas de partidos y métricas del simulador.",
        "Explicar los resultados de las simulaciones del usuario (qué se decidió y por qué).",
        "Resolver dudas sobre el contenido de las lecciones.",
        "Explicar errores concretos de ejercicios y cuestionarios.",
        "Generar retroalimentación educativa y recomendar contenidos relacionados.",
    ]),
    H2("13.2 Arquitectura del asistente"),
    NUM([
        "<b>Recuperación de contexto (retriever).</b> Consulta parametrizada sobre las tablas "
        "cursos, lecciones y preguntas (contenido real del sistema) más fragmentos "
        "seleccionados de la documentación del proyecto; se limita el contexto por número de "
        "tokens y relevancia.",
        "<b>Construcción de prompt.</b> Plantillas con guardrails: rol educativo, audiencia "
        "18+, prohibición de consejos financieros y de predicciones garantizadas, obligación "
        "de citar la lección de origen y de admitir desconocimiento cuando la fuente no cubra "
        "la pregunta.",
        "<b>Proveedor de lenguaje.</b> Cliente HTTP a un proveedor compatible con la API de "
        "OpenAI configurable por variables de entorno (AI_LLM_BASE_URL, AI_LLM_API_KEY, "
        "AI_LLM_MODEL). La comunicación funcional se comprobará con pruebas reales cuando la "
        "clave esté configurada.",
        "<b>Control de contexto.</b> Ventana de conversación limitada, referencias a fuentes "
        "visibles para el usuario y política explícita de «no sé / no está en el material» "
        "para evitar respuestas inventadas.",
        "<b>Respaldo declarado.</b> Si no hay proveedor configurado, el motor de reglas actual "
        "responde indicando su alcance; en ningún caso se simula una respuesta de IA.",
    ]),
    H2("13.3 Endpoints propuestos"),
    PRE(
        "POST /api/ai/assistant                  (authRequired)            \n"
        "  body: { mensaje, leccion_id?, simulacion_id? }                  \n"
        "  200: { respuesta, fuentes: [{ tipo, id, titulo }], proveedor }  \n"
    ),
    BOX([
        "Protección de credenciales: las claves del proveedor de lenguaje se leen solo desde",
        "variables de entorno del servicio de IA (ai-service/.env, excluido del repositorio).",
        "El frontend nunca recibe ni almacena credenciales.",
    ]),
]

# ---------------------------------------------------------------------------
# Capítulo 14 — Aprendizaje personalizado
# ---------------------------------------------------------------------------
C14 = [
    H1("14. Sistema de aprendizaje personalizado"),
    P(
        "El recomendador analiza el progreso real del usuario autenticado en la base de datos "
        "de BetGO. No se generan registros sintéticos de usuario: las recomendaciones "
        "individuales se basan exclusivamente en datos reales del propio usuario."
    ),
    H2("14.1 Información utilizada (base de datos real)"),
    BUL([
        "progreso_lecciones: lecciones completadas y su fecha.",
        "respuestas_usuario: aciertos y errores por pregunta, con la lección y el tema asociados.",
        "quizResults de los intentos: totales, mejores puntuaciones y repeticiones.",
        "simulaciones: motivos registrados, resultados y disciplina de stake.",
        "Temas estudiados derivados de la ruta y la lección.",
    ]),
    H2("14.2 Capacidades"),
    NUM([
        "Detección de temas que requieren refuerzo (tasa de acierto por debajo de un umbral).",
        "Identificación de errores recurrentes (preguntas y conceptos fallados más de una vez).",
        "Recomendación de lecciones concretas del plan de estudios existente.",
        "Propuesta de ejercicios relacionados (preguntas ya existentes en la base de datos).",
        "Explicación de cada recomendación (por qué se recomienda, con los datos que lo sustentan).",
        "Adaptación al progreso: no recomendar contenido ya dominado ni rutas bloqueadas por XP.",
    ]),
    H2("14.3 Integración con gamificación"),
    P(
        "El sistema no otorga XP ni modifica niveles: respeta íntegramente las reglas de "
        "server/xp.js. Las recomendaciones pueden sugerir completar una misión diaria "
        "existente (por ejemplo, la misión de lección) pero la recompensa sigue aplicándose "
        "exclusivamente por el motor actual al reclamar la misión."
    ),
    PRE(
        "GET /api/ai/recommendations             (authRequired)            \n"
        "  200: {                                                           \n"
        "    temas_debiles: [{ tema, tasa_acierto, intentos }],             \n"
        "    recomendaciones: [{ tipo, id, titulo, razon }],               \n"
        "    explicacion: «lectura global del progreso»                     \n"
        "  }                                                                \n"
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 15 — Integración técnica
# ---------------------------------------------------------------------------
C15 = [
    H1("15. Integración técnica"),
    H2("15.1 Endpoints agregados al backend"),
    TBL(
        ["Método y ruta", "Rol", "Función"],
        [
            ["GET /api/ai/health", "usuario", "Estado del servicio de IA y del modelo cargado"],
            ["POST /api/ai/analyze-scenario", "usuario", "Análisis de escenario del simulador"],
            ["POST /api/ai/assistant", "usuario", "Asistente educativo con fuentes"],
            ["GET /api/ai/recommendations", "usuario", "Recomendaciones personalizadas"],
            ["POST /api/ai/predict", "editor/admin", "Predicción directa con features (uso de pruebas)"],
        ],
        caption="Tabla 15.1 — Nuevos endpoints bajo /api/ai (pasarela Express autenticada).",
    ),
    H2("15.2 Condiciones de implementación"),
    BUL([
        "Validación de entrada en Express (tipos, rangos, enums) y una segunda validación en el servicio de IA.",
        "Manejo de errores uniforme ({error}) con códigos 400/401/403/404/503; el servicio de "
        "IA inoperante degrada a un aviso explícito, nunca a una respuesta falsa.",
        "Carga del modelo entrenado al arrancar el servicio; predicción sin reentrenamiento.",
        "Persistencia: el historial de interacciones del asistente se guarda en la tabla "
        "chatbot_sesiones existente; los análisis de escenario no requieren persistencia nueva.",
        "Compatibilidad: la API actual no cambia; solo se agregan rutas bajo /api/ai.",
        "Dependencias: requirements.txt del servicio (fastapi, uvicorn, pandas, scikit-learn, "
        "joblib, pydantic) e instrucciones de configuración en el README del módulo.",
    ]),
    H2("15.3 Variables de entorno"),
    PRE(
        "ai-service/.env (NO se sube al repositorio)               \n"
        "  AI_SERVICE_TOKEN=...        # secreto interno Express ↔ IA   \n"
        "  AI_LLM_API_KEY=...          # clave del proveedor de lenguaje \n"
        "  AI_LLM_BASE_URL=...         # endpoint compatible OpenAI      \n"
        "  AI_LLM_MODEL=...            # modelo de lenguaje a usar       \n"
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 16 — Interfaz de usuario
# ---------------------------------------------------------------------------
C16 = [
    H1("16. Integración en la interfaz de usuario"),
    P(
        "La interfaz de BetGO no se rediseña. Se respetan la identidad visual, los colores, la "
        "tipografía, los componentes, la navegación y el diseño responsivo actuales. Solo se "
        "agregan los elementos estrictamente necesarios para utilizar la IA."
    ),
    TBL(
        ["Pantalla existente", "Elemento agregado", "Estados cubiertos"],
        [
            ["Simulación (Simulation.jsx)", "Tarjeta «Análisis IA»: probabilidades estimadas, "
             "comparación con la cuota, variables influyentes y advertencia educativa",
             "carga / resultado / datos insuficientes / error"],
            ["Chatbot (Chatbot.jsx)", "Indicador de fuente (IA con fuentes / respaldo de reglas) "
             "y listado de lecciones citadas",
             "carga / respuesta / proveedor no disponible / error"],
            ["Aprendizaje (Learn.jsx) y Perfil", "Tarjeta «Refuerzo recomendado» con temas "
             "débiles, lecciones sugeridas y la razón de cada sugerencia",
             "carga / recomendaciones / sin datos suficientes / error"],
        ],
        caption="Tabla 16.1 — Puntos de inserción en las pantallas existentes.",
    ),
    BUL([
        "No se agregan botones decorativos ni controles sin funcionalidad conectada.",
        "Toda función de IA tiene estados de carga, error, respuesta y ausencia de información.",
        "Las estimaciones del modelo muestran siempre su advertencia de uso educativo.",
    ]),
]

# ---------------------------------------------------------------------------
# Capítulo 17 — Pruebas
# ---------------------------------------------------------------------------
C17 = [
    H1("17. Pruebas funcionales"),
    P(
        "La integración se considerará terminada únicamente cuando se haya ejecutado y "
        "comprobado. No se usarán respuestas simuladas para aparentar integraciones "
        "funcionales."
    ),
    TBL(
        ["Área", "Pruebas previstas"],
        [
            ["Servicio de ML (pytest)", "Carga del modelo exportado; inferencia con features válidas; "
             "rechazo de features inválidas; estado de datos insuficientes; carga con dataset corrupto"],
            ["Datasets", "Validación de CSV (tipos, dominios, unicidad); reproducción del "
             "pipeline completo desde los scripts"],
            ["Simulador + IA", "analyze-scenario sobre partidos reales del caché; comparación "
             "de cuotas; no alteración de la liquidación de /api/simulations"],
            ["Asistente", "Respuesta con fuentes cuando el contenido cubre la pregunta; "
             "declaración de desconocimiento cuando no; respaldo de reglas sin clave configurada"],
            ["Recomendaciones", "Cálculo desde datos reales de la base de datos; explicación "
             "presente; ausencia de datos de otros usuarios"],
            ["Backend (node --test)", "401 sin token, 403 por rol, 400 de validación, 503 con "
             "el servicio de IA caído; regresión de la suite existente (37 pruebas actuales)"],
            ["Frontend", "Estados de carga/error/vacío en cada tarjeta; ausencia de regresiones "
             "visuales en las pantallas existentes"],
        ],
        caption="Tabla 17.1 — Plan de pruebas funcionales del módulo.",
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 18 — Cronograma
# ---------------------------------------------------------------------------
C18 = [
    H1("18. Fases de implementación propuestas"),
    TBL(
        ["Fase", "Contenido", "Resultado verificable"],
        [
            ["F1. Datos", "Generación de datasets, diccionarios, validaciones y EDA",
             "CSV + reporte de EDA + scripts reproducibles"],
            ["F2. Modelado", "Preparación, entrenamiento, evaluación y exportación del modelo",
             "modelo.joblib + metadatos con métricas reales"],
            ["F3. Servicio e integración", "Servicio FastAPI + pasarela /api/ai/* en Express",
             "Endpoints funcionales con auth y validación"],
            ["F4. Asistente", "Retriever de contenido, proveedor LLM, guardrails y respaldo",
             "Asistente con fuentes reales y control de contexto"],
            ["F5. Personalización", "Análisis de progreso real y recomendaciones explicadas",
             "Endpoint de recomendaciones con datos reales"],
            ["F6. UI, pruebas y documentación", "Integración visual, pruebas funcionales y "
             "documentación académica del módulo",
             "Módulo completo verificado y documentado"],
        ],
        caption="Tabla 18.1 — Fases de implementación del módulo de IA.",
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 19 — Limitaciones
# ---------------------------------------------------------------------------
C19 = [
    H1("19. Limitaciones y uso responsable"),
    BUL([
        "<b>Datos sintéticos.</b> El dataset de entrenamiento inicial se genera de forma "
        "sintética y se identifica como tal; sus resultados no representan estadísticas "
        "históricas reales y el modelo debe interpretarse como herramienta didáctica.",
        "<b>Sin garantías.</b> Ninguna estimación del modelo garantiza resultados deportivos; "
        "el módulo no se presenta como predictor de éxito ni como asesoramiento financiero.",
        "<b>Proveedor de lenguaje.</b> El asistente depende de un proveedor externo cuando se "
        "configura; sin credenciales, opera con el respaldo de reglas declarado.",
        "<b>Sesgos.</b> El proceso de generación sintética introduce sesgos que se documentan "
        "y limitan la generalización del modelo.",
        "<b>Cobertura del modelo.</b> El modelo se aplica a los deportes y features con los que "
        "se entrenó; fuera de ese alcance el sistema declara datos insuficientes.",
        "<b>Privacidad.</b> El análisis de aprendizaje usa solo los datos del usuario "
        "autenticado; las credenciales permanecen en el servidor.",
    ]),
]

# ---------------------------------------------------------------------------
# Capítulo 20 — Entregables
# ---------------------------------------------------------------------------
C20 = [
    H1("20. Entregables del módulo"),
    NUM([
        "Código completo del módulo de IA (ai/) integrado al repositorio.",
        "Datasets CSV con su diccionario de datos y scripts de generación y validación.",
        "Scripts de procesamiento (EDA, preparación, entrenamiento, evaluación).",
        "Modelos entrenados exportados con metadatos y métricas reales.",
        "Endpoints funcionales bajo /api/ai con autenticación, validación y manejo de errores.",
        "Integración con el simulador y con el frontend existente (identidad visual intacta).",
        "Asistente educativo conectado al contenido real con control de contexto.",
        "Sistema de recomendaciones basado en el progreso real de la base de datos.",
        "Documentación técnica del módulo en BETGO_DOCUMENTACION/06_Modulo_IA/.",
        "Pruebas ejecutadas (pytest + node --test) con resultados reales.",
        "Instrucciones de configuración (variables de entorno, instalación y puesta en marcha).",
    ]),
    P(
        "Los archivos existentes del proyecto se conservan: la integración se realiza por "
        "adición. Los archivos de dependencias y el README se actualizan únicamente en lo "
        "necesario para configurar y ejecutar el módulo."
    ),
]

# ---------------------------------------------------------------------------
# Capítulo 21 — Conclusiones
# ---------------------------------------------------------------------------
C21 = [
    H1("21. Conclusiones"),
    P(
        "La propuesta incorpora inteligencia artificial a BetGO como una ampliación natural de "
        "su propósito educativo: un modelo que hace visibles las probabilidades y sus "
        "factores, un asistente que enseña con el contenido real del curso y un recomendador "
        "que se adapta al progreso de cada usuario con datos verificables."
    ),
    P(
        "La integración respeta la arquitectura existente: el backend Express sigue siendo el "
        "único dueño de la autenticación, el dominio y las reglas de XP; el servicio de IA "
        "aporta capacidades de machine learning y lenguaje sin reconstruir el sistema. La "
        "metodología de preparación de datos, probada en el proyecto académico de IA, se "
        "reutiliza de forma íntegra —sin usar su dataset clínico— para construir un modelo "
        "adecuado al dominio deportivo de BetGO."
    ),
    P(
        "Finalmente, el módulo se entrega como una herramienta educativa y experimental: con "
        "datos sintéticos declarados, métricas reales, límites explícitos y un uso responsable "
        "acorde a una plataforma 18+ sin dinero real."
    ),
]

CHAPTERS = [
    ("1. Objetivo del módulo de IA", C1),
    ("2. Justificación", C2),
    ("3. Auditoría previa de integración", C3),
    ("4. Arquitectura de integración", C4),
    ("5. Metodología de los datasets", C5),
    ("6. Datasets y diccionario de datos", C6),
    ("7. Análisis exploratorio de datos (plan)", C7),
    ("8. Preparación de datos", C8),
    ("9. Algoritmos utilizados", C9),
    ("10. Entrenamiento y gestión del modelo", C10),
    ("11. Evaluación y métricas", C11),
    ("12. Integración con el simulador", C12),
    ("13. Asistente educativo inteligente", C13),
    ("14. Sistema de aprendizaje personalizado", C14),
    ("15. Integración técnica", C15),
    ("16. Integración en la interfaz de usuario", C16),
    ("17. Pruebas funcionales", C17),
    ("18. Fases de implementación propuestas", C18),
    ("19. Limitaciones y uso responsable", C19),
    ("20. Entregables del módulo", C20),
    ("21. Conclusiones", C21),
]

DOC = {
    "title": "18. Propuesta de Implementación del Módulo de IA",
    "subtitle": "Machine learning, asistente educativo y aprendizaje personalizado para BetGO",
    "section": "06 · Módulo de Inteligencia Artificial",
    "toc": [t for t, _ in CHAPTERS],
    "chapters": CHAPTERS,
}
