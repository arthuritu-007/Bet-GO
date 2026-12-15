# -*- coding: utf-8 -*-
"""Contenido del PDF 19: implementación real del módulo de IA de BetGO."""
from doc_engine import P, H1, H2, H3, BUL, NUM, PRE, CAP, NOTE, TBL, BOX

C1 = [
    H1("1. Objetivo e implementación entregada"),
    P(
        "Este documento registra la implementación completa del módulo de inteligencia "
        "artificial de BetGO, según la propuesta aprobada (documento 18). El módulo está "
        "integrado en la plataforma, operativo y verificado con pruebas reales: no es un "
        "ejemplo ni una maqueta."
    ),
    P("Quedaron implementados y funcionando los tres ejes de la propuesta:"),
    NUM([
        "<b>Estimación probabilística educativa de escenarios</b> (modelo de machine learning "
        "entrenado y exportado, integrado con el simulador).",
        "<b>Asistente educativo inteligente</b> conectado al contenido real de las lecciones, "
        "con recuperación de fuentes y proveedor de lenguaje opcional por configuración.",
        "<b>Aprendizaje personalizado</b> calculado sobre el progreso real del usuario en la "
        "base de datos.",
    ]),
    NOTE(
        "Uso responsable: el módulo es educativo y experimental. No garantiza resultados "
        "deportivos ni constituye asesoramiento financiero. BetGO no admite dinero real."
    ),
]

C2 = [
    H1("2. Arquitectura implementada"),
    PRE(
        "  Frontend (React)  ──►  Backend Express (:3001)  ──►  Servicio IA (FastAPI :8001)\n"
        "                           │  /api/ai/* (auth+validación)   │  ml/  assistant/  recommender/\n"
        "                           └────────► SQLite (solo lectura desde el servicio) ◄────────┘\n"
    ),
    CAP("Figura 2.1 — Cadena de integración implementada."),
    BUL([
        "El backend Express conserva autenticación, roles y persistencia; la pasarela "
        "/api/ai/* valida entradas, protege el secreto interno (X-AI-Service-Token) y "
        "responde 503 si el servicio de IA no está disponible (sin respuestas falsas).",
        "El servicio de IA (ai/) carga el modelo exportado al arrancar y nunca entrena por "
        "solicitud.",
        "Las credenciales del proveedor de lenguaje residen en variables de entorno del "
        "servidor (ai/.env, excluido del repositorio).",
    ]),
    H2("2.1 Endpoints verificados en ejecución"),
    TBL(
        ["Endpoint (bajo /api/ai)", "Estado verificado", "Resultado real observado"],
        [
            ["GET /health", "200", "model_loaded=true · modelo 1.0.0 · proveedor declarado"],
            ["POST /analyze-scenario", "200",
             "Probabilidades local/empate/visitante, comparación con la cuota (implícita, "
             "margen, EV), 5 variables influyentes y explicación con avisos de historial"],
            ["POST /assistant", "200",
             "Respuesta basada en el material de lecciones con fuentes citadas "
             "(proveedor recuperacion_local sin clave; llm con clave configurada)"],
            ["GET /recommendations", "200",
             "Temas débiles y recomendaciones con razón concreta sobre el progreso real"],
            ["POST /predict (editor/admin)", "200",
             "Predicción directa con features válidas (numéricas y categóricas)"],
        ],
        caption="Tabla 2.1 — Integración comprobada de extremo a extremo (frontend → Express → servicio IA).",
    ),
]

C3 = [
    H1("3. Datasets y metodología"),
    P(
        "La preparación de datos reutiliza la metodología del proyecto académico de IA "
        "(análisis exploratorio, limpieza, imputación por mediana/moda, reglas de "
        "validación, codificación binaria/ordinal/one-hot, comparación MinMax vs "
        "StandardScaler y separación estratificada). El dataset clínico de dicho proyecto "
        "no se utilizó en ningún momento."
    ),
    TBL(
        ["Archivo", "Contenido", "Origen"],
        [
            ["dataset_partidos.csv", "6.000 registros con 10 features pre-partido y resultado (3 clases)", "Generación sintética determinista (semilla 42), etiquetado fuente=sintetico"],
            ["dataset_cuotas.csv", "Cuotas decimales, probabilidades implícitas y margen", "Derivado del dataset de partidos"],
            ["dataset_ejercicios.csv", "Preguntas con tasa de acierto agregada", "Base de datos real de BetGO"],
            ["dataset_partidos_preparado.csv", "Dataset preparado tras limpieza y codificación", "Pipeline prepare.py (con verificación de relectura)"],
            ["diccionario_datos.md", "Diccionario completo por archivo", "Documentación del módulo"],
        ],
        caption="Tabla 3.1 — Datasets generados y verificados.",
    ),
    P(
        "Además, el servicio deriva features del historial real de partidos finalizados de la "
        "base de datos (forma, goles a favor/en contra, racha, días de descanso y rating Elo "
        "computado sobre los resultados). Cuando el historial es escaso o faltan variables "
        "(tiros y posesión), la respuesta lo declara explícitamente como alta incertidumbre."
    ),
]

