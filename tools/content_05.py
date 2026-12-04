# -*- coding: utf-8 -*-
"""Contenido de los documentos 13 a 17 (Documentacion Educativa)."""
from doc_engine import BUL, BOX, CAP, H2, H3, NOTE, NUM, P, PRE, TBL

SECCION_05 = "05 · Documentación Educativa"

# ===========================================================================
# 13_Rutas_de_Aprendizaje
# ===========================================================================
doc_13 = {
    "title": "13. Rutas de Aprendizaje",
    "subtitle": "Filosofía educativa, estructura de las cinco rutas y ejemplos de lección",
    "section": SECCION_05,
    "toc": [
        "1. Filosofía del aprendizaje progresivo",
        "2. Estructura general de las rutas",
        "3. Ruta 1 — Fundamentos",
        "4. Ruta 2 — Probabilidad",
        "5. Ruta 3 — Estadística deportiva",
        "6. Ruta 4 — Análisis",
        "7. Ruta 5 — Simulación",
        "8. Desbloqueo progresivo y prerrequisitos",
        "9. Ejemplo de lección completa",
    ],
    "chapters": [
        ("1. Filosofía del aprendizaje progresivo", [
            P("BetGO adopta un modelo de aprendizaje progresivo inspirado en aplicaciones de idiomas "
              "como Duolingo, aplicado al dominio de la probabilidad, la estadística y el análisis "
              "deportivo. La premisa es que los conceptos abstractos se consolidan mejor cuando se "
              "presentan en porciones pequeñas, se practican de inmediato y se aplican en contextos "
              "significativos."),
            H2("1.1 Principios pedagógicos"),
            *NUM([
                "Aprendizaje por pasos: cada lección introduce una idea concreta con objetivo, contenido y ejemplo numérico.",
                "Práctica espaciada y recuperación activa: los quizzes y las misiones obligan a recuperar el conocimiento, no solo a releerlo.",
                "Aplicación contextual: el simulador y el módulo Fantasy sitúan los conceptos en escenarios deportivos ficticios.",
                "Retroalimentación inmediata: cada respuesta se acompaña de una explicación que corrige o refuerza.",
                "Progresión con sentido: el desbloqueo de rutas respeta la dependencia lógica entre conceptos.",
                "Metacognición: el análisis post-simulación invita a evaluar el razonamiento, no solo el resultado.",
            ]),
            H2("1.2 El ciclo en cada unidad de aprendizaje"),
            *BOX([
                "  APRENDE → RESPONDE → SIMULA → ANALIZA → PROGRESA",
                "     │          │          │          │          │",
                "  lección    quiz      escenario  reflexión   XP/nivel",
                "  +10 XP    +5 XP      +20 XP                 racha",
            ]),
        ]),
        ("2. Estructura general de las rutas", [
            P("El plan de estudios se organiza en cinco rutas (niveles educativos) que progresan desde "
              "los conceptos básicos hasta la aplicación integrada en simulaciones."),
            *TBL(
                ["Ruta", "Título", "Duración estimada", "Resultado de aprendizaje"],
                [
                    ["Ruta 1", "Fundamentos", "20–25 min", "Comprender qué representa una probabilidad, leer cuotas decimales y distinguir retorno total de ganancia neta."],
                    ["Ruta 2", "Probabilidad", "25–30 min", "Calcular probabilidad implícita y matemática, y valorar el riesgo y el valor esperado."],
                    ["Ruta 3", "Estadística deportiva", "25–30 min", "Interpretar promedios, tendencias y rendimiento de equipos con criterio crítico."],
                    ["Ruta 4", "Análisis", "25–30 min", "Comparar equipos, distinguir datos de supuestos y analizar escenarios."],
                    ["Ruta 5", "Simulación", "15–20 min", "Aplicar lo aprendido en escenarios con saldo virtual BG y reflexionar sobre las decisiones."],
                ],
            ),
        ]),
        ("3. Ruta 1 — Fundamentos", [
            P("Objetivo: que el usuario identifique los elementos de una apuesta ficticia, interprete "
              "cuotas decimales y comprenda la relación entre cuota y probabilidad básica."),
            H2("3.1 Lecciones"),
            *TBL(
                ["ID", "Lección", "Qué enseña"],
                [
                    ["1.1", "¿Qué es una apuesta?", "Los elementos de una predicción sobre un resultado incierto: evento, selección y resultados posibles. Se trabaja solo con eventos ficticios."],
                    ["1.2", "Descifrando las cuotas", "La cuota decimal expresa el retorno total potencial por cada unidad virtual, incluyendo la unidad inicial."],
                    ["1.3", "Probabilidad implícita", "Conversión de una cuota decimal en probabilidad: 1 ÷ cuota × 100. Se enfatiza que es una conversión matemática, no una probabilidad real verificada."],
                    ["1.4", "¿Cuánto sería el retorno?", "Diferencia entre retorno total (stake × cuota) y ganancia neta (retorno − stake)."],
                ],
            ),
            H2("3.2 Misiones de la ruta"),
            *BUL([
                "El dado de seis caras: probabilidad de un resultado en un espacio muestral uniforme.",
                "¿Está garantizado?: por qué la frecuencia pasada no garantiza el resultado futuro.",
                "Probabilidad implícita: cálculo a partir de una cuota 2.50.",
                "Retorno y ganancia neta: cálculo con stake de 10 puntos virtuales.",
            ]),
        ]),
        ("4. Ruta 2 — Probabilidad", [
            P("Objetivo: distinguir probabilidad matemática de probabilidad implícita, y cuantificar el "
              "riesgo y el valor esperado de escenarios sencillos."),
            H2("4.1 Lecciones"),
            *TBL(
                ["ID", "Lección", "Qué enseña"],
                [
                    ["2.1", "Probabilidad matemática", "Frecuencia relativa y probabilidad clásica en espacios muestrales simples (dados, monedas)."],
                    ["2.2", "Probabilidad implícita en profundidad", "Qué revela y qué no revela la conversión de cuotas; el efecto del margen de la casa."],
                    ["2.3", "Riesgo e incertidumbre", "La diferencia entre un resultado posible y un resultado seguro; el papel del azar."],
                    ["2.4", "Valor esperado", "Cálculo del valor esperado simplificado por unidad y su interpretación como promedio a largo plazo."],
                ],
            ),
            H2("4.2 Misiones de la ruta"),
            *BUL([
                "Cuota 2.00 y probabilidad implícita del 50 %.",
                "Valor esperado con p = 55 % y cuota 2.00: +0.10 unidades netas.",
                "Valor esperado con p = 55 % y cuota 1.70: −0.065 unidades netas.",
                "Identificación del margen de la casa en un mercado con dos resultados.",
            ]),
        ]),
        ("5. Ruta 3 — Estadística deportiva", [
            P("Objetivo: leer e interpretar estadísticas deportivas (victorias, derrotas, empates, "
              "goles, rachas) reconociendo sus límites."),
            H2("5.1 Lecciones"),
            *TBL(
                ["ID", "Lección", "Qué enseña"],
                [
                    ["3.1", "Leyendo estadísticas", "Las estadísticas resumen observaciones de un periodo; antes de comparar, identificar muestra, periodo y origen."],
                    ["3.2", "Cara a cara", "Comparación de dos equipos ficticios con criterios equivalentes (mismo número de partidos, periodo similar)."],
                    ["3.3", "Más allá de los números", "El contexto (localía, lesiones, calidad de los rivales) modifica la interpretación; la falta de información debe señalarse."],
                    ["3.4", "Tendencias y promedios", "Uso de promedios y tendencias sin caer en la falacia de la pequeña muestra."],
                ],
            ),
            H2("5.2 Misiones de la ruta"),
            *BUL([
                "La publicación sin fecha: evaluar la validez de una afirmación sin fuente ni datos.",
                "Comparación de equipos: qué se puede y qué no se puede concluir de una muestra pequeña.",
                "Dato, supuesto o conclusión: clasificar afirmaciones sobre un partido ficticio.",
            ]),
        ]),
        ("6. Ruta 4 — Análisis", [
            P("Objetivo: relacionar probabilidades supuestas, cuotas y escenarios, y detectar sesgos en "
              "la interpretación."),
            H2("6.1 Lecciones"),
            *TBL(
                ["ID", "Lección", "Qué enseña"],
                [
                    ["4.1", "Probabilidad frente a cuota", "Comparar una estimación propia (supuesto) con la probabilidad implícita de una cuota."],
                    ["4.2", "Detectando sesgos", "El favoritismo y el exceso de confianza; la pregunta «¿qué evidencia contradice mi primera impresión?»."],
                    ["4.3", "Lo que no sabemos", "Identificar datos faltantes o desactualizados; aceptar «necesito más información» como respuesta razonada."],
                    ["4.4", "¿Qué tan arriesgado es?", "Comparación de escenarios hipotéticos y sus limitaciones mediante el valor esperado."],
                ],
            ),
            H2("6.2 Misiones de la ruta"),
            *BUL([
                "Valor esperado simplificado con p = 55 % y cuota 2.00.",
                "Detección del sesgo en la afirmación «mi equipo siempre juega mejor».",
                "Recalculo del valor esperado cuando la cuota cambia a 1.70.",
            ]),
        ]),
        ("7. Ruta 5 — Simulación", [
            P("Objetivo: aplicar los conceptos en escenarios ficticios con saldo virtual y evaluar la "
              "calidad del razonamiento, no solo el resultado."),
            H2("7.1 Lecciones"),
            *TBL(
                ["ID", "Lección", "Qué enseña"],
                [
                    ["5.1", "Primera simulación", "Identificar cuota, probabilidad supuesta e información disponible antes de resolver un escenario."],
                    ["5.2", "Combinando selecciones", "Cómo se combinan cuotas en una selección múltiple y por qué no debe suponerse independencia sin justificarla."],
                    ["5.3", "Revisando decisiones", "Evaluar una decisión con la información disponible en ese momento; un resultado favorable puede deberse al azar."],
                    ["5.4", "Reflexión final", "Explicar qué se aprendió, qué limitación existió y qué se mejoraría."],
                ],
            ),
            H2("7.2 Misiones de la ruta"),
            *BUL([
                "Probabilidad implícita de una cuota 2.00 en el escenario educativo.",
                "Retorno total ilustrativo de 10 puntos virtuales a cuota 2.00.",
                "Qué debe evaluar BetGO al revisar una simulación: la calidad del razonamiento.",
            ]),
        ]),
        ("8. Desbloqueo progresivo y prerrequisitos", [
            P("Las rutas se habilitan de forma secuencial. El sistema comprueba el avance del usuario "
              "antes de permitir el acceso al contenido siguiente."),
            *TBL(
                ["Ruta", "Prerrequisito", "Regla de desbloqueo"],
                [
                    ["1. Fundamentos", "Ninguno", "Disponible tras el onboarding."],
                    ["2. Probabilidad", "Ruta 1 completada (lecciones y quiz)", "≥ 80 % de respuestas correctas en el quiz de cierre de la Ruta 1."],
                    ["3. Estadística deportiva", "Ruta 2 completada", "Mismo criterio de aprobación."],
                    ["4. Análisis", "Ruta 3 completada", "Mismo criterio de aprobación."],
                    ["5. Simulación", "Ruta 4 completada", "Mismo criterio de aprobación."],
                ],
            ),
            H2("8.1 Modo diagnóstico"),
            P("Si el usuario elige «Comprobar mis conocimientos» en el onboarding, un cuestionario "
              "diagnóstico puede desbloquear contenido inicial si demuestra dominio de los conceptos "
              "previos. Esta decisión de producto permite adaptar el punto de partida sin saltar la "
              "evaluación."),
        ]),
        ("9. Ejemplo de lección completa", [
            P("A continuación se muestra la estructura de la lección 1.3 «Probabilidad implícita» tal "
              "como se presenta en la aplicación."),
            H2("9.1 Objetivo"),
            P("Convertir una cuota decimal en una probabilidad implícita."),
            H2("9.2 Contenido"),
            P("La probabilidad implícita de una cuota decimal se calcula dividiendo 1 entre la cuota y "
              "multiplicando por 100. Es una conversión matemática de la cuota, no una probabilidad real "
              "comprobada del evento."),
            H2("9.3 Ejemplo"),
            P("Con una cuota decimal de 2.50: 1 ÷ 2.50 × 100 = 40 %. Esto no significa que el evento "
              "tenga realmente un 40 % de probabilidad; solo expresa lo que la cuota implica."),
            H2("9.4 Cuestionario asociado"),
            P("«Una cuota decimal es 2.50. ¿Cuál es su probabilidad implícita aproximada?» — "
               "Alternativas: 25 %, 40 %, 50 %, 60 %. Respuesta correcta: 40 %. Explicación: "
               "1 ÷ 2.50 × 100 = 40 %. Es una conversión de la cuota, no una probabilidad real verificada."),
            H2("9.5 Fuente"),
            P("Smarkets — cálculo de probabilidad implícita (referencia incluida en las rutas de "
              "aprendizaje). Conceptos complementarios: OpenStax, sección 3.1 (probabilidad y "
              "frecuencia)."),
        ]),
    ],
}