C4 = [
    H1("4. Algoritmos, entrenamiento y evaluación"),
    P(
        "Se entrenaron tres algoritmos de clasificación supervisada con un pipeline de "
        "scikit-learn (preprocesamiento + clasificador), validación cruzada estratificada de "
        "5 pliegues y evaluación sobre un conjunto de prueba nunca visto (20%). Los valores "
        "de esta tabla son los resultados reales del entrenamiento ejecutado; no se estimaron "
        "ni se inventaron."
    ),
    TBL(
        ["Modelo", "F1-macro CV", "Accuracy (test)", "F1-macro (test)", "ROC-AUC OvR", "Log-loss"],
        [
            ["Regresión Logística", "0,4799", "0,4875", "0,4775", "0,6701", "1,0122"],
            ["Árbol de Decisión", "0,3881", "0,3983", "0,3973", "0,5481", "21,6863"],
            ["Random Forest", "0,4581", "0,4667", "0,4593", "0,6524", "1,0308"],
        ],
        caption="Tabla 4.1 — Comparativa real de modelos (dataset sintético de 6.000 registros, 1.200 de prueba).",
    ),
    P(
        "Modelo seleccionado: <b>Regresión Logística</b>, por el mejor F1-macro en validación "
        "cruzada (desempate por log-loss). Su matriz de confusión, las métricas por liga y el "
        "análisis de calibración se conservan en ai/ml/models/reporte_evaluacion.json. La "
        "distribución de clases fue equilibrada (34,5% visitante / 34,3% local / 31,1% empate), "
        "por lo que el acierto del 48,8% supera claramente la línea base aleatoria (~33%) "
        "tratándose de un problema de tres clases con ruido."
    ),
    BOX([
        "Los modelos de resultados deportivos son herramientas didácticas: estiman",
        "probabilidades sobre datos sintéticos y su historial derivado. No predicen",
        "resultados reales ni garantizan aciertos.",
    ]),
]

C5 = [
    H1("5. Funcionamiento del asistente educativo"),
    NUM([
        "<b>Recuperación.</b> Consulta el contenido real de las lecciones y cursos de la base "
        "de datos (y el material de apoyo knowledge.md) con scoring de relevancia.",
        "<b>Proveedor de lenguaje (opcional).</b> Con AI_LLM_API_KEY configurada, la consulta "
        "se envía a un proveedor compatible con OpenAI con guardrails (rol educativo 18+, sin "
        "dinero real, citar fuentes, admitir desconocimiento).",
        "<b>Respaldo declarado.</b> Sin clave, la respuesta se construye exclusivamente con el "
        "material recuperado y se marca como proveedor «recuperacion_local». Nunca se simula "
        "un modelo de lenguaje.",
        "<b>Control de contexto.</b> Historial limitado a 10 turnos; el servicio admite "
        "«no está en el material» cuando la fuente no cubre la pregunta.",
        "<b>Persistencia.</b> Cada interacción se guarda en la tabla chatbot_sesiones.",
    ]),
    P(
        "Ejemplo real de respuesta del servicio: para la consulta «¿Qué es la probabilidad "
        "implícita?» el asistente devolvió la definición del material de lecciones con las "
        "fuentes citadas «Probabilidad; Probabilidad implícita; Probabilidad básica» y "
        "proveedor recuperacion_local."
    ),
]

C6 = [
    H1("6. Aprendizaje personalizado"),
    P(
        "El recomendador analiza en la base de datos real las respuestas_usuario (con la "
        "lección y el tema asociados), el progreso_lecciones y el historial de simulaciones "
        "del usuario autenticado. No se sustituyen estos datos por registros sintéticos."
    ),
    BUL([
        "Detección de temas débiles (tasa de acierto con intentos suficientes).",
        "Errores recurrentes: preguntas falladas más de una vez, con reintento sugerido.",
        "Recomendaciones de lecciones no completadas de los temas débiles, cada una con su "
        "razón concreta (por ejemplo: «En el curso Fundamentos llevas 0/2 aciertos; Cuotas "
        "decimales sigue sin completar»).",
        "Sin datos suficientes: listas vacías y explicación honesta.",
        "La gamificación no se modifica: las recomendaciones sugieren, el motor de XP decide.",
    ]),
]

C7 = [
    H1("7. Integración con la interfaz"),
    TBL(
        ["Pantalla", "Función de IA", "Estados"],
        [
            ["Simulación", "Tarjeta «Análisis IA»: probabilidades, modelo vs cuota, variables influyentes y advertencia", "idle / carga / resultado / datos insuficientes / error"],
            ["Chatbot", "Asistente con fuentes citadas y etiqueta de proveedor (IA, contenido del curso o respaldo de reglas)", "carga / respuesta / respaldo / error"],
            ["Aprendizaje y Perfil", "Tarjeta «Refuerzo recomendado» con temas débiles y lecciones sugeridas (abren la lección directamente)", "carga / recomendaciones / sin datos / error"],
        ],
        caption="Tabla 7.1 — Funciones de IA en las pantallas existentes, sin alterar la identidad visual.",
    ),
]

C8 = [
    H1("8. Pruebas ejecutadas"),
    TBL(
        ["Suite", "Resultado", "Cobertura"],
        [
            ["pytest (ai/tests)", "48 pruebas · 0 fallos",
             "Auth del servicio, generación y validación de datasets, pipeline de preparación, "
             "entrenamiento, predicción válida/inválida, análisis con/sin features, asistente "
             "(recuperación, sin material, proveedor mockeado), recomendaciones y permisos"],
            ["node --test (server/tests)", "49 pruebas · 0 fallos",
             "Pasarela /api/ai/*: 401 sin token, 403 por rol, validación 400, enriquecimiento "
             "del partido desde la BD, 503 con el servicio caído, más la regresión completa "
             "del backend existente"],
            ["Verificación de integración", "Ejecutada",
             "Cadena completa frontend → Express → servicio IA en ejecución, con respuestas "
             "reales de los cinco endpoints y datos de la base de datos"],
        ],
        caption="Tabla 8.1 — Pruebas ejecutadas sobre el sistema real.",
    ),
]

C9 = [
    H1("9. Cómo probar el módulo"),
    NUM([
        "Iniciar el servicio de IA: cd ai && .venv\\Scripts\\python -m uvicorn app:app --port 8001.",
        "Iniciar el backend: npm run server (puerto 3001) y el frontend: npm run dev (5173).",
        "Entrar con una cuenta (p. ej. alumno@betgo.local / Alumno123!).",
        "En Simulación: elegir un partido, pulsar «Analizar con IA» y revisar probabilidades, "
        "comparación con la cuota y variables influyentes.",
        "En el chat: preguntar «¿Qué es la probabilidad implícita?» y comprobar que las "
        "fuentes citadas son lecciones reales del curso.",
        "En Aprendizaje/Perfil: revisar la tarjeta «Refuerzo recomendado» con las razones.",
        "Opcional: definir AI_LLM_API_KEY en ai/.env para activar el asistente con modelo de "
        "lenguaje real.",
    ]),
]

C10 = [
    H1("10. Limitaciones y conclusiones"),
    BUL([
        "El dataset de entrenamiento es sintético y está identificado como tal; las métricas "
        "reflejan ese conjunto y no constituyen un pronóstico deportivo real.",
        "Con historial escaso por equipo el servicio emite la estimación con aviso de alta "
        "incertidumbre; sin historial alguno declara datos insuficientes.",
        "El asistente sin clave de proveedor responde con el material del curso (declarado); "
        "con clave, responde con el modelo de lenguaje y fuentes.",
    ]),
    P(
        "Con esto, BetGO queda con su módulo de IA completo, integrado, documentado y "
        "verificable, cumpliendo los criterios de evaluación del proyecto: arquitectura por "
        "capas, gestión de datos real, validación de entradas, autenticación y roles, pruebas "
        "automatizadas, documentación técnica y un uso responsable acorde a una plataforma "
        "educativa 18+ sin dinero real."
    ),
]

CHAPTERS = [
    ("1. Objetivo e implementación entregada", C1),
    ("2. Arquitectura implementada", C2),
    ("3. Datasets y metodología", C3),
    ("4. Algoritmos, entrenamiento y evaluación", C4),
    ("5. Funcionamiento del asistente educativo", C5),
    ("6. Aprendizaje personalizado", C6),
    ("7. Integración con la interfaz", C7),
    ("8. Pruebas ejecutadas", C8),
    ("9. Cómo probar el módulo", C9),
    ("10. Limitaciones y conclusiones", C10),
]

DOC = {
    "title": "19. Implementación del Módulo de IA",
    "subtitle": "Modelo de ML, asistente educativo y aprendizaje personalizado integrados en BetGO",
    "section": "06 · Módulo de Inteligencia Artificial",
    "toc": [t for t, _ in CHAPTERS],
    "chapters": CHAPTERS,
}