# ===========================================================================
# 14_Gamificacion_y_Niveles
# ===========================================================================
doc_14 = {
    "title": "14. Gamificación y Niveles",
    "subtitle": "Sistema XP, niveles 1–10, rachas, misiones, logros y ranking",
    "section": SECCION_05,
    "toc": [
        "1. Principios del sistema de gamificación",
        "2. Sistema de XP y fuentes",
        "3. Niveles numéricos (Nivel 1 – Nivel 10)",
        "4. Rachas diarias",
        "5. Misiones diarias",
        "6. Logros",
        "7. Ranking",
        "8. Vidas y errores en el quiz",
        "9. Balance de la gamificación y anti-trampas",
    ],
    "chapters": [
        ("1. Principios del sistema de gamificación", [
            P("La gamificación de BetGO tiene un propósito educativo: motivar la constancia, hacer "
              "visible el progreso y recompensar el aprendizaje real. No se diseñó para maximizar el "
              "tiempo de pantalla ni para inducir comportamientos compulsivos."),
            *BUL([
                "Progresión comprensible: el usuario entiende siempre cómo ganar XP y qué le falta para el siguiente nivel.",
                "Recompensas proporcionales: las fuentes de XP reflejan el esfuerzo educativo real.",
                "Fracaso sin castigo: los errores en los quizzes se acompañan de explicación y se puede repetir.",
                "Transparencia: las reglas (umbrales, XP por actividad, condiciones de logros) están documentadas y son visibles.",
                "Sin dinero real: ninguna recompensa tiene valor monetario.",
            ]),
        ]),
        ("2. Sistema de XP y fuentes", [
            *TBL(
                ["Fuente", "XP", "Condiciones"],
                [
                    ["Lección completada", "+10 XP", "Una vez por lección; las repeticiones no duplican el XP."],
                    ["Respuesta correcta de quiz", "+5 XP", "Por cada pregunta respondida correctamente."],
                    ["Quiz perfecto", "+15 XP", "Bonificación adicional al acertar todas las preguntas de un quiz."],
                    ["Misión completada", "+15 a +25 XP", "Según la misión diaria concreta (tabla 5.1)."],
                    ["Simulación registrada", "+20 XP", "Por cada simulación resuelta, independientemente del resultado."],
                    ["Racha diaria", "+10 XP", "Por día con al menos una actividad formativa."],
                    ["Plantilla Fantasy publicada", "+12 XP", "Por publicar un once virtual con presupuesto válido."],
                ],
                caption="Tabla 2.1 — Fuentes de XP vigentes en la decisión de producto.",
            ),
            P("El XP total es la única fuente de verdad para el nivel. El sistema no otorga XP por "
              "inactividad ni por acciones sin valor educativo."),
        ]),
        ("3. Niveles numéricos (Nivel 1 – Nivel 10)", [
            P("El sistema de niveles utiliza identificadores numéricos: Nivel 1, Nivel 2, …, Nivel 10. "
              "No se emplean rangos denominativos (por ejemplo, «Aprendiz» o «Amateur»). La interfaz "
              "muestra «Nivel X», el XP total y una barra de progreso hacia el siguiente nivel."),
            *TBL(
                ["Nivel", "XP mínimo", "XP para el siguiente nivel", "Qué se desbloquea / reconoce"],
                [
                    ["Nivel 1", "0", "300", "Ruta Fundamentos; presentación del ciclo de aprendizaje."],
                    ["Nivel 2", "300", "500", "Ruta Probabilidad; insignia de inicio."],
                    ["Nivel 3", "800", "700", "Ruta Estadística deportiva; misiones diarias avanzadas."],
                    ["Nivel 4", "1500", "1000", "Ruta Análisis; desafíos comparativos."],
                    ["Nivel 5", "2500", "1500", "Ruta Simulación completa; modo práctica extendido."],
                    ["Nivel 6", "4000", "2000", "Casos integradores y simulaciones multi-escenario."],
                    ["Nivel 7", "6000", "3000", "Reconocimiento de progreso avanzado; retos de reflexión."],
                    ["Nivel 8", "9000", "4000", "Bloque de análisis avanzado y modo revisión de errores."],
                    ["Nivel 9", "13000", "5000", "Proyectos guiados de Fantasy y simulación comparada."],
                    ["Nivel 10", "18000", "—", "Nivel máximo; perfil destacado en el ranking."],
                ],
                caption="Tabla 3.1 — Umbrales de nivel y desbloqueos asociados.",
            ),
            H2("3.1 Cálculo del nivel"),
            *PRE("""
nivel = 1 si xp < 300
nivel = 2 si 300 <= xp < 800
nivel = 3 si 800 <= xp < 1500
nivel = 4 si 1500 <= xp < 2500
nivel = 5 si 2500 <= xp < 4000
nivel = 6 si 4000 <= xp < 6000
nivel = 7 si 6000 <= xp < 9000
nivel = 8 si 9000 <= xp < 13000
nivel = 9 si 13000 <= xp < 18000
nivel = 10 si xp >= 18000
"""),
            H2("3.2 Barra de progreso"),
            P("La barra muestra la fracción de avance dentro del nivel actual: "
              "(xp − umbral_actual) ÷ (umbral_siguiente − umbral_actual). Al llegar al 100 %, la "
              "interfaz anima la transición de nivel."),
        ]),
        ("4. Rachas diarias", [
            P("La racha mide la constancia: se incrementa en uno por cada día con al menos una "
              "actividad formativa válida (lección, quiz, misión o simulación)."),
            *TBL(
                ["Situación", "Efecto"],
                [
                    ["Actividad en el día", "Racha +1 y +10 XP de racha diaria."],
                    ["Día sin actividad (menos de 48 h)", "La racha se mantiene hasta cumplirse el plazo."],
                    ["Más de 48 horas sin actividad", "La racha se restablece a 0; el sistema lo informa en el Dashboard."],
                    ["Nueva actividad tras el restablecimiento", "La racha vuelve a 1."],
                ],
            ),
            P("El diseño evita castigos excesivos: una pausa corta no anula el esfuerzo acumulado y el "
              "XP total nunca se reduce."),
        ]),
        ("5. Misiones diarias", [
            P("Cada día el sistema presenta entre 3 y 5 misiones con recompensa de XP según su "
              "esfuerzo educativo. Las misiones refuerzan el ciclo de aprendizaje y la exploración de módulos."),
            H2("5.1 Tipos de misión"),
            *TBL(
                ["Tipo", "Ejemplo", "Recompensa típica"],
                [
                    ["Lección", "Completa una lección de la ruta actual.", "+15 XP"],
                    ["Quiz", "Responde correctamente 3 preguntas de quiz.", "+20 XP"],
                    ["Simulación", "Registra una simulación con saldo virtual.", "+25 XP"],
                    ["Análisis", "Revisa las estadísticas de un partido en vivo.", "+10 XP"],
                    ["Fantasy", "Arma un equipo y publica tu plantilla.", "+12 XP"],
                ],
            ),
            H2("5.2 Ciclo de vida de una misión"),
            *BOX([
                "  Disponible → Activa → Completada (otorga XP) → Cerrada",
                "       ▲          │",
                "       └──────────┘  24 h sin completar: se replanifica",
            ]),
        ]),
        ("6. Logros", [
            P("Los logros reconocen hitos acumulativos. A continuación se lista un catálogo "
              "representativo de 14 logros con su condición de desbloqueo."),
            *TBL(
                ["Código", "Logro", "Condición"],
                [
                    ["L01", "Primeros pasos", "Completar la primera lección."],
                    ["L02", "Quiz perfecto", "Responder correctamente todas las preguntas de un quiz."],
                    ["L03", "Ruta Fundamentos", "Completar todas las lecciones de la Ruta 1."],
                    ["L04", "Ruta Probabilidad", "Completar todas las lecciones de la Ruta 2."],
                    ["L05", "Ruta Estadística", "Completar todas las lecciones de la Ruta 3."],
                    ["L06", "Ruta Análisis", "Completar todas las lecciones de la Ruta 4."],
                    ["L07", "Ruta Simulación", "Completar todas las lecciones de la Ruta 5."],
                    ["L08", "Constancia (7 días)", "Mantener una racha de 7 días consecutivos."],
                    ["L09", "Constancia (30 días)", "Mantener una racha de 30 días consecutivos."],
                    ["L10", "Simulador iniciado", "Registrar la primera simulación con saldo virtual."],
                    ["L11", "Simulador experto", "Registrar 25 simulaciones en el historial."],
                    ["L12", "Misionero", "Completar 50 misiones diarias."],
                    ["L13", "Nivel 5", "Alcanzar el Nivel 5 (2500 XP)."],
                    ["L14", "Nivel 10", "Alcanzar el Nivel 10 (18000 XP)."],
                    ["L15", "Director Fantasy", "Armar 10 equipos Fantasy y consultar su análisis."],
                    ["L16", "Reflexivo", "Completar los casos finales de las cinco rutas."],
                ],
            ),
            P("Cada logro puede otorgar un xp_bonus opcional. La fecha de otorgamiento se registra y se "
              "muestra en el módulo Logros."),
        ]),
        ("7. Ranking", [
            P("El ranking ordena a los usuarios activos por XP total. La posición se calcula con la "
              "regla estándar de orden descendente; en caso de empate, se usa la fecha de alcanzar ese "
              "XP (el que lo alcanzó antes ocupa el puesto anterior)."),
            *PRE("""
posicion(u) = 1 + numero de usuarios v tales que
              (v.xp_total > u.xp_total) o
              (v.xp_total = u.xp_total y v.fecha_xp < u.fecha_xp)
"""),
            P("La tabla muestra posición, nombre visible, nivel (derivado del XP) y racha diaria. El "
              "ranking es una herramienta de motivación social; no otorga recompensas económicas y "
              "respeta la privacidad (solo se publica el nombre visible elegido por el usuario)."),
        ]),
        ("8. Vidas y errores en el quiz", [
            P("Algunos quizzes incorporan un sistema de vidas o intentos para fomentar la reflexión "
              "antes de responder. Al agotarse las vidas, el sistema sugiere repasar la lección antes "
              "de reintentar; no se penaliza el saldo virtual ni se pierde XP acumulado."),
            *BUL([
                "Cada respuesta incorrecta consume una vida (si el quiz las utiliza).",
                "El agotamiento de vidas no bloquea el aprendizaje: se recomienda repetir la lección.",
                "Las repeticiones del quiz no otorgan XP duplicado por respuestas ya recompensadas.",
            ]),
        ]),
        ("9. Balance de la gamificación y anti-trampas", [
            H2("9.1 Balance: motivar sin frustrar"),
            *NUM([
                "Curva de niveles progresiva: los primeros niveles se alcanzan pronto (300 XP para el Nivel 2) y la exigencia crece de forma gradual.",
                "Múltiples fuentes de XP: el usuario puede avanzar por lecciones, misiones, simulaciones o rachas, según su estilo.",
                "Sin pérdidas de XP: los errores no restan experiencia ni saldo educativo.",
                "Misiones alcanzables en sesiones cortas; ninguna misión requiere un tiempo irrazonable.",
                "Los logros son aspiracionales pero realistas (p. ej., racha de 30 días requiere constancia, no habilidad especial).",
            ]),
            H2("9.2 Medidas anti-trampas"),
            *BUL([
                "El XP se otorga solo en eventos verificables (lección completada, quiz calificado, misión validada, simulación registrada).",
                "Las repeticiones sin valor educativo no generan XP adicional.",
                "En producción, el cálculo de XP se realiza en el servidor; el cliente solo presenta los resultados.",
                "El estado local del MVP se valida en rangos (XP ≥ 0, saldo ≥ 0) para detectar manipulación evidente.",
                "El ranking excluye cuentas suspendidas y muestra unicamente el nombre visible.",
            ]),
            H2("9.3 Relación con el aprendizaje"),
            P("El principio rector es que la gamificación acompaña al aprendizaje y no lo sustituye: "
              "un usuario que avanza de nivel sin comprender los conceptos no obtiene el beneficio "
              "educativo previsto. Por ello, los quizzes incluyen explicaciones y el módulo de análisis "
              "privilegia la reflexión sobre el resultado puntual."),
        ]),
    ],
}

# ===========================================================================
# 15_Simulacion_y_Probabilidades
# ===========================================================================
doc_15 = {
    "title": "15. Simulación y Probabilidades",
    "subtitle": "Conceptos de cuotas, probabilidad y valor esperado; funcionamiento del simulador",
    "section": SECCION_05,
    "toc": [
        "1. Conceptos fundamentales",
        "2. Formatos de cuota",
        "3. Probabilidad implícita y margen de la casa",
        "4. Valor esperado",
        "5. Funcionamiento del simulador con saldo virtual BG",
        "6. Fórmulas con ejemplos numéricos",
        "7. Tabla de decisiones educativas",
        "8. Límites educativos del simulador",
        "9. Fantasy como práctica de análisis",
    ],
    "chapters": [
        ("1. Conceptos fundamentales", [
            P("Una apuesta deportiva es, en términos probabilísticos, un contrato sobre un resultado "
              "incierto. BetGO utiliza este contexto exclusivamente como vehículo para enseñar "
              "probabilidad, estadística y análisis crítico, con eventos ficticios y saldo virtual."),
            *TBL(
                ["Concepto", "Definición educativa"],
                [
                    ["Evento", "Suceso incierto sobre el que se formula una predicción (p. ej., el resultado de un partido ficticio)."],
                    ["Selección", "El resultado que se predice (victoria local, empate o victoria visitante)."],
                    ["Cuota", "Factor que determina el retorno total potencial por cada unidad virtual utilizada."],
                    ["Stake", "Cantidad virtual comprometida en la simulación."],
                    ["Retorno total", "Cantidad total que se recibiría si la selección se cumple (incluye el stake)."],
                    ["Ganancia neta", "Diferencia entre el retorno total y el stake."],
                    ["Probabilidad", "Medida de la posibilidad de que un evento ocurra, entre 0 y 1 (o 0 % y 100 %)."],
                ],
            ),
        ]),
        ("2. Formatos de cuota", [
            P("BetGO trabaja principalmente con cuota decimal por su claridad pedagógica, pero se "
              "presentan los tres formatos habituales para que el usuario los reconozca."),
            *TBL(
                ["Formato", "Ejemplo", "Interpretación", "Conversión a decimal"],
                [
                    ["Decimal", "2.00", "Retorno total por cada 1 unidad utilizada.", "Es el propio valor."],
                    ["Fraccionaria (UK)", "1/1", "Ganancia neta por cada 1 unidad utilizada.", "(numerador / denominador) + 1 = 2.00"],
                    ["Americana (US)", "+100", "Ganancia neta con 100 unidades; o cantidad necesaria para ganar 100.", "+100 → 2.00; −200 → 1.50"],
                ],
            ),
            H2("2.1 Ejemplo de conversión"),
            P("Una cuota fraccionaria 3/2 equivale a una cuota decimal de 2.50 ((3 ÷ 2) + 1). Una cuota "
              "americana +150 equivale a 2.50 en decimal (150 ÷ 100 + 1)."),
        ]),
        ("3. Probabilidad implícita y margen de la casa", [
            H2("3.1 Probabilidad implícita"),
            P("La probabilidad implícita de una cuota decimal se calcula como 1 dividido entre la cuota, "
              "expresado en porcentaje."),
            *PRE("""
probabilidad_implícita = (1 / cuota_decimal) × 100
"""),
            P("Ejemplo: con una cuota decimal de 2.00, la probabilidad implícita es (1 ÷ 2.00) × 100 = "
              "50 %. Con una cuota de 2.50, es 40 %. Esta cifra no es la probabilidad real del evento: "
              "es la conversión matemática de la cuota."),
            H2("3.2 Margen de la casa"),
            P("En un mercado con dos resultados mutuamente excluyentes, si las probabilidades implícitas "
              "suman más de 100 %, el exceso es el margen de la casa (overround)."),
            *PRE("""
Ejemplo (mercado de dos resultados):
  Cuota A = 1.90  →  P_impl = 52.63 %
  Cuota B = 2.00  →  P_impl = 50.00 %
  Suma = 102.63 %  →  margen ≈ 2.63 %
"""),
            P("El margen explica por qué las cuotas no son una representación directa de la probabilidad "
              "real: incluyen un componente de beneficio del operador. En BetGO este concepto se enseña "
              "como parte del análisis crítico de la información."),
        ]),
        ("4. Valor esperado", [
            P("El valor esperado (EV) resume el resultado promedio de un escenario bajo ciertos "
              "supuestos. No predice un resultado individual."),
            *PRE("""
EV = (p × ganancia_neta_si_acierta) − ((1 − p) × stake_si_falla)
"""),
            H2("4.1 Ejemplo con p = 55 % y cuota decimal 2.00"),
            *PRE("""
stake = 1 unidad
ganancia neta si acierta = (1 × 2.00) − 1 = 1 unidad
EV = (0.55 × 1) − (0.45 × 1) = 0.55 − 0.45 = +0.10 unidades
"""),
            H2("4.2 Ejemplo con p = 55 % y cuota decimal 1.70"),
            *PRE("""
ganancia neta si acierta = (1 × 1.70) − 1 = 0.70 unidades
EV = (0.55 × 0.70) − (0.45 × 1) = 0.385 − 0.45 = −0.065 unidades
"""),
            P("Estos ejemplos muestran que una misma estimación de probabilidad puede ser favorable o "
              "desfavorable según la cuota, y que el resultado depende de la calidad de los supuestos."),
        ]),
        ("5. Funcionamiento del simulador con saldo virtual BG", [
            H2("5.1 Flujo operativo"),
            *NUM([
                "El usuario entra al módulo Simulación con su saldo virtual (inicio: 1000 BG).",
                "Selecciona un partido de la lista demo y un escenario (local, empate o visitante).",
                "Indica el stake virtual; el sistema valida que sea mayor que cero y menor o igual que el saldo.",
                "El panel muestra cuota decimal, probabilidad implícita, retorno total potencial y ganancia neta.",
                "El usuario confirma; el sistema resuelve el escenario de forma demostrativa.",
                "El saldo se ajusta (suma del retorno o resta del stake) y el evento se registra en el historial.",
                "El usuario analiza el resultado en el módulo de Análisis: datos usados, supuestos, limitaciones y mejoras.",
            ]),
            H2("5.2 Estados de una simulación"),
            *BOX([
                "  Borrador → Confirmada → Resuelta → Registrada en historial",
                "      │           │            │",
                "      │           │            └── ajusta saldo BG",
                "      │           └── valida saldo y datos",
                "      └── puede cancelarse sin efectos",
            ]),
        ]),
        ("6. Fórmulas con ejemplos numéricos", [
            *TBL(
                ["Magnitud", "Fórmula", "Ejemplo (stake 100 BG, cuota 2.00)"],
                [
                    ["Probabilidad implícita", "1 / cuota", "1 / 2.00 = 0.50 = 50 %"],
                    ["Retorno total", "stake × cuota", "100 × 2.00 = 200 BG"],
                    ["Ganancia neta", "retorno − stake", "200 − 100 = 100 BG"],
                    ["Pérdida (si falla)", "−stake", "−100 BG"],
                    ["Valor esperado (p = 0.55)", "(p × ganancia) − ((1−p) × stake)", "(0.55 × 100) − (0.45 × 100) = +10 BG"],
                ],
            ),
            H2("6.1 Ejemplo de selección múltiple (combinada)"),
            P("En una combinación de dos selecciones con cuotas 1.50 y 2.00, la cuota decimal total "
              "ilustrativa es 1.50 × 2.00 = 3.00. La probabilidad de acertar ambas depende de la "
              "relación entre los eventos y no debe suponerse independiente sin justificación. Este "
              "ejemplo se utiliza para enseñar multiplicación de cuotas y el efecto del riesgo acumulado, "
              "no para recomendar estrategias."),
        ]),
        ("7. Tabla de decisiones educativas", [
            P("La siguiente tabla resume criterios que el usuario debe aplicar antes de «decidir» en un "
              "escenario de simulación. El objetivo es el razonamiento informado, no la maximización de "
              "saldo."),
            *TBL(
                ["Pregunta guía", "Acción educativa"],
                [
                    ["¿Cuál es la probabilidad implícita de la cuota?", "Calcular 1 / cuota y compararla con la estimación propia (si existe)."],
                    ["¿Qué datos sostienen mi estimación?", "Enumerar al menos dos datos verificables de la muestra disponible."],
                    ["¿Qué información falta?", "Señalar lesiones, contexto, periodo de los datos u otros factores ausentes."],
                    ["¿El valor esperado es positivo bajo mis supuestos?", "Calcular el EV y explicitar los supuestos utilizados."],
                    ["¿Estoy influido por un sesgo?", "Preguntar qué evidencia contradice la primera impresión."],
                    ["¿Qué tan grande es el stake en relación con el saldo?", "Evitar comprometer una fracción excesiva del saldo virtual."],
                ],
            ),
        ]),
        ("8. Límites educativos del simulador", [
            *BUL([
                "No es una herramienta de predicción: los resultados de los escenarios son demostrativos y no se basan en modelos de pronóstico reales.",
                "No existe dinero real: el saldo BG carece de valor monetario y no es convertible.",
                "Los datos de partidos y cuotas son ficticios o de muestra y se identifican como tales.",
                "El valor esperado depende de supuestos; no garantiza resultados individuales.",
                "El simulador no debe usarse para tomar decisiones de juego reales.",
                "El análisis valora la calidad del razonamiento: una simulación con resultado desfavorable puede estar bien argumentada, y una favorable puede deberse al azar.",
            ]),
            NOTE("Advertencia permanente en la interfaz: «BetGO es una plataforma educativa. No acepta ni procesa dinero real. Las simulaciones no constituyen predicciones de resultados reales.»"),
        ]),
        ("9. Fantasy como práctica de análisis", [
            P("El módulo Fantasy complementa el simulador como espacio de práctica del análisis "
              "estadístico: el usuario arma un equipo virtual con un presupuesto de puntos, evalúa "
              "rendimientos (goles, asistencias, indicadores de forma) y recibe sugerencias educativas."),
            *BUL([
                "El presupuesto obliga a tomar decisiones de asignación bajo restricción, concepto afín al análisis de escenarios.",
                "Los puntos de rendimiento se calculan con datos demo y reglas transparentes.",
                "No hay dinero real, apuestas ni premios monetarios: los puntos son exclusivamente educativos.",
                "El análisis comparativo del equipo refuerza la lectura crítica de estadísticas (Ruta 3).",
            ]),
        ]),
    ],
}

# ===========================================================================
# 16_Evaluacion_del_Aprendizaje
# ===========================================================================
doc_16 = {
    "title": "16. Evaluación del Aprendizaje",
    "subtitle": "Evaluación formativa y sumativa, métricas, reportes y acreditación",
    "section": SECCION_05,
    "toc": [
        "1. Enfoque evaluativo de BetGO",
        "2. Evaluación formativa",
        "3. Evaluación sumativa",
        "4. Métricas de aprendizaje",
        "5. Reportes de progreso",
        "6. Criterios de acreditación por ruta",
        "7. Reinicio y recuperación",
        "8. Medición de la mejora real del criterio del usuario",
        "9. Instrumentos de evaluación y rúbricas",
    ],
    "chapters": [
        ("1. Enfoque evaluativo de BetGO", [
            P("La evaluación en BetGO es continua y está integrada en la experiencia de aprendizaje. "
              "Combina evaluación formativa (durante el proceso, con retroalimentación inmediata) y "
              "evaluación sumativa (al cierre de cada ruta, con verificación de logros de aprendizaje)."),
            *BUL([
                "El propósito es medir la comprensión de conceptos de probabilidad, estadística y análisis, no la capacidad de «adivinar» resultados.",
                "Cada evaluación se acompaña de explicación: el error es una oportunidad de aprendizaje.",
                "Las métricas son transparentes para el usuario (XP, precisión, progreso) y para el docente (reportes agregados).",
            ]),
        ]),
        ("2. Evaluación formativa", [
            H2("2.1 Quiz por lección"),
            P("Al finalizar cada lección, el sistema presenta un cuestionario de alternativas. Cada "
              "respuesta se califica de inmediato y muestra la explicación correspondiente. El XP se "
              "otorga por respuesta correcta (+5 XP) y por la finalización de la lección (+10 XP)."),
            H2("2.2 Misiones diarias"),
            P("Las misiones funcionan como evaluaciones breves y situadas: aplican un concepto en un "
              "contexto concreto y refuerzan la recuperación activa del conocimiento."),
            H2("2.3 Casos finales por ruta"),
            P("Cada ruta incluye un ejercicio de reflexión escrita (por ejemplo: «Explica por qué una "
              "probabilidad alta no garantiza un resultado»). La evaluación usa una rúbrica simple de "
              "palabras clave conceptuales y, en producción, puede complementarse con revisión docente."),
            H2("2.4 Retroalimentación"),
            *TBL(
                ["Tipo de respuesta", "Retroalimentación inmediata"],
                [
                    ["Correcta", "Confirmación, explicación del concepto y XP otorgado."],
                    ["Incorrecta", "Explicación del error, indicación del concepto clave y opción de repetir."],
                    ["Caso final", "Verificación de elementos conceptuales (dato, supuesto, limitación, incertidumbre)."],
                ],
            ),
        ]),
        ("3. Evaluación sumativa", [
            P("Al cierre de cada ruta se realiza una verificación integradora que puede incluir:"),
            *NUM([
                "Un quiz de cierre con preguntas de las lecciones de la ruta (umbral de aprobación: 80 % de respuestas correctas).",
                "Un caso final de reflexión aplicada.",
                "La evidencia de participación en la simulación asociada (Ruta 5).",
            ]),
            P("El conjunto permite desbloquear la ruta siguiente y otorga los reconocimientos "
              "correspondientes (logros L03–L07 del documento 14)."),
        ]),
        ("4. Métricas de aprendizaje", [
            *TBL(
                ["Métrica", "Definición", "Uso"],
                [
                    ["Precisión en quizzes", "Respuestas correctas ÷ respuestas totales, por lección y global.", "Identificar conceptos con dificultad."],
                    ["XP total", "Experiencia acumulada por actividad educativa.", "Nivel y posición en el ranking."],
                    ["Tiempo por lección", "Duración entre apertura y finalización.", "Detectar lecciones excesivamente largas o difíciles."],
                    ["Tasa de finalización de rutas", "Rutas completadas ÷ rutas iniciadas.", "Evaluar el enganche del plan de estudios."],
                    ["Retención (racha)", "Días consecutivos con actividad.", "Medir la constancia de estudio."],
                    ["Simulaciones analizadas", "Simulaciones con reflexión asociada.", "Verificar la aplicación práctica del conocimiento."],
                    ["Reintentos de quiz", "Número de intentos hasta aprobar.", "Identificar preguntas ambiguas o conceptos críticos."],
                ],
            ),
        ]),
        ("5. Reportes de progreso", [
            H2("5.1 Reporte del usuario"),
            *BUL([
                "Panel de progreso: nivel, XP, barra hacia el siguiente nivel, racha y saldo.",
                "Historial de lecciones completadas y precisión por ruta.",
                "Historial de simulaciones con resumen de decisiones.",
                "Logros obtenidos y pendientes con su condición.",
            ]),
            H2("5.2 Reporte del docente / administrador"),
            *BUL([
                "Distribución de usuarios por nivel (ver consulta SQL del documento 05).",
                "Rutas con mayor tasa de abandono o menor precisión.",
                "Misiones con menor cumplimiento (para ajustar su diseño).",
                "Exportación tabular (CSV) para análisis externo.",
            ]),
        ]),
        ("6. Criterios de acreditación por ruta", [
            *TBL(
                ["Ruta", "Criterio de acreditación", "Evidencia"],
                [
                    ["1. Fundamentos", "Completar las 4 lecciones y aprobar el quiz de cierre con ≥ 80 %.", "progreso_lecciones + respuestas_usuario."],
                    ["2. Probabilidad", "Completar las 4 lecciones, aprobar el quiz y resolver el caso final.", "Ídem + caso final."],
                    ["3. Estadística deportiva", "Completar las 4 lecciones y aprobar el quiz de cierre.", "Ídem."],
                    ["4. Análisis", "Completar las 4 lecciones, aprobar el quiz y justificar una conclusión con datos y limitación.", "Ídem + caso final."],
                    ["5. Simulación", "Completar las 4 lecciones, registrar al menos una simulación y presentar la reflexión final.", "Ídem + simulaciones + reflexión."],
                ],
            ),
            P("La acreditación de ruta se registra como logro y habilita el contenido siguiente. El XP "
              "de cierre de ruta se otorga además de las recompensas por lección."),
        ]),
        ("7. Reinicio y recuperación", [
            *BUL([
                "Repetición libre: el usuario puede repetir lecciones y quizzes en cualquier momento, sin penalización de saldo ni pérdida de XP.",
                "Recuperación por ruta: si no alcanza el umbral del quiz de cierre, puede repasar las lecciones afectadas y reintentar.",
                "Reinicio de progreso: desde Ajustes, con confirmación doble, se puede reiniciar el estado (XP, nivel, racha, saldo) para empezar de nuevo.",
                "En producción, el reinicio de cuenta no elimina el historial académico del docente si la institución lo requiere para evaluación.",
            ]),
        ]),
        ("8. Medición de la mejora real del criterio del usuario", [
            P("Más allá del XP, BetGO busca evidenciar una mejora real en la capacidad del usuario para "
              "interpretar probabilidades, estadísticas y escenarios. Los mecanismos previstos son:"),
            *NUM([
                "Diagnóstico inicial (modo «Comprobar mis conocimientos») frente al quiz de cierre de la Ruta 5: comparación de la precisión.",
                "Análisis de casos finales: progresión en la identificación de datos, supuestos y limitaciones entre el primer y el último caso.",
                "Simulaciones: calidad del razonamiento documentado (uso de datos, reconocimiento de incertidumbre) frente al resultado puntual.",
                "Encuestas de autoeficacia breves (opcional): percepción del usuario sobre su capacidad de interpretar cuotas y estadísticas antes y después del recorrido.",
                "Retención a distancia: re-evaluación de conceptos clave tras una semana sin contacto con la lección (práctica de recuperación).",
            ]),
            H2("8.1 Criterio de éxito educativo"),
            P("El proyecto considera que el aprendizaje es efectivo cuando el usuario puede: (a) "
              "calcular probabilidad implícita y retorno con corrección; (b) distinguir dato, supuesto y "
              "conclusión en un escenario deportivo; (c) justificar una conclusión con al menos dos datos "
              "y una limitación; y (d) explicar por qué un cálculo de valor esperado no garantiza un "
              "resultado individual. Estos criterios se alinean con las rutas 1 a 5 y con los ejercicios "
              "de reflexión del sistema."),
        ]),
        ("9. Instrumentos de evaluación y rúbricas", [
            H2("9.1 Instrumentos"),
            *TBL(
                ["Instrumento", "Momento", "Formato"],
                [
                    ["Diagnóstico inicial", "Onboarding (modo «Comprobar mis conocimientos»)", "Cuestionario de 8–12 preguntas de conceptos previos."],
                    ["Quiz por lección", "Cierre de cada lección", "3–5 preguntas de alternativas con explicación."],
                    ["Misión diaria", "Durante la sesión", "Reto breve situado (quiz, simulación o reflexión)."],
                    ["Caso final por ruta", "Cierre de la ruta", "Respuesta escrita breve evaluada por rúbrica."],
                    ["Examen de cierre de ruta", "Cierre de la ruta", "Quiz integrador con umbral de aprobación del 80 %."],
                    ["Reflexión post-simulación", "Después de cada simulación", "Guía de análisis (datos, supuestos, limitaciones)."],
                    ["Evaluación de retención", "Una semana después del cierre", "Re-evaluación breve de conceptos clave."],
                ],
            ),
            H2("9.2 Rúbrica del caso final"),
            *TBL(
                ["Criterio", "Insuficiente (0)", "Suficiente (1)", "Sobresaliente (2)"],
                [
                    ["Uso de datos", "No cita datos del escenario.", "Cita al menos un dato relevante.", "Cita dos o más datos y explica su relación."],
                    ["Reconocimiento de supuestos", "Presenta la conclusión como certeza.", "Identifica un supuesto implícito.", "Explicita los supuestos y su fragilidad."],
                    ["Limitaciones", "No menciona limitaciones.", "Señala una limitación general.", "Describe limitaciones concretas (muestra, contexto, fecha)."],
                    ["Conclusión razonada", "Afirmación absoluta («seguro gana»).", "Conclusión parcialmente justificada.", "Conclusión proporcional a la evidencia y cautelosa."],
                ],
                caption="Tabla 9.2 — Rúbrica de evaluación de los casos finales (0–8 puntos por caso).",
            ),
            H2("9.3 Ejemplo de lectura de resultados"),
            P("Un usuario que en el diagnóstico inicial obtiene un 40 % de precisión y, al cierre de la "
              "Ruta 5, alcanza un 85 % en los quizzes y presenta casos finales con nivel «sobresaliente» "
              "en los criterios de datos y limitaciones, evidencia una mejora real del criterio de "
              "análisis, más allá de la acumulación de XP. Este tipo de comparación constituye la "
              "evidencia central del impacto educativo del proyecto."),
            H2("9.4 Responsabilidades de la evaluación"),
            *BUL([
                "El sistema: califica quizzes, otorga XP, registra evidencias y genera reportes.",
                "El usuario: revisa la retroalimentación, repite cuando es necesario y documenta su reflexión.",
                "El docente: valida las rúbricas de los casos finales, interpreta los reportes agregados y ajusta el contenido.",
            ]),
        ]),
    ],
}

# ===========================================================================
# 17_Fuentes_y_Referencias
# ===========================================================================
doc_17 = {
    "title": "17. Fuentes y Referencias",
    "subtitle": "Referencias académicas y técnicas, normas de cita y declaraciones",
    "section": SECCION_05,
    "toc": [
        "1. Referencias académicas: probabilidad y estadística",
        "2. Referencias: gamificación y experiencia de usuario",
        "3. Referencias técnicas: desarrollo web",
        "4. Referencias: seguridad y juego responsable",
        "5. Recursos de datos y herramientas",
        "6. Normas de cita",
        "7. Declaraciones y descargos de responsabilidad",
    ],
    "chapters": [
        ("1. Referencias académicas: probabilidad y estadística", [
            *NUM([
                "M. H. DeGroot y M. J. Schervish, Probability and Statistics, 4.ª ed., Pearson, 2012.",
                "S. M. Ross, A First Course in Probability, 10.ª ed., Pearson, 2019.",
                "S. M. Ross, Introduction to Probability and Statistics for Engineers and Scientists, 6.ª ed., Academic Press, 2020.",
                "OpenStax, Introductory Statistics, OpenStax, Rice University, 2023. Sección 3.1 (probabilidad y frecuencia) y 4.2 (valor esperado), utilizadas como apoyo conceptual de las rutas.",
                "J. L. Devore, Probability and Statistics for Engineering and the Sciences, 9.ª ed., Cengage Learning, 2016.",
                "D. S. Moore, G. P. McCabe y B. A. Craig, Introduction to the Practice of Statistics, 10.ª ed., W. H. Freeman, 2021.",
            ]),
            P("Estas obras sustentan la definición de probabilidad, probabilidad condicionada, valor "
              "esperado y lectura crítica de datos utilizados en las rutas de aprendizaje de BetGO."),
        ]),
        ("2. Referencias: gamificación y experiencia de usuario", [
            *NUM([
                "S. Deterding, D. Dixon, R. Khaled y M. Nacke, «From game design elements to gamefulness: defining gamification», en Proceedings of the 15th International Academic MindTrek Conference, ACM, 2011, pp. 9–15.",
                "Y.-K. Chou, Actionable Gamification: Beyond Points, Badges, and Leaderboards, Octalysis Media, 2015 (marco Octalysis).",
                "Duolingo Research, «The effectiveness of Duolingo's spaced repetition and bite-sized lessons», publicaciones de investigación de Duolingo, 2020–2023 (referencia de diseño de aprendizaje progresivo).",
                "R. Bartle, «Hearts, clubs, diamonds, spades: players who suit MUDs», Journal of MUD Research, vol. 1, n.º 1, 1996 (tipología de jugadores aplicada al diseño de motivación).",
                "J. J. Lee y J. Hammer, «Gamification in education: what, how, why bother?», Academic Exchange Quarterly, vol. 15, n.º 2, 2011.",
                "S. Nicholson, «A RECIPE for meaningful gamification», en Gamification in Education and Business, Springer, 2015, pp. 1–20.",
            ]),
            P("El modelo de aprendizaje progresivo de BetGO toma como referencia la experiencia de "
              "aplicaciones de idiomas como Duolingo, adaptada al dominio de la probabilidad y la "
              "estadística deportiva."),
        ]),
        ("3. Referencias técnicas: desarrollo web", [
            *NUM([
                "MDN Web Docs, Mozilla Developer Network. Documentación de HTML, CSS y JavaScript. Disponible: https://developer.mozilla.org/",
                "React Documentation, Meta. Documentación oficial de React 18. Disponible: https://react.dev/",
                "Vite Documentation, VoidZero Inc. Guía de configuración y build. Disponible: https://vitejs.dev/",
                "PostgreSQL Global Development Group, PostgreSQL Documentation, versión 16. Disponible: https://www.postgresql.org/docs/",
                "Node.js Documentation, OpenJS Foundation. Disponible: https://nodejs.org/docs/",
                "Express Documentation, OpenJS Foundation. Disponible: https://expressjs.com/",
                "dbdiagram.io — Documentación de DBML para modelado de bases de datos. Disponible: https://dbdiagram.io/docs",
            ]),
        ]),
        ("4. Referencias: seguridad y juego responsable", [
            *NUM([
                "OWASP Foundation, «OWASP Top Ten», 2021. Disponible: https://owasp.org/www-project-top-ten/",
                "OWASP Foundation, «OWASP Application Security Verification Standard (ASVS)», 4.0. Disponible: https://owasp.org/www-project-application-security-verification-standard/",
                "IETF, «HTTP Strict Transport Security (HSTS)», RFC 6797, 2012.",
                "NIST, «Digital Identity Guidelines», SP 800-63-3, 2017 (buenas prácticas de autenticación).",
                "Newall, P. W. S. y D. Cortis, «Are sports bettors biased toward longshots, favorites, or both? A review of causal evidence and their implications for sports betting markets», SSRN Electronic Journal, 2021 (sesgos en la interpretación de cuotas; citado en la Ruta 4 de BetGO).",
                "Organización Mundial de la Salud, material educativo sobre conductas de riesgo y juego responsable (recursos generales de divulgación).",
            ]),
            P("Las referencias sobre seguridad orientan la prevención de vulnerabilidades descritas en "
              "el documento 09. Las referencias sobre sesgos y juego responsable sustentan los mensajes "
              "educativos del simulador y del módulo Fantasy."),
        ]),
        ("5. Recursos de datos y herramientas", [
            *TBL(
                ["Recurso", "Uso en el proyecto"],
                [
                    ["Pinnacle — formatos de cuotas", "Referencia de formatos de cuota citada en las lecciones de la Ruta 1."],
                    ["Smarkets — probabilidad implícita", "Referencia del cálculo 1 / cuota citada en las lecciones de probabilidad."],
                    ["The School of Odds — matemáticas de combinaciones", "Referencia del capítulo de combinaciones de cuotas (Ruta 5)."],
                    ["OpenStax, Introductory Statistics", "Apoyo conceptual de probabilidad y valor esperado."],
                    ["GitHub, Vercel, Netlify", "Plataformas de control de versiones y despliegue."],
                    ["Figma", "Prototipado de pantallas y demostración visual."],
                    ["reportlab y pypdf", "Generación y verificación de la documentación PDF del proyecto."],
                ],
            ),
            NOTE("Algunas referencias web citadas en el material educativo requieren verificación de vigencia antes de la publicación definitiva del contenido. El equipo mantiene un estado de verificación por fuente (fuente verificada / por verificar)."),
        ]),
        ("6. Normas de cita", [
            P("La documentación académica del proyecto sigue las normas IEEE para referencias "
              "bibliográficas numéricas y, en los textos de divulgación educativa, el estilo APA 7.ª "
              "edición para citas en el texto."),
            H2("6.1 Ejemplo de cita IEEE"),
            P("[1] M. H. DeGroot and M. J. Schervish, Probability and Statistics, 4th ed. Pearson, 2012."),
            H2("6.2 Ejemplo de cita APA"),
            P("DeGroot, M. H., & Schervish, M. J. (2012). Probability and Statistics (4.ª ed.). Pearson."),
            H2("6.3 Referencias web"),
            P("Las referencias web incluyen autor o entidad, título, año (si está disponible) y URL. "
              "Las consultas a documentación en línea (MDN, React, PostgreSQL) se registran con la fecha "
              "de acceso cuando el contenido es cambiante."),
        ]),
        ("7. Declaraciones y descargos de responsabilidad", [
            *NUM([
                "BetGO es un proyecto académico de software. No es una casa de apuestas ni un servicio de juego.",
                "La plataforma no acepta ni procesa dinero real. El saldo virtual BG carece de valor monetario y no es convertible en ninguna circunstancia.",
                "Los partidos, cuotas, estadísticas y resultados mostrados son datos de demostración (datos demo) con fines educativos. No representan eventos ni probabilidades reales.",
                "Las simulaciones no constituyen predicciones de resultados reales ni asesoría financiera o de juego.",
                "El contenido educativo se apoya en referencias académicas y técnicas reconocidas; algunas fuentes web se encuentran en proceso de verificación de vigencia.",
                "El acceso está dirigido a personas mayores de 18 años por la temática tratada (probabilidad aplicada al contexto de apuestas deportivas como objeto de estudio).",
                "Los autores del proyecto no asumen responsabilidad por el uso de la información fuera de su propósito educativo.",
            ]),
            H2("7.1 Aviso de datos demo"),
            P("«Todos los datos de partidos, cuotas y estadísticas incluidos en BetGO son datos de "
               "demostración creados o seleccionados con fines educativos. Cualquier similitud con "
               "eventos reales es coincidental o se utiliza únicamente como referencia ilustrativa.»"),
            H2("7.2 Propiedad intelectual"),
            P("Los nombres de terceros citados (Pinnacle, Smarkets, Duolingo, OpenStax y otros) "
              "pertencen a sus respectivos propietarios y se mencionan solo con fines de referencia "
              "académica y educativa."),
        ]),
    ],
}

DOCS = [doc_13, doc_14, doc_15, doc_16, doc_17]
